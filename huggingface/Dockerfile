# Hugging Face ZeroGPU base image — the nvidia/cuda *devel* flavor is required:
# we build llama.cpp from source below, which needs nvcc + CUDA headers that
# the smaller -runtime flavor does not ship.
FROM nvidia/cuda:12.2.0-devel-ubuntu22.04

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    git \
    build-essential \
    cmake \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create persistent data directory
RUN mkdir -p /data/llm-cache

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Clone and build llama.cpp with CUDA support
RUN cd /tmp && \
    git clone --depth 1 https://github.com/ggml-org/llama.cpp.git && \
    cd llama.cpp && \
    cmake -B build -DGGML_CUDA=ON && \
    cmake --build build --config Release -j$(nproc) && \
    cp build/bin/llama-server /usr/local/bin/ && \
    rm -rf /tmp/llama.cpp

# Copy application code
COPY app.py .

# Expose port (Hugging Face uses 7860 as standard)
EXPOSE 7860

# Start the application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]