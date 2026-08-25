# Amazon SageMaker Studio Lab LLM Deployment Guide

This notebook enables you to run the Gemma 4 12B LLM on Amazon SageMaker Studio Lab's free GPU tier and expose it as a public API.

## Prerequisites
1. Amazon account with SageMaker Studio Lab access (no credit card required to sign up)
2. Studio Lab persistent storage enabled (15GB permanent storage)
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## Setup Steps

### 1. Sign Up for SageMaker Studio Lab
- Go to [studiolab.sagemaker.aws](https://studiolab.sagemaker.aws/) and sign up for free
- Request a GPU runtime (approved within 1-2 business days)
- Once approved, create a new notebook and upload `gemma4-llm-server.ipynb`

### 2. Configure Runtime Settings
- In Studio Lab, select `GPU` as your compute type
- Ensure internet access is enabled (default)
- The persistent `/home/studio-lab-user/sagemaker-studiolab-notebooks` directory is automatically available

### 3. Set Environment Variables
When you run the first cell, you'll be prompted to enter:
- `API_KEY`: Your self-generated secure API key (save this - you'll need it to access the API)
- `HF_TOKEN`: Your Hugging Face access token (for downloading models)

These are stored in your persistent environment for future sessions.

### 4. What the Notebook Does Automatically
1. **Mounts persistent storage**: Creates a permanent cache directory at `/home/studio-lab-user/llm-cache`
2. **Downloads models**: Fetches the quantized Gemma 4 model and MTP drafter (only once - cached forever)
3. **Builds llama.cpp**: Compiles the latest llama.cpp with CUDA support for Studio Lab's GPU
4. **Installs cloudflared**: Sets up Cloudflare tunnel for public internet access
5. **Starts the server**: Launches the LLM inference server with optimal settings
6. **Creates tunnel**: Generates a public URL that you can use to access your API

### 5. Access Your API
Once running, the notebook will output a public URL like:
```
✅ Base URL: https://your-unique-url.trycloudflare.com/v1
```

Save this URL and your API key to access the LLM from any application. The URL is saved to your persistent storage.

## Features Specific to SageMaker Studio Lab
- **Permanent caching**: Models are stored in 15GB persistent storage - never re-downloaded
- **Guaranteed 12-hour sessions**: More reliable session management than Colab
- **No usage limits**: Extend your session when it expires to continue running
- **Friendly CUDA environment**: Pre-configured with NVIDIA drivers that work out of the box

## Session Management
- Studio Lab sessions last 12 hours
- You can extend your session before it expires to continue running your server
- All cached files and environment variables persist between sessions
- No weekly GPU hour limits like other free platforms

## Known Issues
- You must manually extend your session before it times out to avoid interruption
- GPU availability is subject to Amazon's resource allocation

## Stopping the Server
Run the shutdown cell to properly terminate the server and tunnel, or simply stop the Studio Lab runtime.