# ─────────────────────────────────────────────
#  Forest Fire Detection – YOLOv8 + Flask
#  Works on Windows, Linux, macOS (CPU + GPU)
# ─────────────────────────────────────────────

# Use CUDA-enabled base image for GPU support.
# For CPU-only, swap this line with:
#   FROM python:3.10-slim
FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04

# Prevent interactive prompts during apt installs
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# ── System dependencies ──────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.10 \
    python3.10-dev \
    python3-pip \
    python3-setuptools \
    # OpenCV runtime libs
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    # For wkhtmltopdf / pdfkit
    wkhtmltopdf \
    # For mysqlclient build
    pkg-config \
    default-libmysqlclient-dev \
    build-essential \
    # General utils
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Make python3.10 the default python
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1 \
 && update-alternatives --install /usr/bin/pip    pip    /usr/bin/pip3       1

# ── Working directory ────────────────────────
WORKDIR /app

# ── Python dependencies ──────────────────────
# Copy only requirements first (layer caching)
COPY requirements.txt .

# Upgrade pip
RUN pip install --upgrade pip setuptools wheel

# Install PyTorch with CUDA 12.4 first (needs special index URL)
RUN pip install --no-cache-dir \
    torch==2.4.1+cu124 \
    torchvision==0.19.1+cu124 \
    torchaudio==2.4.1+cu124 \
    --index-url https://download.pytorch.org/whl/cu124

# Install remaining dependencies
RUN pip install --no-cache-dir -r requirements.txt

# ── Application code ─────────────────────────
COPY . .

# ── Expose Flask port ────────────────────────
EXPOSE 5000

# ── Runtime env vars (override via docker-compose or -e flags) ──
ENV FLASK_APP=app.py
ENV FLASK_ENV=production

# ── Start the Flask app ──────────────────────
CMD ["python", "app.py"]