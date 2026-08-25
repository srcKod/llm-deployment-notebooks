# Render LLM Deployment Guide

Deploy the Gemma 4 12B LLM on Render's cloud platform. Render offers simple deployments from Git, native HTTPS, persistent disks, and access to GPU instances for running LLMs.

## Prerequisites
1. Render account (free tier available for basic usage)
2. Billing enabled for GPU resources
3. GitHub repository linked to your Render account
4. Hugging Face account (for model access)
5. Generate a secure API key for authentication

## What is Render?
Render is a modern cloud platform that simplifies deploying web apps and APIs. It supports automatic deployments from GitHub, built-in CI/CD, persistent disks, and now offers GPU instances that are perfect for running LLMs. Render's free tier can run basic workloads, while GPU instances let you run larger models like Gemma 4 12B.

## Unique Render Advantages
- **Zero-config deployments**: Connect your GitHub repo and deploy with one click
- **Native HTTPS**: Automatic TLS with your own custom domain or onrender.com
- **Persistent disks**: Attach persistent storage to cache model files
- **Auto-deploy from Git**: Pushes to GitHub trigger automatic redeploys
- **Simple pricing**: Predictable GPU pricing ($0.56/hour for A10G)
- **Free static sites and services**: Non-GPU workloads qualify for free tier
- **Built-in monitoring**: View metrics and logs in the Render dashboard
- **Team collaboration**: Easy sharing and access controls for your team

## Setup Steps

### 1. Sign Up for Render and Link GitHub
- Go to [render.com](https://render.com/) and create an account
- Connect your GitHub repository containing this code
- Ensure your Render account has billing enabled for GPU usage
- Request GPU access for your workspace (Render approves most requests quickly)

### 2. Configure Environment Variables
In your Render dashboard, add these environment variables:
- `API_KEY`: Your self-generated secure API key
- `HF_TOKEN`: Your Hugging Face access token (for model downloads)

### 3. Add a Persistent Disk
- Create a 100GB persistent disk in your Render dashboard
- Mount it to `/app/cache` in your service configuration
- Model files will be cached permanently and survive deployments

### 4. What the Service Does Automatically
1. **Builds the container**: Uses your render.yaml to configure the environment
2. **Downloads models**: Pulls Gemma 4 and MTP drafter to your persistent disk
3. **Builds llama.cpp**: Compiles with CUDA support for Render's NVIDIA GPUs
4. **Starts server**: Launches the OpenAI-compatible API server
5. **Creates endpoint**: Exposes your API at `https://your-llm.onrender.com`
6. **Auto-restarts**: Render automatically restarts your service if it crashes
7. **Health checks**: Built-in liveness checks to maintain uptime

### 5. Access Your API
Once deployed, your API is available at:
```
✅ Base URL: https://your-llm-service.onrender.com/v1
```

## Features Specific to Render
- **Simplest deployment workflow**: Connect GitHub and go
- **Free tier for non-GPU services**: Host frontend and APIs for free
- **Persistent disks for permanent model caching**
- **Predictable GPU pricing with no surprises**
- **Automatic HTTPS with custom domain support**
- **Rollbacks to previous deployments if needed**
- **Preview deployments for testing changes before production**
- **Integrated CI/CD that works with your existing workflow**

## Usage Costs
- A10G GPU: $0.56/hour (cheaper than many cloud providers)
- Persistent disk: $0.25/GB/month (100GB = $25/month)
- Bandwidth: $0.08/GB after free tier limits
- Free credits: Render offers free credits for new users

## Unique Benefits Over Other Platforms
- Easiest deployment of all platforms - zero DevOps experience needed
- Perfect for users who want to deploy and forget it
- Natural choice if you already host other apps on Render
- Custom domain support for professional branding
- Preview deployments for safe testing of changes
- Team collaboration features built-in

## Deploying
1. Push this code to your GitHub repository
2. In Render, create a new "Web Service" and select your repo
3. Use the included `render.yaml` configuration
4. Add your environment variables and persistent disk
5. Click deploy - Render handles everything else!

## Stopping the Service
Simply pause the service in the Render dashboard. Your model files remain on the persistent disk for your next deployment.