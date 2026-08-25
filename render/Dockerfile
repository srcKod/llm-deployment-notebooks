# Use NVIDIA CUDA base image for Render's GPU instances
FROM nvidia/cuda:12.1.1-cudnn8-runtime-ubuntu22.04

# Set working directory
WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    cmake \
    build-essential \
    python3 \
    python3-pip \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Build llama.cpp from source with CUDA support
RUN git clone --depth 1 https://github.com/ggml-org/llama.cpp.git /tmp/llama.cpp \
    && cd /tmp/llama.cpp \
    && cmake -B build -DLLAMA_CUDA=ON \
    && cmake --build build --config Release -j$(nproc) \
    && cp build/bin/llama-server /usr/local/bin/llama-server \
    && rm -rf /tmp/llama.cpp

# Create cache directory for persistent disk
RUN mkdir -p /app/cache/models

# Copy application code
COPY app.py .

# Expose the port Render expects
EXPOSE ${PORT}

# Start the server
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]