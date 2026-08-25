# Saturn Cloud LLM Deployment Guide

Deploy the Gemma 4 12B LLM on Saturn Cloud's data science platform. Saturn Cloud is built specifically for AI and ML workloads, offering enterprise-grade Jupyter notebooks, persistent storage, and seamless GPU access for running large models.

## Prerequisites
1. Saturn Cloud account (free tier available)
2. Workspace created with GPU resources enabled
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## What is Saturn Cloud?
Saturn Cloud is a cloud platform purpose-built for data science and machine learning. It provides enterprise-grade Jupyter notebooks, scalable compute resources, and native integration with popular data tools. Saturn Cloud offers a generous free tier with GPU access, making it perfect for running LLMs while leveraging familiar notebook workflows.

## Unique Saturn Cloud Advantages
- **Purpose-built for ML**: Designed from the ground up for data science workloads
- **Jupyter-first experience**: Professional notebook interface with all the features you need
- **Persistent workspaces**: Your files, environments, and models are saved permanently
- **Wide GPU selection**: Access to T4, A10G, and A100 GPUs
- **Dask integration**: Scale your workloads across multiple GPUs if needed
- **Team collaboration**: Share workspaces with your team members
- **Resource scheduling**: Automatically shut down instances to save credits
- **Secrets management**: Securely store API keys and tokens in Saturn's secrets manager
- **Git integration**: Built-in Git support for version control

## Setup Steps

### 1. Sign Up for Saturn Cloud and Create a Workspace
- Go to [saturncloud.io](https://saturncloud.io/) and create an account
- Claim your free tier credits (limited GPU hours for new users)
- Create a new workspace and select a GPU instance (T4, A10G, or A100)
- Saturn's persistent storage is automatically available at `/home/jovyan/workspace`

### 2. Configure Secrets in Saturn Cloud
Store your credentials securely using Saturn's built-in secrets manager:
- In your workspace settings, add secrets:
  - `API_KEY`: Your self-generated secure API key
  - `HF_TOKEN`: Your Hugging Face access token
- These are automatically injected into your notebook environment

### 3. What the Notebook Does Automatically
1. **Uses Saturn's persistent storage**: Creates `/home/jovyan/workspace/llm-cache` for permanent model storage
2. **Downloads models**: Fetches Gemma 4 and MTP drafter to your persistent workspace (only once)
3. **Builds llama.cpp**: Compiles the latest llama.cpp with full CUDA support
4. **Installs cloudflared**: Sets up Cloudflare tunnel for public internet access
5. **Starts the server**: Launches the OpenAI-compatible inference server
6. **Creates public URL**: Generates a cloudflared URL to access your API from anywhere
7. **Health monitoring**: Tracks runtime to help you manage your GPU credits

### 4. Access Your API
Once running, the notebook will output your public URL:
```
✅ Base URL: https://your-unique-url.trycloudflare.com/v1
```

## Features Specific to Saturn Cloud
- **Free tier GPU hours**: Get started with free GPU compute for new users
- **ML-optimized platform**: Pre-installed data science libraries you already use
- **JupyterLab interface**: Modern notebook experience with VS Code-like features
- **Shared workspaces**: Collaborate with team members in real-time
- **Automatic environment persistence**: Your conda/pip installs survive restarts
- **SSH access**: Advanced users can connect via SSH for full control
- **Custom images**: Build your own Docker images for complex dependencies
- **Saturn Cloud Jobs**: Schedule batch inference workloads to run on demand

## Usage Limits
- Free tier: Limited GPU hours per month (renews monthly)
- Pro plans: Unlimited GPU hours with higher instance limits
- Inactivity shutdown: Workspaces auto-stop after 2 hours of idle (configurable)
- Persistent storage: 50GB included with all workspaces

## Unique Benefits Over Other Platforms
- Best-in-class Jupyter experience for data scientists
- Native Dask integration for distributed computing
- Enterprise features like SSO and team management
- Pre-configured CUDA environments that just work
- Extensive documentation and tutorials for ML workloads
- Integration with popular data sources like S3 and Snowflake
- Simple credit system that's easy to understand and track

## Stopping the Server
Run the shutdown cell to properly terminate the server and tunnel, or simply stop your workspace in the Saturn Cloud dashboard. All your cached models and files remain in your persistent workspace for your next session.