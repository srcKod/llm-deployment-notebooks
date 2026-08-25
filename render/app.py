import os
import subprocess
import threading
import time
import requests
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
from huggingface_hub import hf_hub_download

# Initialize FastAPI app
app = FastAPI(title="Gemma 4 LLM Server on Render", version="1.0.0")
security = HTTPBearer()

# Configuration
PORT = int(os.environ.get("PORT", 10000))
CACHE_DIR = "/app/cache"
MODEL_DIR = os.path.join(CACHE_DIR, "models/gemma-4-12B-agentic-v2")
LOCAL_SERVER_PORT = 8080
LOCAL_SERVER_URL = f"http://127.0.0.1:{LOCAL_SERVER_PORT}"

# Model configuration
MODEL_REPO = "yuxinlu1/gemma-4-12B-agentic-fable5-composer2.5-v2-3.5x-tau2-GGUF"
QUANT = "Q4_K_M"
MODEL_FILE = f"gemma4-v2-{QUANT}.gguf"
MODEL_PATH = os.path.join(MODEL_DIR, MODEL_FILE)
MTP_FILE = "MTP/gemma-4-12B-it-MTP-Q8_0.gguf"
MTP_PATH = os.path.join(MODEL_DIR, MTP_FILE)
CTX_LEN = 32768

# Validate environment variables
API_KEY = os.environ.get("API_KEY")
HF_TOKEN = os.environ.get("HF_TOKEN")
if not API_KEY:
    raise RuntimeError("API_KEY environment variable must be set")

# Download models on startup if they don't exist
def download_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    print("🔍 Checking for model files in Render persistent storage...")
    
    # Download main model if not present
    if not os.path.exists(MODEL_PATH):
        print(f"⬇ Downloading main model: {MODEL_FILE}")
        hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MODEL_FILE,
            local_dir=MODEL_DIR,
            token=HF_TOKEN
        )
        size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
        print(f"✓ Main model ready: {size_mb:.1f} MB")
    else:
        print(f"✓ Main model already cached: {os.path.getsize(MODEL_PATH) / (1024*1024):.1f} MB")
    
    # Download MTP drafter if not present
    if not os.path.exists(MTP_PATH):
        print(f"⬇ Downloading MTP drafter: {MTP_FILE}")
        hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MTP_FILE,
            local_dir=MODEL_DIR,
            token=HF_TOKEN
        )
        size_mb = os.path.getsize(MTP_PATH) / (1024 * 1024)
        print(f"✓ MTP drafter ready: {size_mb:.1f} MB")
    else:
        print(f"✓ MTP drafter already cached: {os.path.getsize(MTP_PATH) / (1024*1024):.1f} MB")

# Start llama-server process
server_started = False
server_proc = None

@app.on_event("startup")
async def startup_event():
    global server_started, server_proc
    
    # First download models if needed
    download_models()
    
    print("🚀 Starting llama-server on Render GPU instance...")
    
    # Start llama-server
    server_command = [
        "/usr/local/bin/llama-server", "-m", MODEL_PATH, "--jinja", "-ngl", "99",
        "-c", str(CTX_LEN), "-n", "4096",
        "--host", "127.0.0.1", "--port", str(LOCAL_SERVER_PORT),
        "--temp", "1.0", "--repeat-penalty", "1.1",
        "--api-key", API_KEY,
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
    
    # Stream server output
    def stream_server_output():
        for line in server_proc.stdout:
            print(f"[SERVER] {line.strip()}")
    threading.Thread(target=stream_server_output, daemon=True).start()
    
    # Wait for server to become healthy
    print("⏳ Waiting for server to become healthy...")
    for _ in range(90):  # Longer timeout for Render cold starts
        try:
            if requests.get(f"{LOCAL_SERVER_URL}/health", timeout=2).status_code == 200:
                server_started = True
                print("✅ Server is healthy and ready on Render!")
                break
        except requests.RequestException:
            pass
        time.sleep(1)
    
    if not server_started:
        if server_proc and server_proc.poll() is None:
            server_proc.terminate()
        raise RuntimeError("llama-server failed to start within 90 seconds")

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
    if credentials.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return credentials.credentials

# Health check endpoint (Render uses this for liveness checks)
@app.get("/health")
async def health_check():
    """Liveness check for Render's automatic health monitoring"""
    try:
        response = requests.get(f"{LOCAL_SERVER_URL}/health", timeout=5)
        if response.status_code == 200:
            return {
                "status": "healthy",
                "platform": "Render",
                "model": "gemma-4-12b-agentic-v2",
                "uptime": time.time() - startup_start_time if 'startup_start_time' in globals() else 0
            }
        raise HTTPException(status_code=503, detail="LLM server unhealthy")
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="LLM server unreachable")

# Store startup time for uptime tracking
startup_start_time = time.time()

# OpenAI-compatible chat completions endpoint
@app.post("/v1/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
    api_key: str = Depends(verify_api_key)
):
    """OpenAI-compatible chat completion endpoint that forwards to llama.cpp"""
    if not server_started:
        raise HTTPException(status_code=503, detail="Server still warming up, please try again later")
    
    payload = request.dict(exclude_none=True)
    
    try:
        response = requests.post(
            f"{LOCAL_SERVER_URL}/v1/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=180  # Longer timeout for GPU inference
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error processing request: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate completion")

# Root endpoint
@app.get("/")
async def root():
    return {
        "service": "Gemma 4 12B LLM Server",
        "platform": "Render",
        "docs": "/docs",
        "status": "running" if server_started else "starting"
    }