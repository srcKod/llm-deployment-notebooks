# Hugging Face Spaces (ZeroGPU) LLM Deployment Guide

This template enables you to run the Gemma 4 12B LLM on Hugging Face Spaces with ZeroGPU, which provides free GPU access to the Hugging Face community. ZeroGPU is perfect if you already have a Hugging Face account and want to host your LLM in the same ecosystem as your models.

## Prerequisites
1. Hugging Face account (in good standing to access ZeroGPU)
2. Hugging Face token with permissions to create Spaces
3. Generate a secure API key for authentication
4. Access to the model repository on Hugging Face Hub

## What is ZeroGPU?
Hugging Face ZeroGPU is a free tier that lets you run GPU-accelerated Spaces without paying for dedicated hardware. It shares GPU resources across the community while maintaining good performance for inference tasks.

## Setup Steps

### 1. Create a New Hugging Face Space
- Go to [huggingface.co/new-space](https://huggingface.co/new-space)
- Name your space (e.g., `gemma4-llm-server`)
- Select **ZeroGPU** as the hardware (under "Advanced hardware options")
- Choose **Docker** or **Static SDK** as the space type (we use a Dockerfile for our setup)
- Make the space public or private according to your needs

### 2. Push These Files to Your Space
Once your space is created, push these files to the repository:
1. `app.py` - The FastAPI server application
2. `Dockerfile` - Build context for the ZeroGPU environment
3. `requirements.txt` - Python dependencies
4. `.secrets` - Configure your secrets in the Space settings (never commit secrets to Git!)

### 3. Configure Space Secrets
In your Hugging Face Space's Settings > Repository secrets, add these:
- `API_KEY`: Your self-generated secure API key (for API authentication)
- `HF_TOKEN`: Your Hugging Face access token (for downloading models)
These are securely stored and never exposed to the public.

### 4. Storage Notes for ZeroGPU
Hugging Face Spaces use **ephemeral** storage: the `/data` disk is wiped whenever the Space restarts or is evicted (including cold starts after inactivity). The app checks `/data/llm-cache` and re-downloads the model (~8GB) when it's missing, so the Space always recovers — expect a longer warmup after cold starts (during which `/health` reports `warming_up` and the API returns 503). To skip the re-download entirely, attach an [HF Storage Bucket](https://huggingface.co/docs/hub/en/spaces-storage) as a volume (Space Settings > Storage) and point `CACHE_DIR` in `app.py` at the mount.

### 5. Optional: Faster Cold Starts with a Free S3-Compatible Bucket
`/data` is ephemeral, so every cold start re-downloads the model (~7.85 GB total). You can point the Space at a free S3-compatible bucket as the download source — faster, on a CDN, and immune to Hugging Face Hub rate limits. The download still happens on every cold start; only an [HF Storage Bucket](https://huggingface.co/docs/hub/en/spaces-storage) volume actually skips it.

1. **Create a bucket** on a provider with a free tier:
   - [Cloudflare R2](https://www.cloudflare.com/products/r2/) — 10 GB/month free and **zero egress fees** (the 7.85 GB model fits, and re-downloading on cold starts is always free)
   - [Backblaze B2](https://www.backblaze.com/cloud-storage) — first 10 GB free plus free egress up to 3× stored data
   - Any provider that serves public object URLs (Wasabi, iDrive, ...)
2. **Upload the two model files to the bucket root** (flat, no subfolders):
   - `gemma4-v2-Q4_K_M.gguf` (7.38 GB)
   - `gemma-4-12B-it-MTP-Q8_0.gguf` (0.47 GB — the `MTP/` prefix is *not* used in the bucket)

   Via the provider's web dashboard, or with [rclone](https://rclone.org/):
   ```bash
   rclone config create myr2:s3 provider=Cloudflare access_key_id=<KEY_ID> secret_access_key=<SECRET>
   rclone copy ./models myr2:gemma4-models --progress
   ```
3. **Make the bucket publicly readable.**
   - R2: bucket settings → "Enable public access" → copy the `https://pub-<hash>.r2.cloudflarestorage.com` URL
   - B2: bucket → "Make this bucket public"
   (This is fine here because the model is already public on the HF Hub. Never do this for private models — use signed URLs instead.)
4. **Add a Space variable** (Settings → Variables, *not* secrets — it's a public URL):
   ```
   S3_CACHE_BASE=https://pub-<hash>.r2.cloudflarestorage.com
   ```
5. **Result**: cold starts pull the model from your bucket's CDN instead of the HF Hub. Everything stays optional — leave the variable unset (or if a fetch fails) and the app downloads from the Hugging Face Hub exactly as before.

## What the Deployment Does Automatically
1. **Uses ZeroGPU-compatible CUDA environment**: The Dockerfile builds llama.cpp with CUDA support for Hugging Face's hardware
2. **Caches model files**: Stores models in `/data/llm-cache` (ephemeral — see Storage Notes) to skip downloads whenever the disk survives
3. **Handles model downloads**: Fetches the quantized Gemma 4 model and MTP drafter on first run — from your optional S3 bucket if configured, otherwise the Hugging Face Hub
4. **Starts the llama.cpp server**: Launches the inference backend with all required parameters
5. **Exposes FastAPI endpoints**: Provides the same OpenAI-compatible API as other platforms
6. **Health monitoring**: Includes built-in health checks that Hugging Face uses to verify the space is running

## Unique Features of ZeroGPU
- **Hugging Face ecosystem integration**: Deploy directly alongside your models and datasets
- **Community sharing**: Make your space public to share your LLM with the community
- **Zero cost**: Free for community members in good standing
- **Automatic HTTPS**: Your space gets a `*.hf.space` domain with SSL by default
- **Space visibility dashboard**: Monitor usage and uptime from the Hugging Face dashboard

## Usage Limits
- ZeroGPU has concurrency limits to ensure fair resource sharing
- Spaces spin down after periods of inactivity (cold starts)
- Your space must comply with Hugging Face's content policies
- Upgrade to dedicated GPUs (A10G, L4) for production use

## Unique Benefits Over Other Platforms
- Native Hugging Face Hub integration (one-click model sharing)
- No manual tunnel setup - HTTPS is automatically provided
- Can add a Gradio UI alongside the API for interactive use
- Seamless collaboration with other Hugging Face users
- Built-in rate limiting and monitoring tools

## Access Your API
Once your space is built and running, your API is available at:
```
https://your-username-your-space.hf.space/v1
```
Use your `API_KEY` in the Authorization header to make requests.

## Stopping the Space
Simply go to your Space's control panel and click "Factory reset" to stop all processes. Note that `/data` is ephemeral: after a factory reset or eviction, the model is re-downloaded on next start (see Storage Notes).