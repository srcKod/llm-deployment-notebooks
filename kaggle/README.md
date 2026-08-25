# Kaggle LLM Deployment Guide

This notebook enables you to run the Gemma 4 12B LLM on Kaggle's cloud GPUs and expose it as a public API.

## Prerequisites
1. Kaggle account
2. Kaggle Secrets set up in your notebook
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## Setup Steps

### 1. Configure Kaggle Secrets
Before running any cells, add these secrets in the Kaggle notebook sidebar:
- `Add-ons > Secrets > Add secret`:
  - Name: `API_KEY` - Your self-generated secure API key
  - Name: `HF_TOKEN` - Your Hugging Face access token (optional for public models)
- Enable notebook access for both secrets

### 2. Enable GPU and Internet
- Go to `Settings > Accelerator > GPU` (select T4 or better)
- Ensure `Internet` is turned on in Kaggle settings

### 3. Run the Notebook
Execute all cells in order. The notebook will:
1. **Load secrets**: Retrieves your API key and Hugging Face token from Kaggle Secrets
2. **Create cache directory**: Sets up `/kaggle/working/llm-cache` for session storage
3. **Download models**: Fetches the Gemma 4 model and MTP drafter
4. **Build llama.cpp**: Compiles with CUDA support and Kaggle-specific VMM disable fix
5. **Install cloudflared**: Sets up Cloudflare tunnel for public access
6. **Launch server**: Starts the inference server with speculative decoding enabled
7. **Create public tunnel**: Generates a Cloudflare URL for API access

### 4. Access Your API
Once running, you'll see:
```
Base URL: https://your-unique-url.trycloudflare.com/v1
```

Use this URL with your API key to send chat completion requests.

## Features Specific to Kaggle
- **Secrets integration**: Securely stores credentials using Kaggle's secrets manager
- **Kaggle-compatible build**: Disables VMM to work around Kaggle's CUDA driver limitations
- **Session storage**: All files stored in `/kaggle/working` which persists for the session duration
- **Clean resource management**: Proper shutdown procedures for server and tunnel

## Kaggle Session Limits
- Kaggle free sessions last ~9 hours, but you can enable **persistence** in notebook settings to preserve cache files between sessions
- With persistence enabled, models are cached and won't need to be re-downloaded for every new session
- Without persistence, the `/kaggle/working` directory is cleared after the session ends

## Troubleshooting
- If the server fails to start, check that you've enabled GPU and internet
- Verify your secrets are correctly set and have notebook access enabled
- Ensure you have sufficient disk space in your Kaggle session

## Stopping the Server
Run the final shutdown cell to terminate all processes cleanly.