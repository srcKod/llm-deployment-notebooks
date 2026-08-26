# LLM Deployment Notebooks

Deploy large language models (LLMs) on cloud GPU platforms (Google Colab and Kaggle) and expose them as accessible OpenAI-compatible API endpoints.

## Overview
This project provides ready-to-use Jupyter notebooks that set up a fully functional LLM inference server with public internet access. It leverages llama.cpp for efficient GPU acceleration and Cloudflare tunnels to make your local server accessible from anywhere.

## Supported Platforms
- [Google Colab](/colab/README.md) - Run on Google's free cloud GPUs with persistent Google Drive storage
- [Kaggle](/kaggle/README.md) - Run on Kaggle's cloud compute resources with secrets management
- [Amazon SageMaker Studio Lab](/sagemaker/README.md) - Run on Amazon's free cloud GPUs with 15GB persistent storage
- [Lightning AI Studio](/lightning/README.md) - 80 free GPU hours/month with permanent workspaces and VS Code integration
- [Hugging Face Spaces (ZeroGPU)](/huggingface/README.md) - Hugging Face ecosystem-native deployment with free ZeroGPU sharing
- [Paperspace Gradient](/paperspace/README.md) - Free GPU credits for new users, access to A100/L4 GPUs with permanent /storage
- [Modal](/modal/README.md) - Serverless GPU deployment, auto-scaling, $30 free credits for new users
- [Saturn Cloud](/saturncloud/README.md) - ML-purpose-built platform, enterprise Jupyter notebooks, Dask integration

## What Gets Deployed
- **Model**: Gemma 4 12B Agentic (quantized Q4_K_M GGUF)
- **Inference Engine**: llama.cpp with CUDA support
- **API**: OpenAI-compatible chat completions endpoint
- **Acceleration**: Speculative decoding (MTP) for faster inference
- **Security**: API key authentication
- **Access**: Public URL via Cloudflare tunnel

> **New:** Kaggle also ships a **second** notebook — `kaggle/ai-benchmarks-proxy.ipynb` — that does **not** download weights and does **not** require a GPU. It is a CPU-only proxy that forwards requests to the premium models available on your Kaggle account under the AI Models credit ($10/day, $100/month per account, hosted and proxied by Google). See the [Kaggle README](/kaggle/README.md#notebook-2--ai-benchmarks-proxyipynb-hosted-ai-models-cpu-only) for setup and the disclaimer.

## Swapping the Model
Every template ships configured for Gemma 4 12B out of the box, but they are built to run other GGUF models with a few edits. The same variables appear in each platform's config cell (notebooks) or constants block (`app.py`):

- **`MODEL_REPO`** — Hugging Face repo ID that hosts the GGUF files
- **`MODEL_FILE`** (with **`QUANT`**) — the exact `.gguf` filename in that repo; `QUANT` only feeds the default `gemma4-v2-{QUANT}.gguf` pattern, so set `MODEL_FILE` explicitly for any model whose filename doesn't follow it
- **`MTP_FILE`** — the optional MTP drafter file (see step 3)
- **`CTX_LEN`** — context window (drives the `-c` flag)

How to swap:
1. **Pick a GGUF model** on the Hugging Face Hub (a repo containing `.gguf` files; public, or set `HF_TOKEN` for gated ones).
2. **Point `MODEL_REPO` / `MODEL_FILE` at it.** The download, cache, and server cells pick up the new names automatically.
3. **Decide on MTP — it's model-specific.** The `--spec-type draft-mtp`, `--spec-draft-n-max 4`, and `--model-draft` flags only work for models that ship an MTP head (like Gemma 4 12B). For models without one, delete those three flags plus the `MTP_FILE`/`MTP_PATH` settings and their download cell — the server runs fine, just without speculative decoding.
4. **Make it fit the GPU.** Weights + KV cache must fit in VRAM. If you hit a CUDA OOM, lower `CTX_LEN` (32K with q8_0 KV caches is heavy), pick a smaller quant, or offload fewer layers (`-ngl`).

## Quick Start
Choose your preferred platform and follow the detailed platform-specific README:
1. [Google Colab Setup Guide](/colab/README.md) - Best for beginners, integrates with Google Drive
2. [Kaggle Setup Guide](/kaggle/README.md) - Most reliable session management, 30 free GPU hours/week
3. [Amazon SageMaker Studio Lab Setup Guide](/sagemaker/README.md) - 15GB permanent storage, no weekly usage limits
4. [Lightning AI Studio Setup Guide](/lightning/README.md) - 80 free GPU hours/month, VS Code integration, permanent workspaces
5. [Hugging Face Spaces (ZeroGPU) Setup Guide](/huggingface/README.md) - Hugging Face ecosystem integration, free community GPU sharing
6. [Paperspace Gradient Setup Guide](/paperspace/README.md) - Free GPU credits for new users, access to high-end A100/L4 GPUs
7. [Modal Setup Guide](/modal/README.md) - Production-ready serverless deployment, auto-scaling, $30 free credits
8. [Saturn Cloud Setup Guide](/saturncloud/README.md) - Data-science-focused notebooks, Dask integration, enterprise features

## API Usage
Once deployed, your server exposes an OpenAI-compatible API that works identically across all platforms:
```python
import requests

response = requests.post(
    f"{YOUR_SERVER_URL}/v1/chat/completions",
    headers={"Authorization": f"Bearer {API_KEY}"},
    json={
        "model": "gemma-4-12b-agentic-v2",
        "messages": [{"role": "user", "content": "Hello!"}],
        "max_tokens": 64
    }
)
print(response.json())
```

## Platform Requirements by Provider

### Google Colab
- Google account with Colab access
- Google Drive for persistent model caching
- GPU accelerator enabled in runtime settings

### Kaggle
- Kaggle account
- Kaggle Secrets configured for API key and Hugging Face token
- GPU and internet enabled in notebook settings
- Optional: persistence enabled to cache models between sessions

### Amazon SageMaker Studio Lab
- SageMaker Studio Lab account (free to apply)
- GPU runtime approved
- 15GB persistent storage automatically available
- No credit card required

### Lightning AI Studio
- Lightning AI account (phone verification required)
- Studio workspace created with GPU instance (T4/A10)
- 80 free GPU hours per month (renews monthly)
- Persistent storage included with all workspaces

### Hugging Face Spaces (ZeroGPU)
- Hugging Face account in good standing (to access ZeroGPU)
- Space created with ZeroGPU hardware tier enabled
- Ephemeral `/data` storage — the model (~8GB) re-downloads on each Space cold start
- Optional free S3-compatible bucket (e.g., Cloudflare R2) for faster cold starts — see the [HF guide](/huggingface/README.md)
- Automatic HTTPS with a native `*.hf.space` domain
- Community-shared GPU resources (spaces spin down after inactivity)

### Paperspace Gradient
- Paperspace account with Gradient access
- Free GPU credits applied to account ($5-10 for new users)
- GPU runtime selected (A100, L4, or T4 for best performance)
- Persistent `/storage` directory automatically available for all workspaces
- Notebooks persist indefinitely and retain all files between sessions

### Modal (Serverless)
- Modal account with billing enabled
- $30 in free credits for new users, pay-as-you-go pricing
- `modal` CLI installed and authenticated locally
- Create `llm-secrets` with your API key and Hugging Face token
- Persistent Modal Volume stores model files permanently
- Auto-scales to zero after 5 minutes of inactivity to save credits

### Saturn Cloud (ML-Purpose-Built Notebooks)
- Saturn Cloud account with GPU credits available
- Persistent workspace created with GPU instance enabled
- Secrets manager integration for storing API_KEY and HF_TOKEN
- Dask support for distributed workloads if needed
- Workspaces auto-shutdown after idle period to save credits
- 50GB default persistent storage included in free tier
- Access to T4, A10G, and A100 GPU options

### Universal Requirements (All Platforms)
- Hugging Face access token (if accessing gated models)
- Self-generated secure API key for authentication
- Basic understanding of Jupyter notebooks (or Docker for Hugging Face ZeroGPU)

## Environment Secrets Setup
All platforms require the same two core secrets, which you configure based on the platform's secrets management system. A universal `.env.example` template is provided in the root directory:
```
# Copy .env.example to .env and fill in your values
cp .env.example .env
```
- `.env.example` documents all required variables for every platform
- Never commit your actual `.env` file with real secrets (it's in .gitignore)
- Generate a secure API key: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- Get your Hugging Face token: https://huggingface.co/settings/tokens