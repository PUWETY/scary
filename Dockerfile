# Enhanced AI Agent System - Dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Build tools
    build-essential \
    gcc \
    g++ \
    make \
    # System utilities
    curl \
    wget \
    git \
    unzip \
    # Image processing libraries
    libjpeg-dev \
    libpng-dev \
    libfreetype6-dev \
    libtiff5-dev \
    libopenjp2-7-dev \
    # Video processing libraries
    ffmpeg \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    # Audio processing libraries
    libsndfile1-dev \
    libasound2-dev \
    # Database clients
    postgresql-client \
    # Web browser dependencies for Playwright
    libnss3 \
    libnspr4 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libxss1 \
    libasound2 \
    # Font libraries
    fonts-liberation \
    fonts-noto-color-emoji \
    # Cleanup
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create app user for security
RUN useradd --create-home --shell /bin/bash --user-group agent

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN python -m playwright install chromium firefox webkit && \
    python -m playwright install-deps

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data/{research,media,processed_media,uploads} \
    && mkdir -p /app/logs \
    && mkdir -p /app/static \
    && mkdir -p /app/templates

# Set proper permissions
RUN chown -R agent:agent /app && \
    chmod +x /app/scripts/*.sh 2>/dev/null || true

# Switch to app user
USER agent

# Create virtual desktop display for GUI applications
ENV DISPLAY=:99

# Expose ports
EXPOSE 8080 8081

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8081/health || exit 1

# Default command
CMD ["python", "enhanced_agent_core.py", "--mode", "production"]

# Multi-stage build for development
FROM python:3.11-slim as development

# Set environment variables for development
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    AGENT_ENVIRONMENT=development \
    AGENT_DEBUG=true

# Install development dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    wget \
    git \
    vim \
    htop \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements
COPY requirements.txt requirements-dev.txt ./

# Install all dependencies including dev
RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install -r requirements-dev.txt

# Install Playwright browsers
RUN python -m playwright install --with-deps

# Copy source code
COPY . .

# Create directories
RUN mkdir -p /app/data /app/logs /app/static

# Development command with hot reload
CMD ["python", "enhanced_agent_core.py", "--mode", "development", "--reload"]

# Production stage
FROM python:3.11-slim as production

# Production environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    AGENT_ENVIRONMENT=production \
    AGENT_DEBUG=false

# Install only production system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    postgresql-client \
    libjpeg62-turbo \
    libpng16-16 \
    libfreetype6 \
    libtiff5 \
    libopenjp2-7 \
    ffmpeg \
    libsndfile1 \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libgbm1 \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create app user
RUN useradd --create-home --shell /bin/bash --user-group agent

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN python -m playwright install chromium && \
    python -m playwright install-deps chromium

# Copy application
COPY --chown=agent:agent . .

# Create directories
RUN mkdir -p /app/data /app/logs /app/static && \
    chown -R agent:agent /app

# Switch to app user
USER agent

# Production command
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "--worker-class", "gevent", "--worker-connections", "1000", "--timeout", "60", "--keep-alive", "2", "--max-requests", "1000", "--max-requests-jitter", "100", "enhanced_agent_core:app"]

