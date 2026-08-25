# Modal LLM Deployment Guide

Deploy the Gemma 4 12B LLM on Modal's serverless GPU platform. Modal offers on-demand GPU computing with automatic scaling, persistent volumes, and native HTTPS endpoints - perfect for production or development use.

## Prerequisites
1. Modal account with billing enabled
2. `modal` CLI installed and authenticated
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## What is Modal?
Modal is a serverless cloud platform that lets you run code on GPUs without managing infrastructure. It automatically provisions hardware, scales your application, and handles deployment. Modal offers a generous free tier with credits for new users, and pay-as-you-go pricing for extended usage.

## Unique Modal Advantages
- **True serverless**: No instances to manage - GPUs spin up only when needed
- **Persistent volumes**: Store model files in Modal Volumes that persist between deployments
- **Native HTTPS**: Automatic TLS certificates and public endpoints
- **Auto-scaling**: Scale to zero when idle, scale up when traffic hits
- **Wide GPU support**: Access to T4, A10G, A100, and H100 GPUs
- **One-command deployment**: `modal deploy app.py` to production
- **Secrets management**: Securely store API keys and tokens in Modal Secrets

## Setup Steps

### 1. Sign Up for Modal and Install CLI
- Go to [modal.com](https://modal.com/) and create an account
- Claim your free tier credits ($30 for new users)
- Install the Modal CLI: `pip install modal`
- Authenticate: `modal setup` (follow browser authentication)

### 2. Create Modal Secrets
Store your credentials securely in Modal Secrets (never hardcode!):
```bash
modal secret create llm-secrets API_KEY=your_secure_api_key HF_TOKEN=your_huggingface_token
```

### 3. What the Code Does Automatically
1. **Creates persistent volume**: A 100GB Modal Volume `/cache` for permanent model storage
2. **Downloads models**: Fetches the quantized Gemma 4 model and MTP drafter (only once)
3. **Builds container**: Creates an image with llama.cpp and all dependencies pre-installed
4. **Deploys web endpoint**: Exposes an OpenAI-compatible API at `https://your-username--llm-api.modal.run`
5. **GPU acceleration**: Automatically provisions NVIDIA A10G GPU for inference
6. **Auto-scale to zero**: Shuts down GPU after 5 minutes of inactivity to save credits
7. **Health monitoring**: Built-in health check endpoint for uptime monitoring

### 4. Access Your API
Once deployed, your API is available at:
```
✅ Base URL: https://your-username--llm-api.modal.run/v1
```

## Features Specific to Modal
- **Serverless architecture**: Pay only for the compute you actually use
- **Free tier for new users**: $30 in credits to get started
- **Highest GPU availability**: Less queueing than notebook-based platforms
- **Production-ready**: Deploy as a permanent service with automatic uptime
- **Volume snapshots**: Backup your model cache to avoid re-downloads
- **CI/CD integration**: Deploy automatically from GitHub Actions
- **Request logging**: Track all API usage in the Modal dashboard

## Usage Costs
- A10G GPU: ~$0.000344 per second (~$1.24/hour)
- Storage: $0.0000158 per GB/month (extremely cheap for model caching)
- Idle resources: You only pay when the GPU is active
- Free credits typically last for 20+ hours of active usage

## Unique Benefits Over Other Platforms
- No manual instance management - everything is automated
- Production-ready from day one, not just for development
- Never waste GPU credits while your notebook is idle
- Auto-scales to handle traffic spikes
- Native web endpoints with HTTPS, no tunnels needed
- Professional monitoring and logging

## Deploying
Simply run:
```bash
modal deploy app.py
```

## Stopping the Service
To stop the deployment:
```bash
modal app stop llm-api
```

Your model files remain in the persistent volume for your next deployment.