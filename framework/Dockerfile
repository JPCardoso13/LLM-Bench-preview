FROM ubuntu:22.04

WORKDIR /app

RUN apt-get update && apt-get install -y python3-pip git && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir --upgrade pip

# The CUDA build of torch that vllm pins is only on PyTorch's own index.
COPY requirements.txt .
RUN pip3 install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cu128 -r requirements.txt

COPY pyproject.toml ./
COPY llm_bench ./llm_bench
RUN pip3 install --no-cache-dir -e .
