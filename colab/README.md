# Google Colab LLM Deployment Guide

This notebook enables you to run the Gemma 4 12B LLM on Google Colab's free GPU tier and expose it as a public API.

## Prerequisites
1. Google account with access to Google Colab
2. Google Drive with sufficient storage (~8GB for model caching)
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## Setup Steps

### 1. Open the Notebook
- Upload `gemma4-llm-server.ipynb` to Google Colab, or open it directly from GitHub
- Enable GPU accelerator: `Runtime > Change runtime type > Hardware accelerator > GPU`

### 2. Configure Secrets
When you run the first cell, you'll be prompted to enter:
- `API_KEY`: Your self-generated secure API key (save this - you'll need it to access the API)
- `HF_TOKEN`: Your Hugging Face access token (for downloading models)

### 3. What the Notebook Does Automatically
1. **Mounts Google Drive**: Creates a persistent cache directory at `/content/drive/MyDrive/llm-cache`
2. **Downloads models**: Fetches the quantized Gemma 4 model and MTP drafter (only once - cached for future use)
3. **Builds llama.cpp**: Compiles the latest llama.cpp with CUDA support
4. **Installs cloudflared**: Sets up Cloudflare tunnel for public access
5. **Starts the server**: Launches the LLM inference server with optimal settings
6. **Creates tunnel**: Generates a public URL that you can use to access your API

### 4. Access Your API
Once running, the notebook will output a public URL like:
```
✅ Base URL: https://your-unique-url.trycloudflare.com/v1
```

Save this URL and your API key to access the LLM from any application.

## Features Specific to Colab
- **Persistent caching**: Models are stored in Google Drive to avoid re-downloading
- **Session keep-alive**: Automatically prevents Colab from disconnecting
- **Health monitoring**: Continuously checks server health
- **Session management**: Saves your server URL to Drive for easy retrieval

## Known Issues
- Colab sessions time out after ~12 hours, requiring a restart

## Stopping the Server
Run the shutdown cell to properly terminate the server and tunnel, or simply disconnect the Colab runtime.