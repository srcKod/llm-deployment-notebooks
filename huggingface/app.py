import os
import subprocess
import threading
import time
import requests
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from huggingface_hub import hf_hub_download, login
from dotenv import load_dotenv

# Load environment variables from Hugging Face Space secrets
load_dotenv()
app = FastAPI(title="Gemma 4 12B LLM Server", version="1.0")
security = HTTPBearer()

# Hugging Face ZeroGPU persistent storage path
ZERO_GPU_STORAGE = '/data'
CACHE_DIR = f'{ZERO_GPU_STORAGE}/llm-cache'
MODEL_DIR = f'{CACHE_DIR}/models/gemma-4-12B-agentic-v2'
LLAMA_BIN = '/usr/local/bin/llama-server'
SESSION_DIR = f'{CACHE_DIR}/sessions'

# Create all necessary directories
for directory in (CACHE_DIR, MODEL_DIR, SESSION_DIR):
    os.makedirs(directory, exist_ok=True)

# Configuration
API_KEY = os.getenv('API_KEY')
HF_TOKEN = os.getenv('HF_TOKEN')
SERVER_PORT = 7860
LOCAL_SERVER_PORT = 8080
CTX_LEN = 32768

# Model configuration
MODEL_REPO = 'yuxinlu1/gemma-4-12B-agentic-fable5-composer2.5-v2-3.5x-tau2-GGUF'
QUANT = 'Q4_K_M'
MODEL_FILE = f'gemma4-v2-{QUANT}.gguf'
MODEL_PATH = f'{MODEL_DIR}/{MODEL_FILE}'
MTP_FILE = "MTP/gemma-4-12B-it-MTP-Q8_0.gguf"
MTP_PATH = f'{MODEL_DIR}/{MTP_FILE}'

# Optional: public base URL of an S3-compatible bucket (Cloudflare R2,
# Backblaze B2, Wasabi, ...) that mirrors the model files at its root.
# When set, missing files are fetched from here first — faster and immune to
# HF Hub rate limits — and the Hugging Face Hub remains the fallback.
# Leave unset to download from the Hub only. See the README for setup.
S3_CACHE_BASE = os.getenv('S3_CACHE_BASE', '').rstrip('/')

# Validate required secrets
if not API_KEY:
    raise RuntimeError("API_KEY environment variable must be set in Space secrets")

# Authentication dependency
async def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials

# Pydantic models for API requests
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    max_tokens: Optional[int] = 4096
    temperature: Optional[float] = 1.0
    top_p: Optional[float] = 1.0
    stream: Optional[bool] = False

# Download models if they don't exist
def _download_from_s3(filename: str, dest: str) -> bool:
    """Stream one file from the public S3 bucket. Returns True on success."""
    url = f"{S3_CACHE_BASE}/{filename}"
    tmp = dest + ".part"
    try:
        print(f"⬇ Fetching {filename} from S3 cache ({url})...")
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            expected = int(r.headers.get("Content-Length", 0))
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    f.write(chunk)
        size = os.path.getsize(tmp)
        if expected and size != expected:
            raise IOError(f"size mismatch: got {size}, expected {expected}")
        os.replace(tmp, dest)  # atomic: never leave a half-written model
        print(f"✓ {os.path.basename(dest)} from S3 cache ({size / (1024 * 1024):.1f} MB)")
        return True
    except Exception as e:
        print(f"⚠ S3 fetch failed for {filename}: {e} — falling back to Hugging Face")
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def _fetch_model_file(filename: str, dest: str) -> None:
    """Fetch a model file: S3 cache first (if configured), then HF Hub."""
    if S3_CACHE_BASE and _download_from_s3(filename, dest):
        return
    hf_hub_download(repo_id=MODEL_REPO, filename=filename, local_dir=MODEL_DIR)
    size_mb = os.path.getsize(dest) / (1024 * 1024)
    print(f"✓ {os.path.basename(dest)} ready from Hugging Face ({size_mb:.1f} MB)")


def download_models():
    if HF_TOKEN:
        login(token=HF_TOKEN)

    # Main model (~7.4 GB)
    if os.path.exists(MODEL_PATH):
        print(f"✓ Main model found in cache: {MODEL_PATH}")
    else:
        print("⬇ Downloading main model...")
        _fetch_model_file(MODEL_FILE, MODEL_PATH)

    # MTP drafter (~0.5 GB)
    if os.path.exists(MTP_PATH):
        print(f"✓ MTP drafter found in cache: {MTP_PATH}")
    else:
        print("⬇ Downloading MTP drafter...")
        _fetch_model_file(MTP_FILE, MTP_PATH)

# Start the llama.cpp server
def start_llama_server():
    print("🚀 Starting llama-server on ZeroGPU...")
    
    # Build the server command with latest llama.cpp parameters
    server_command = [
        LLAMA_BIN, '-m', MODEL_PATH, '--jinja', '-ngl', '99',
        '-c', str(CTX_LEN), '-n', '4096',
        '--host', '127.0.0.1', '--port', str(LOCAL_SERVER_PORT),
        '--temp', '1.0', '--repeat-penalty', '1.1',
        '--api-key', API_KEY,
        '--spec-type', 'draft-mtp',
        '--spec-draft-n-max', '4',
        '--model-draft', MTP_PATH,
        '--cache-type-k', 'q8_0',
        '--cache-type-v', 'q8_0'
    ]
    
    # Start the server process
    server_proc = subprocess.Popen(
        server_command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Stream server output to logs
    def stream_output():
        for line in server_proc.stdout:
            print(f"[llama-server] {line.strip()}")
    
    threading.Thread(target=stream_output, daemon=True).start()
    
    # Wait for server to become healthy
    print("⏳ Waiting for llama-server to become healthy...")
    healthy = False
    for _ in range(120):  # ZeroGPU can take longer for cold starts
        time.sleep(1)
        if server_proc.poll() is not None:
            raise RuntimeError(f"llama-server exited with code {server_proc.returncode}")
        
        try:
            if requests.get(f'http://127.0.0.1:{LOCAL_SERVER_PORT}/health', timeout=2).status_code == 200:
                healthy = True
                break
        except requests.RequestException:
            pass
    
    if not healthy:
        raise RuntimeError("llama-server did not become healthy within 120 seconds")
    
    print("✅ llama-server is running and healthy!")

# Startup state
server_started = False

# Warmup runs in a background thread: the Space's /data disk is ephemeral, so
# cold starts re-download the model (~8GB). Doing that in the blocking startup
# event would make HF treat the Space as dead before warmup finishes. Instead
# /health stays responsive (liveness) and the API returns 503 until ready.
# To make cold starts instant, attach an HF Storage Bucket as a volume and
# point CACHE_DIR at the mount — files then survive restarts.
def warmup():
    global server_started
    download_models()
    start_llama_server()
    server_started = True

# Startup event: kick off model download + server boot in the background
@app.on_event("startup")
def startup_event():
    threading.Thread(target=warmup, daemon=True).start()

# Health check endpoint (used by Hugging Face to monitor the space)
@app.get("/health")
def health_check():
    if not server_started:
        return {"status": "warming_up", "message": "Downloading model or starting server"}
    try:
        response = requests.get(f'http://127.0.0.1:{LOCAL_SERVER_PORT}/health', timeout=5)
        if response.status_code == 200:
            return {"status": "healthy", "message": "LLM server is running"}
        else:
            raise HTTPException(status_code=503, detail="Server unhealthy")
    except requests.RequestException:
        raise HTTPException(status_code=503, detail="Cannot reach backend server")

# OpenAI-compatible chat completions endpoint
@app.post("/v1/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
    api_key: str = Depends(verify_api_key)
):
    if not server_started:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Server still warming up (model downloading or starting); retry shortly",
        )

    # Forward the request to the local llama-server
    try:
        payload = request.model_dump(exclude_none=True)
        response = requests.post(
            f'http://127.0.0.1:{LOCAL_SERVER_PORT}/v1/chat/completions',
            json=payload,
            headers={'Authorization': f'Bearer {api_key}'},
            stream=request.stream,
            timeout=300
        )
        response.raise_for_status()
        
        if request.stream:
            from fastapi.responses import StreamingResponse
            return StreamingResponse(response.iter_content(chunk_size=1024), media_type='text/event-stream')
        
        return response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Backend error: {str(e)}")

# Models endpoint for OpenAI compatibility
@app.get("/v1/models")
async def list_models(api_key: str = Depends(verify_api_key)):
    return {
        "data": [
            {
                "id": "gemma-4-12b-agentic-v2",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "user"
            }
        ]
    }

# Root endpoint for space landing page
@app.get("/")
async def root():
    return {
        "message": "Gemma 4 12B LLM Server running on Hugging Face ZeroGPU",
        "api_endpoint": "/v1",
        "docs_url": "/docs",
        "usage": "Include your API key in the Authorization header as Bearer <token>"
    }