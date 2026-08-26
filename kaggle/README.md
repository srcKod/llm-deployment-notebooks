# Kaggle LLM Deployment Guide

This directory ships two notebooks for different trade-offs:

1. **`gemma4-llm-server.ipynb`** — runs the Gemma 4 12B GGUF model locally on a Kaggle GPU and exposes it as a public OpenAI-compatible endpoint. Heavy on Kaggle compute, light on platform policy risk.
2. **`ai-benchmarks-proxy.ipynb`** — does **not** download weights and runs on CPU only. It is a thin proxy that forwards requests to the premium models available under Kaggle's **AI Models** credit ($10/day, $100/month per account). Light on Kaggle compute, heavier on platform-policy considerations. **Read the disclaimer below before using.**

## First-time setup: copy the example configs

Files that contain **your** personal Kaggle username and kernel slug are git-ignored. Placeholders ship as `*.example.json` / `*.yml.example` siblings. To make the notebooks pushable from this checkout, copy and edit:

```bash
cd kaggle/
cp kernel-metadata.example.json                          kernel-metadata.json
cp ai-benchmarks-proxy-kernel-metadata.example.json      ai-benchmarks-proxy-kernel-metadata.json
cp kaggle.yml.example                                    kaggle.yml
# Now edit each file: replace your-kaggle-username/your-kernel-slug with your real slug.
# Slug must match the one shown at https://www.kaggle.com/code/<username>/<slug>
```

After this one-time setup, the personal files are kept locally and the next `git status` will be clean.

## Pushing the notebooks

```bash
# Notebook 1 (GPU, gemma4): just point at the directory; kernel-metadata.json is already there.
kaggle kernels push -p kaggle/

# Notebook 2 (CPU proxy): the kaggle CLI has no --metadata-path, and only one
# kernel-metadata.json can live in a folder, so stage a temp dir.
mkdir -p /tmp/kaggle-push
cp kaggle/ai-benchmarks-proxy.ipynb /tmp/kaggle-push/
cp kaggle/ai-benchmarks-proxy-kernel-metadata.json /tmp/kaggle-push/kernel-metadata.json
(cd /tmp/kaggle-push && kaggle kernels push)
rm -rf /tmp/kaggle-push
```

The `kaggle.yml` at the repo root is for human reference — it documents which slug maps to which notebook and which metadata file to use. The kaggle CLI itself does not read it.

---

## Notebook 1 — `gemma4-llm-server.ipynb` (local weights, GPU)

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

---

## Notebook 2 — `ai-benchmarks-proxy.ipynb` (hosted AI Models, CPU only)

This notebook does **not** download model weights and does **not** require a GPU. It exposes an OpenAI-compatible `/v1/chat/completions` endpoint that relays every request through the Kaggle AI Models gateway to a premium model (Gemini, Claude, GPT-class, etc., depending on availability under your credit). The Kaggle gateway is hosted and proxied by Google, so all inference happens on Kaggle's side.

### Prerequisites
1. Kaggle account
2. Kaggle Secrets: at minimum `API_KEY` (any random string used to gate the public endpoint). Optionally `KAGGLE_API_TOKEN` for `kagglehub` from outside the notebook.
3. Internet access enabled in the notebook settings.
4. **CPU accelerator** (or no accelerator) — do **not** request a GPU; the proxy is CPU-only by design.

### How it works
```
client → Cloudflare quick-tunnel → FastAPI proxy (this notebook) → Kaggle AI Models → Google-hosted inference
```

The proxy:
- validates the bearer `API_KEY` on every request,
- resolves client-side aliases (e.g. `gemini-2.5-flash`, `claude-sonnet-4-5`, `gpt-5.4`, `grok-4.6`) to the real Kaggle AI Models handles you configure in Cell 2,
- prefers the `kagglehub.models` high-level helper when available, and falls back to `POST https://www.kaggle.com/api/v1/models/{handle}/infer` otherwise,
- reshapes the response into OpenAI `/v1/chat/completions` shape so any OpenAI/Anthropic-compatible client (Cline, Cursor, your own scripts) works unchanged.

### Available models (42 as of Nov 2025)
Sourced from `https://www.kaggle.com/api/v1/benchmarks/models?pageSize=100`. The notebook ships with more than 26 of the most popular aliases pre-configured; the rest are one line away in the dict.

| Org | Models |
|---|---|
| **Anthropic** (11) | Claude Haiku 4.5, Opus 4.1 / 4.5 / 4.6 / 4.7 / 4.8 / 5, Sonnet 4 / 4.5 / 4.6 / 5 |
| **Google** (11) | Gemini 2.5 Flash / Pro, 3 Flash Preview, 3.1 Pro / Flash-Lite Preview, 3.5 Flash / Flash-Lite, 3.6 Flash, 3.7 Flash, Gemma 4 26B A4B, Gemma 4 31B |
| **OpenAI** (9) | GPT-5.4 / 5.4-mini / 5.4-nano, GPT-5.5, GPT-5.6 Luna / Sol / Terra, gpt-oss-120b, gpt-oss-20b |
| **xAI** (4) | Grok 4.5, Grok 4.6, Grok 4.20 Reasoning / Non-Reasoning |
| **Qwen** (4) | Qwen 3 235B A22B Instruct, Qwen 3 Coder 480B, Qwen 3 Next 80B Instruct / Thinking |
| **DeepSeek** (2) | DeepSeek R1, DeepSeek V3.1 |
| **Z.AI** (1) | GLM-5 |

Cost on the AI Models credit is dollar-denominated but model-specific — check your sidebar after a few requests to learn each model's $/M-token rate.

### Setup steps
1. Open `ai-benchmarks-proxy.ipynb`.
2. Disable the GPU accelerator in notebook settings; enable Internet.
3. Add a Kaggle Secret named `API_KEY` (any random string — it gates the public endpoint).
4. Optionally add `KAGGLE_API_TOKEN` from your [Kaggle API settings](https://www.kaggle.com/settings).
5. Edit the `DEFAULT_MODEL_HANDLE` and `MODEL_ALIASES` map in Cell 1 to match the handles currently available on your account. The notebook ships with 26 ready-to-use aliases (Gemini 2.5/3.x, Claude Haiku/Sonnet/Opus 4.x and 5, GPT-5.4/5.5, DeepSeek R1, Grok 4.5/4.6, Qwen 3 Coder 480B, Gemma 4 31B) pulled live from `https://www.kaggle.com/api/v1/benchmarks/models`. To see the freshest list, run the **Optional: refresh MODEL_ALIASES from the live Kaggle API** cell (it sits right after Cell 1 and prints a ready-to-paste dict), or `curl https://www.kaggle.com/api/v1/benchmarks/models?pageSize=100 | jq` and add/remove entries from the dict. **Note the `@YYYYMMDD` or `@default` qualifiers on Anthropic and OpenAI slugs — the gateway requires them.**
6. Run all cells in order. Cell 5 prints the public URL; Cell 6 sends a test request through it.

### ⚠️ Disclaimer — please read

- The $10/day · $100/month credit is a **per-account, personal-use** allowance from Kaggle. Exposing the resulting URL as a public or multi-user service is at your own risk; Kaggle's published docs do not explicitly authorize redistribution, and the credit can be revoked or the account suspended if the gateway is abused.
- This template is intended for **personal development, IDE proxying, and ad-hoc automation** — not as a hosted backend for end users.
- The proxy does not implement persistent rate limiting or billing. Track your usage from the Kaggle notebook sidebar (`Daily AI Models` / `Monthly AI Models`) and disconnect the tunnel when you are done.
- Kaggle notebooks recycle after roughly 12 hours (CPU) / 9 hours (GPU). The Cloudflare URL changes on every restart unless you pin a named tunnel. This is a "free dev backend," not a 24/7 production API.
- The `kagglehub.models` inference surface is still being documented by Kaggle. The proxy tries the high-level helper first and falls back to the documented REST endpoint, but the exact attribute name or endpoint path may shift across versions — re-run the dependency cell and read the `kagglehub.models candidates:` line to see what is exposed.

### Cost guardrail (optional)
Add this snippet to the proxy to refuse requests after you hit a daily spend ceiling (read from your own accounting, since the gateway does not surface real-time cost):

```python
# Inside the chat_completions handler, near the top:
DAILY_USD_CEILING = 8.0  # stop at 80% of the $10 daily credit
# ... then call the gateway and tally estimated_cost from usage before returning
```

For a personal IDE proxy this is rarely necessary; if you start sharing the URL widely, add it.

### Stopping the proxy
Run the final shutdown cell (Cell 8) to terminate uvicorn and cloudflared cleanly.

### Notebooks in this directory
- **Cell 1** — Configuration (secrets, model handles, paths)
- *Optional* — Refresh MODEL_ALIASES from the live Kaggle API
- **Cell 2** — Install kagglehub + FastAPI + httpx
- **Cell 3** — Write the proxy server (`proxy.py`)
- **Cell 4** — Install cloudflared
- **Cell 5** — Launch uvicorn + cloudflared tunnel
- **Cell 6** — Send a test request through the public URL
- **Cell 7** — Tail the proxy/tunnel logs
- **Cell 8** — Shutdown