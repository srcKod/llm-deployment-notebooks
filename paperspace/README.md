# Paperspace Gradient LLM Deployment Guide

This notebook enables you to run the Gemma 4 12B LLM on Paperspace's Gradient platform with free GPU credits. Paperspace offers permanent workspaces, easy notebook management, and access to modern GPUs like the A100 and L4.

## Prerequisites
1. Paperspace account with Gradient access
2. Free GPU credits applied to your account
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## What is Paperspace Gradient?
Gradient is Paperspace's cloud AI development platform that provides free GPU credits for new users. You can create persistent notebooks that retain all your files, models, and environments between sessions, similar to Lightning AI but with a focus on notebook-first workflows.

## Setup Steps

### 1. Sign Up for Paperspace and Create a Notebook
- Go to [paperspace.com](https://www.paperspace.com/) and create an account
- Claim your free GPU credits (usually $5-10 for new users)
- Create a new Gradient notebook and select a GPU instance (e.g., A100, L4, or T4)
- Ensure your workspace has persistent storage enabled (default for all notebooks)

### 2. Configure Your Paperspace Environment
- In your Gradient notebook, ensure internet access is enabled
- The persistent storage path `/storage` is permanently available for all your files
- All files saved in `/storage` survive notebook restarts and instance resets

### 3. Set Environment Variables
When you run the first cell, you'll be prompted to enter:
- `API_KEY`: Your self-generated secure API key (save this - you'll need it to access the API)
- `HF_TOKEN`: Your Hugging Face access token (for downloading models)

These are stored in your notebook's environment and persist across restarts.

### 4. What the Notebook Does Automatically
1. **Uses persistent storage**: Creates a permanent cache directory at `/storage/llm-cache`
2. **Downloads models**: Fetches the quantized Gemma 4 model and MTP drafter (only once - cached forever)
3. **Builds llama.cpp**: Compiles the latest llama.cpp with CUDA support for Paperspace's NVIDIA GPUs
4. **Installs cloudflared**: Sets up Cloudflare tunnel for public internet access
5. **Starts the server**: Launches the LLM inference server with optimal settings
6. **Creates tunnel**: Generates a public URL that you can use to access your API
7. **Health monitoring**: Regular health checks that also track runtime to help manage GPU credits

### 5. Access Your API
Once running, the notebook will output a public URL like:
```
✅ Base URL: https://your-unique-url.trycloudflare.com/v1
```

Save this URL and your API key to access the LLM from any application. The URL is saved to your persistent storage.

## Features Specific to Paperspace Gradient
- **Free GPU credits for new users**: Get started with $5-10 in free credit
- **Access to top-tier GPUs**: Run on A100 or L4 for maximum inference performance
- **Permanent storage**: All your model files are stored in `/storage` indefinitely
- **Notebook-first workflow**: Traditional Jupyter interface that's familiar to most users
- **Team collaboration features**: Share your workspace with team members
- **Easy notebook scheduling**: Automatically start/stop your instances to save credits

## Usage Limits
- Free credit limits depend on your account tier
- You can monitor credit usage in the Paperspace dashboard
- Upgrade to a paid plan for unlimited GPU hours
- Instances spin down after periods of inactivity to save credits (configurable)

## Unique Benefits Over Other Platforms
- Access to the latest NVIDIA GPUs (A100, L4) on free tier
- Simple, clean notebook interface with no learning curve
- Straightforward credit system that's easy to understand
- Seamless integration with other Paperspace cloud services
- Ability to create custom container images for your workflows

## Stopping the Server
Run the shutdown cell to properly terminate the server and tunnel, or simply stop the notebook runtime. Your cached files will remain in `/storage` for your next session.