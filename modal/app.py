import os
import subprocess
import threading
import time
import requests
from modal import Image, Stub, Secret, Volume, web_endpoint, asgi_app
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional

# Initialize Modal stub and resources
stub = Stub("gemma4-llm-server")
# Create persistent volume to cache model files forever
volume = Volume.persisted("llm-model-cache")
# Define the cache directory inside the container
CACHE_DIR = "/cache"
MODEL_DIR = os.path.join(CACHE_DIR, "models/gemma-4-12B-agentic-v2")

# Model configuration
MODEL_REPO = "yuxinlu1/gemma-4-12B-agentic-fable5-composer2.5-v2-3.5x-tau2-GGUF"
QUANT = "Q4_K_M"
MODEL_FILE = f"gemma4-v2-{QUANT}.gguf"
MODEL_PATH = os.path.join(MODEL_DIR, MODEL_FILE)
MTP_FILE = "MTP/gemma-4-12B-it-MTP-Q8_0.gguf"
MTP_PATH = os.path.join(MODEL_DIR, MTP_FILE)
SERVER_PORT = 8080
CTX_LEN = 32768
LOCAL_SERVER_URL = f"http://127.0.0.1:{SERVER_PORT}"

# Build the container image
def download_models():
    """Download models to the persistent volume if they don't exist"""
    from huggingface_hub import hf_hub_download
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Download main model if not present
    if not os.path.exists(MODEL_PATH):
        print(f"⬇ Downloading main model to persistent volume: {MODEL_FILE}")
        hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MODEL_FILE,
            local_dir=MODEL_DIR
        )
        size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
        print(f"✓ Main model ready: {size_mb:.1f} MB")
    else:
        print("✓ Main model already exists in cache")
    
    # Download MTP drafter if not present
    if not os.path.exists(MTP_PATH):
        print(f"⬇ Downloading MTP drafter: {MTP_FILE}")
        hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MTP_FILE,
            local_dir=MODEL_DIR
        )
        size_mb = os.path.getsize(MTP_PATH) / (1024 * 1024)
        print(f"✓ MTP drafter ready: {size_mb:.1f} MB")
    else:
        print("✓ MTP drafter already exists in cache")

# Build llama.cpp from source in the image
def build_llama_cpp():
    LLAMA_SRC = "/tmp/llama.cpp"
    LLAMA_BUILD = "/tmp/llama.cpp/build"
    if not os.path.exists("/usr/local/bin/llama-server"):
        print("🔨 Building llama.cpp from source...")
        subprocess.run(["git", "clone", "--depth", "1", "https://github.com/ggml-org/llama.cpp.git", LLAMA_SRC], check=True)
        os.makedirs(LLAMA_BUILD, exist_ok=True)
        subprocess.run(["cmake", "-B", LLAMA_BUILD, "-DGGML_CUDA=ON"], cwd=LLAMA_SRC, check=True)
        subprocess.run(["cmake", "--build", LLAMA_BUILD, "--config", "Release", "-j8"], cwd=LLAMA_SRC, check=True)
        subprocess.run(["cp", f"{LLAMA_BUILD}/bin/llama-server", "/usr/local/bin/llama-server"], check=True)
        print("✓ llama-server installed to /usr/local/bin")

# Create the Modal image with all dependencies.
# Uses the official nvidia/cuda *devel* image (with Python added): Debian's apt
# repos have no cuda-toolkit packages, and the devel image ships nvcc + CUDA
# headers with environment variables set correctly — exactly what the
# from-source llama.cpp CUDA build needs (see Modal's CUDA docs).
image = (
    Image.from_registry("nvidia/cuda:12.2.0-devel-ubuntu22.04", add_python="3.12")
    .apt_install("git", "cmake", "build-essential", "wget", "curl")
    .pip_install("fastapi", "uvicorn", "requests", "huggingface_hub", "modal")
    .run_function(build_llama_cpp)
    .run_function(download_models, volumes={CACHE_DIR: volume})
)

# Initialize FastAPI app
web_app = FastAPI(title="Gemma 4 LLM Server", version="1.0.0")
security = HTTPBearer()

# Pydantic models for OpenAI compatibility
class ChatCompletionMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatCompletionMessage]
    max_tokens: Optional[int] = 4096
    temperature: Optional[float] = 1.0
    repeat_penalty: Optional[float] = 1.1

# Verify API key
async def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(security)):
    api_key = os.environ.get("API_KEY")
    if not api_key or credentials.credentials != api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return credentials.credentials

# Start llama-server when the container starts
server_started = False
server_proc = None

@web_app.on_event("startup")
async def startup_event():
    global server_started, server_proc
    if server_started:
        return
    
    print("🚀 Starting llama-server on Modal...")
    api_key = os.environ.get("API_KEY")
    if not api_key:
        raise RuntimeError("API_KEY environment variable not set")
    
    # Start llama-server process
    server_command = [
        "/usr/local/bin/llama-server", "-m", MODEL_PATH, "--jinja", "-ngl", "99",
        "-c", str(CTX_LEN), "-n", "4096",
        "--host", "127.0.0.1", "--port", str(SERVER_PORT),
        "--temp", "1.0", "--repeat-penalty", "1.1",
        "--api-key", api_key,
        "--spec-type", "draft-mtp",
        "--spec-draft-n-max", "4",
        "--model-draft", MTP_PATH,
        "--cache-type-k", "q8_0",
        "--cache-type-v", "q8_0"
    ]
    
    server_proc = subprocess.Popen(
        server_command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Stream server output in background thread
    def stream_server_output():
        for line in server_proc.stdout:
            print(f"[SERVER] {line.strip()}")
    threading.Thread(target=stream_server_output, daemon=True).start()
    
    # Wait for server to become healthy (first boot loads a 12B Q4 model plus
    # the 32K KV cache, which can take a while on an A10G)
    print("⏳ Waiting for server to become healthy...")
    for _ in range(180):
        try:
            if requests.get(f"{LOCAL_SERVER_URL}/health", timeout=2).status_code == 200:
                server_started = True
                print("✅ Server is healthy and ready!")
                break
        except requests.RequestException:
            pass
        time.sleep(1)
    
    if not server_started:
        if server_proc and server_proc.poll() is None:
            server_proc.terminate()
        raise RuntimeError("llama-server failed to start within 180 seconds")

# Health check endpoint
@web_app.get("/health")
async def health_check():
    try:
        response = requests.get(f"{LOCAL_SERVER_URL}/health", timeout=2)
        if response.status_code == 200:
            return {"status": "healthy", "server": "llama.cpp", "model": "gemma-4-12b-agentic-v2"}
        raise HTTPException(status_code=503, detail="Server unhealthy")
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Server unreachable")

# OpenAI-compatible chat completions endpoint
@web_app.post("/v1/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
    api_key: str = Depends(verify_api_key)
):
    """OpenAI-compatible chat completion endpoint that forwards to llama.cpp"""
    payload = request.model_dump(exclude_none=True)
    
    try:
        response = requests.post(
            f"{LOCAL_SERVER_URL}/v1/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=120
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error forwarding request: {e}")
        raise HTTPException(status_code=500, detail="Failed to process request")

# Deploy the FastAPI app as a Modal web endpoint
@stub.function(
    image=image,
    volumes={CACHE_DIR: volume},
    secrets=[Secret.from_name("llm-secrets")],
    gpu="A10G",  # Can use T4, A100, or H100 depending on needs
    container_idle_timeout=300,  # Spin down after 5 minutes of inactivity
    allow_concurrent_inputs=10
)
@asgi_app()
def fastapi_app():
    return web_app