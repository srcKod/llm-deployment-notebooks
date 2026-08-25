# Lightning AI Studio LLM Deployment Guide

This notebook enables you to run the Gemma 4 12B LLM on Lightning AI Studio's free GPU tier and expose it as a public API. Lightning AI provides 80 free GPU hours per month with persistent workspaces, making it an excellent choice for long-term projects.

## Prerequisites
1. Lightning AI account (phone verification required for free tier)
2. Studio workspace created with persistent storage enabled
3. Hugging Face account (for model access)
4. Generate a secure API key for authentication

## Setup Steps

### 1. Sign Up for Lightning AI Studio
- Go to [lightning.ai](https://lightning.ai/) and create an account
- Verify your phone number to get 80 free GPU hours/month
- Create a new Studio workspace and select a GPU instance (T4 or A10)

### 2. Configure Your Workspace
- In Lightning AI Studio, create a new Jupyter notebook
- Ensure your workspace has persistent storage enabled (default for all new workspaces)
- The storage path `/teamspace/studios/this_studio` is permanently available

### 3. Set Environment Variables
When you run the first cell, you'll be prompted to enter:
- `API_KEY`: Your self-generated secure API key (save this - you'll need it to access the API)
- `HF_TOKEN`: Your Hugging Face access token (for downloading models)

These are stored in your workspace environment and persist between sessions.

### 4. What the Notebook Does Automatically
1. **Uses persistent storage**: Creates a permanent cache directory at `/teamspace/studios/this_studio/llm-cache`
2. **Downloads models**: Fetches the quantized Gemma 4 model and MTP drafter (only once - cached forever)
3. **Builds llama.cpp**: Compiles the latest llama.cpp with CUDA support for Lightning's GPU infrastructure
4. **Installs cloudflared**: Sets up Cloudflare tunnel for public internet access
5. **Starts the server**: Launches the LLM inference server with optimal settings
6. **Creates tunnel**: Generates a public URL that you can use to access your API

### 5. Access Your API
Once running, the notebook will output a public URL like:
```
✅ Base URL: https://your-unique-url.trycloudflare.com/v1
```

Save this URL and your API key to access the LLM from any application. The URL is saved to your persistent storage.

## Features Specific to Lightning AI Studio
- **80 free GPU hours/month**: Generous allocation for ongoing projects
- **Permanent workspaces**: All files, models, and environments persist indefinitely
- **VS Code integration**: Can run the same setup in VS Code connected to Lightning
- **Modern GPU options**: Access to T4 and A10 GPUs for better performance
- **No session time limits**: Your workspace stays running until you stop it

## Usage Limits
- Free tier: 80 GPU hours per month (resets monthly)
- You can monitor your usage in the Lightning AI dashboard
- Upgrade to paid tiers for additional GPU hours

## Unique Benefits Over Other Platforms
- Lightning AI is purpose-built for AI development
- Pre-installed with all major ML frameworks
- Easy to collaborate with team members on the same workspace
- Can deploy models directly to production from the same environment

## Stopping the Server
Run the shutdown cell to properly terminate the server and tunnel, or simply stop the Studio runtime. Your cached files will remain for your next session.