# Enhanced AI Agent System - Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Configuration Management](#configuration-management)
7. [Monitoring and Logging](#monitoring-and-logging)
8. [Security Hardening](#security-hardening)
9. [Backup and Recovery](#backup-and-recovery)
10. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

#### Minimum Requirements
- **CPU**: 2 cores, 2.0 GHz
- **RAM**: 4 GB
- **Storage**: 10 GB free space
- **Network**: Stable internet connection
- **OS**: Ubuntu 20.04+, CentOS 8+, macOS 10.15+, Windows 10+

#### Recommended Requirements
- **CPU**: 4+ cores, 3.0 GHz
- **RAM**: 8+ GB
- **Storage**: 50+ GB SSD
- **Network**: High-speed internet (100+ Mbps)
- **OS**: Ubuntu 22.04 LTS (preferred)

### Software Dependencies

#### Core Dependencies
```bash
# Python 3.8+
python3 --version

# pip package manager
pip3 --version

# Git version control
git --version

# Node.js 16+ (for web interface)
node --version
npm --version
```

#### System Packages (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install -y \
    python3-dev \
    python3-pip \
    python3-venv \
    build-essential \
    libssl-dev \
    libffi-dev \
    libjpeg-dev \
    libpng-dev \
    libfreetype6-dev \
    pkg-config \
    curl \
    wget \
    unzip \
    git \
    nginx \
    supervisor \
    redis-server \
    postgresql \
    postgresql-contrib
```

#### System Packages (CentOS/RHEL)
```bash
sudo yum update -y
sudo yum groupinstall -y "Development Tools"
sudo yum install -y \
    python3-devel \
    python3-pip \
    openssl-devel \
    libffi-devel \
    libjpeg-devel \
    libpng-devel \
    freetype-devel \
    pkgconfig \
    curl \
    wget \
    unzip \
    git \
    nginx \
    supervisor \
    redis \
    postgresql \
    postgresql-server
```

## Local Development Setup

### 1. Clone Repository
```bash
# Clone the repository
git clone https://github.com/your-username/enhanced-ai-agent.git
cd enhanced-ai-agent

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Install Playwright browsers
python -m playwright install
python -m playwright install-deps
```

### 3. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

Example `.env` file:
```bash
# Agent Configuration
AGENT_NAME="Enhanced AI Agent"
AGENT_VERSION="1.0.0"
AGENT_DEBUG=true
AGENT_LOG_LEVEL="DEBUG"

# Server Configuration
SERVER_HOST="0.0.0.0"
SERVER_PORT=8080
SERVER_WORKERS=4

# Database Configuration
DATABASE_URL="postgresql://user:password@localhost:5432/enhanced_agent"
REDIS_URL="redis://localhost:6379/0"

# API Keys (optional)
OPENAI_API_KEY="your-openai-key-here"
DISCORD_BOT_TOKEN="your-discord-token-here"
TELEGRAM_BOT_TOKEN="your-telegram-token-here"

# Security
SECRET_KEY="your-secret-key-here"
JWT_SECRET="your-jwt-secret-here"

# File Storage
UPLOAD_FOLDER="/tmp/enhanced_agent_uploads"
MAX_UPLOAD_SIZE="100MB"

# External Services
SMTP_SERVER="smtp.gmail.com"
SMTP_PORT=587
SMTP_USERNAME="your-email@gmail.com"
SMTP_PASSWORD="your-app-password"
```

### 4. Database Setup
```bash
# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql << EOF
CREATE DATABASE enhanced_agent;
CREATE USER agent_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE enhanced_agent TO agent_user;
\q
EOF

# Run database migrations
python manage.py migrate
```

### 5. Start Development Server
```bash
# Start Redis server
sudo systemctl start redis-server

# Start the agent in development mode
python enhanced_agent_core.py --mode development

# Or use the development script
./scripts/dev-server.sh
```

### 6. Verify Installation
```bash
# Test basic functionality
python test_enhanced_agent.py

# Check web interface
curl http://localhost:8080/health

# Run comprehensive tests
python -m pytest tests/ -v
```

## Production Deployment

### 1. Server Preparation

#### Create Dedicated User
```bash
# Create agent user
sudo useradd -m -s /bin/bash agent
sudo usermod -aG sudo agent

# Switch to agent user
sudo su - agent
```

#### Directory Structure
```bash
# Create application directories
mkdir -p /home/agent/{app,logs,data,backups,scripts}
mkdir -p /home/agent/app/{static,media,uploads}
mkdir -p /home/agent/data/{research,media,processed_media}

# Set permissions
chmod 755 /home/agent/app
chmod 750 /home/agent/data
chmod 700 /home/agent/logs
```

### 2. Application Deployment

#### Clone and Setup
```bash
cd /home/agent/app
git clone https://github.com/your-username/enhanced-ai-agent.git .

# Create production virtual environment
python3 -m venv venv
source venv/bin/activate

# Install production dependencies
pip install --no-dev -r requirements.txt
pip install gunicorn supervisor

# Install Playwright browsers
python -m playwright install --with-deps
```

#### Production Configuration
```bash
# Create production environment file
cat > .env.production << EOF
# Production Configuration
AGENT_DEBUG=false
AGENT_LOG_LEVEL="INFO"
AGENT_ENVIRONMENT="production"

# Server Configuration
SERVER_HOST="127.0.0.1"
SERVER_PORT=8000
SERVER_WORKERS=4

# Database Configuration
DATABASE_URL="postgresql://agent_user:secure_password@localhost:5432/enhanced_agent_prod"
REDIS_URL="redis://localhost:6379/1"

# Security
SECRET_KEY="$(openssl rand -hex 32)"
JWT_SECRET="$(openssl rand -hex 32)"
ALLOWED_HOSTS="your-domain.com,www.your-domain.com"

# File Storage
UPLOAD_FOLDER="/home/agent/data/uploads"
MEDIA_FOLDER="/home/agent/data/media"
STATIC_FOLDER="/home/agent/app/static"

# Logging
LOG_FILE="/home/agent/logs/agent.log"
ERROR_LOG="/home/agent/logs/error.log"
ACCESS_LOG="/home/agent/logs/access.log"
EOF

# Secure the environment file
chmod 600 .env.production
```

### 3. Database Setup (Production)
```bash
# Create production database
sudo -u postgres psql << EOF
CREATE DATABASE enhanced_agent_prod;
CREATE USER agent_user WITH PASSWORD 'secure_production_password';
GRANT ALL PRIVILEGES ON DATABASE enhanced_agent_prod TO agent_user;
\q
EOF

# Run migrations
source venv/bin/activate
python manage.py migrate --env production
```

### 4. Web Server Configuration

#### Nginx Configuration
```bash
# Create Nginx configuration
sudo tee /etc/nginx/sites-available/enhanced-ai-agent << EOF
upstream enhanced_agent {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    server 127.0.0.1:8003;
}

server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security Headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # File Upload Limits
    client_max_body_size 100M;
    
    # Static Files
    location /static/ {
        alias /home/agent/app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    location /media/ {
        alias /home/agent/data/media/;
        expires 1y;
        add_header Cache-Control "public";
    }
    
    # API Endpoints
    location / {
        proxy_pass http://enhanced_agent;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # WebSocket Support
    location /ws/ {
        proxy_pass http://enhanced_agent;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

# Enable the site
sudo ln -s /etc/nginx/sites-available/enhanced-ai-agent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### SSL Certificate (Let's Encrypt)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Test automatic renewal
sudo certbot renew --dry-run
```

### 5. Process Management (Supervisor)

#### Supervisor Configuration
```bash
# Create supervisor configuration
sudo tee /etc/supervisor/conf.d/enhanced-ai-agent.conf << EOF
[group:enhanced_agent]
programs=agent_web,agent_worker,agent_scheduler

[program:agent_web]
command=/home/agent/app/venv/bin/gunicorn --bind 127.0.0.1:8000 --workers 4 --worker-class gevent --worker-connections 1000 --max-requests 1000 --max-requests-jitter 100 --timeout 60 --keep-alive 2 --log-level info --access-logfile /home/agent/logs/access.log --error-logfile /home/agent/logs/error.log enhanced_agent_core:app
directory=/home/agent/app
user=agent
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/agent/logs/web.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=5
environment=PATH="/home/agent/app/venv/bin",ENV_FILE="/home/agent/app/.env.production"

[program:agent_worker]
command=/home/agent/app/venv/bin/python enhanced_agent_core.py --mode worker
directory=/home/agent/app
user=agent
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/agent/logs/worker.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=5
environment=PATH="/home/agent/app/venv/bin",ENV_FILE="/home/agent/app/.env.production"

[program:agent_scheduler]
command=/home/agent/app/venv/bin/python enhanced_agent_core.py --mode scheduler
directory=/home/agent/app
user=agent
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/agent/logs/scheduler.log
stdout_logfile_maxbytes=50MB
stdout_logfile_backups=5
environment=PATH="/home/agent/app/venv/bin",ENV_FILE="/home/agent/app/.env.production"
EOF

# Update supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start enhanced_agent:*
```

### 6. System Services

#### Systemd Service (Alternative to Supervisor)
```bash
# Create systemd service
sudo tee /etc/systemd/system/enhanced-ai-agent.service << EOF
[Unit]
Description=Enhanced AI Agent
After=network.target postgresql.service redis.service
Requires=postgresql.service redis.service

[Service]
Type=forking
User=agent
Group=agent
WorkingDirectory=/home/agent/app
Environment=PATH=/home/agent/app/venv/bin
Environment=ENV_FILE=/home/agent/app/.env.production
ExecStart=/home/agent/app/venv/bin/gunicorn --daemon --bind 127.0.0.1:8000 --workers 4 --pid /home/agent/app/gunicorn.pid enhanced_agent_core:app
ExecReload=/bin/kill -s HUP \$MAINPID
ExecStop=/bin/kill -s TERM \$MAINPID
PIDFile=/home/agent/app/gunicorn.pid
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable enhanced-ai-agent
sudo systemctl start enhanced-ai-agent
```

## Docker Deployment

### 1. Dockerfile
```dockerfile
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    libjpeg-dev \
    libpng-dev \
    libfreetype6-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd --create-home --shell /bin/bash agent

# Set work directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN python -m playwright install --with-deps

# Copy application code
COPY . .

# Change ownership to app user
RUN chown -R agent:agent /app

# Switch to app user
USER agent

# Create necessary directories
RUN mkdir -p /app/data/{research,media,processed_media,uploads} \
    && mkdir -p /app/logs

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Start command
CMD ["python", "enhanced_agent_core.py", "--mode", "production"]
```

### 2. Docker Compose
```yaml
version: '3.8'

services:
  agent:
    build: .
    ports:
      - "8080:8080"
    environment:
      - DATABASE_URL=postgresql://agent:password@db:5432/enhanced_agent
      - REDIS_URL=redis://redis:6379/0
      - AGENT_ENVIRONMENT=production
    volumes:
      - agent_data:/app/data
      - agent_logs:/app/logs
    depends_on:
      - db
      - redis
    restart: unless-stopped
    networks:
      - agent_network

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=enhanced_agent
      - POSTGRES_USER=agent
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
    networks:
      - agent_network

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - agent_network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/ssl/certs:ro
      - agent_static:/app/static:ro
    depends_on:
      - agent
    restart: unless-stopped
    networks:
      - agent_network

volumes:
  agent_data:
  agent_logs:
  agent_static:
  postgres_data:
  redis_data:

networks:
  agent_network:
    driver: bridge
```

### 3. Docker Deployment Commands
```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f agent

# Scale the agent service
docker-compose up -d --scale agent=3

# Update the application
docker-compose pull
docker-compose up -d

# Backup data
docker-compose exec db pg_dump -U agent enhanced_agent > backup.sql

# Restore data
docker-compose exec -T db psql -U agent enhanced_agent < backup.sql
```

## Cloud Deployment

### AWS Deployment

#### 1. EC2 Instance Setup
```bash
# Launch EC2 instance with user data
aws ec2 run-instances \
    --image-id ami-0c02fb55956c7d316 \
    --instance-type t3.medium \
    --key-name your-key-pair \
    --security-group-ids sg-12345678 \
    --subnet-id subnet-12345678 \
    --user-data file://aws-user-data.sh \
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=enhanced-ai-agent}]'
```

#### 2. AWS User Data Script
```bash
#!/bin/bash
# aws-user-data.sh

# Update system
yum update -y

# Install Docker
amazon-linux-extras install docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/download/1.29.2/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Clone repository
cd /home/ec2-user
git clone https://github.com/your-username/enhanced-ai-agent.git
cd enhanced-ai-agent

# Start services
docker-compose up -d

# Setup log rotation
cat > /etc/logrotate.d/enhanced-ai-agent << EOF
/home/ec2-user/enhanced-ai-agent/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 ec2-user ec2-user
}
EOF
```

#### 3. Application Load Balancer
```bash
# Create target group
aws elbv2 create-target-group \
    --name enhanced-ai-agent-tg \
    --protocol HTTP \
    --port 8080 \
    --vpc-id vpc-12345678 \
    --health-check-path /health

# Create load balancer
aws elbv2 create-load-balancer \
    --name enhanced-ai-agent-alb \
    --subnets subnet-12345678 subnet-87654321 \
    --security-groups sg-12345678

# Register targets
aws elbv2 register-targets \
    --target-group-arn arn:aws:elasticloadbalancing:region:account:targetgroup/enhanced-ai-agent-tg/1234567890123456 \
    --targets Id=i-1234567890abcdef0
```

### Google Cloud Platform

#### 1. Compute Engine Deployment
```bash
# Create instance
gcloud compute instances create enhanced-ai-agent \
    --image-family ubuntu-2004-lts \
    --image-project ubuntu-os-cloud \
    --machine-type e2-medium \
    --zone us-central1-a \
    --metadata-from-file startup-script=gcp-startup.sh \
    --tags http-server,https-server

# Create firewall rules
gcloud compute firewall-rules create allow-enhanced-ai-agent \
    --allow tcp:8080 \
    --source-ranges 0.0.0.0/0 \
    --target-tags http-server
```

#### 2. GCP Startup Script
```bash
#!/bin/bash
# gcp-startup.sh

# Update system
apt-get update
apt-get install -y docker.io docker-compose git

# Start Docker
systemctl start docker
systemctl enable docker

# Clone and deploy
cd /opt
git clone https://github.com/your-username/enhanced-ai-agent.git
cd enhanced-ai-agent

# Configure for GCP
cp .env.example .env.gcp
sed -i 's/localhost/0.0.0.0/g' .env.gcp

# Start services
docker-compose -f docker-compose.yml -f docker-compose.gcp.yml up -d
```

### Azure Deployment

#### 1. Container Instance
```bash
# Create resource group
az group create --name enhanced-ai-agent-rg --location eastus

# Create container instance
az container create \
    --resource-group enhanced-ai-agent-rg \
    --name enhanced-ai-agent \
    --image your-registry/enhanced-ai-agent:latest \
    --dns-name-label enhanced-ai-agent \
    --ports 8080 \
    --environment-variables \
        AGENT_ENVIRONMENT=production \
        DATABASE_URL=postgresql://user:pass@db.postgres.database.azure.com:5432/enhanced_agent
```

#### 2. App Service Deployment
```bash
# Create App Service plan
az appservice plan create \
    --name enhanced-ai-agent-plan \
    --resource-group enhanced-ai-agent-rg \
    --sku B1 \
    --is-linux

# Create web app
az webapp create \
    --resource-group enhanced-ai-agent-rg \
    --plan enhanced-ai-agent-plan \
    --name enhanced-ai-agent \
    --deployment-container-image-name your-registry/enhanced-ai-agent:latest
```

## Configuration Management

### Environment-Specific Configurations

#### Development Configuration
```python
# config/development.py
import os

class DevelopmentConfig:
    DEBUG = True
    TESTING = False
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://localhost/enhanced_agent_dev')
    
    # Redis
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # Logging
    LOG_LEVEL = 'DEBUG'
    LOG_FILE = 'logs/development.log'
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Features
    ENABLE_DEBUG_TOOLBAR = True
    ENABLE_PROFILER = True
```

#### Production Configuration
```python
# config/production.py
import os

class ProductionConfig:
    DEBUG = False
    TESTING = False
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL')
    DATABASE_POOL_SIZE = 20
    DATABASE_POOL_TIMEOUT = 30
    
    # Redis
    REDIS_URL = os.getenv('REDIS_URL')
    REDIS_POOL_SIZE = 50
    
    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = '/home/agent/logs/production.log'
    LOG_MAX_SIZE = 100 * 1024 * 1024  # 100MB
    LOG_BACKUP_COUNT = 10
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY')
    JWT_SECRET = os.getenv('JWT_SECRET')
    ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '').split(',')
    
    # Performance
    CACHE_TIMEOUT = 3600
    RATE_LIMIT = '1000/hour'
    
    # Features
    ENABLE_DEBUG_TOOLBAR = False
    ENABLE_PROFILER = False
```

### Configuration Loading
```python
# config/__init__.py
import os
from .development import DevelopmentConfig
from .production import ProductionConfig
from .testing import TestingConfig

config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}

def get_config():
    env = os.getenv('AGENT_ENVIRONMENT', 'development')
    return config_map.get(env, DevelopmentConfig)
```

## Monitoring and Logging

### 1. Application Logging
```python
# logging_config.py
import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging(config):
    """Setup application logging."""
    
    # Create logs directory
    log_dir = os.path.dirname(config.LOG_FILE)
    os.makedirs(log_dir, exist_ok=True)
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            # File handler with rotation
            logging.handlers.RotatingFileHandler(
                config.LOG_FILE,
                maxBytes=config.LOG_MAX_SIZE,
                backupCount=config.LOG_BACKUP_COUNT
            ),
            # Console handler
            logging.StreamHandler()
        ]
    )
    
    # Configure specific loggers
    loggers = {
        'enhanced_agent': logging.INFO,
        'werkzeug': logging.WARNING,
        'urllib3': logging.WARNING,
        'requests': logging.WARNING
    }
    
    for logger_name, level in loggers.items():
        logger = logging.getLogger(logger_name)
        logger.setLevel(level)
```

### 2. System Monitoring
```bash
# monitoring/system_monitor.sh
#!/bin/bash

# System monitoring script
LOG_FILE="/home/agent/logs/system_monitor.log"
ALERT_EMAIL="admin@your-domain.com"

# Function to log with timestamp
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Check CPU usage
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')
if (( $(echo "$CPU_USAGE > 80" | bc -l) )); then
    log_message "HIGH CPU USAGE: $CPU_USAGE%"
    echo "High CPU usage detected: $CPU_USAGE%" | mail -s "System Alert" "$ALERT_EMAIL"
fi

# Check memory usage
MEMORY_USAGE=$(free | grep Mem | awk '{printf("%.2f", $3/$2 * 100.0)}')
if (( $(echo "$MEMORY_USAGE > 85" | bc -l) )); then
    log_message "HIGH MEMORY USAGE: $MEMORY_USAGE%"
    echo "High memory usage detected: $MEMORY_USAGE%" | mail -s "System Alert" "$ALERT_EMAIL"
fi

# Check disk usage
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 85 ]; then
    log_message "HIGH DISK USAGE: $DISK_USAGE%"
    echo "High disk usage detected: $DISK_USAGE%" | mail -s "System Alert" "$ALERT_EMAIL"
fi

# Check service status
if ! systemctl is-active --quiet enhanced-ai-agent; then
    log_message "SERVICE DOWN: enhanced-ai-agent"
    echo "Enhanced AI Agent service is down" | mail -s "Service Alert" "$ALERT_EMAIL"
    systemctl restart enhanced-ai-agent
fi

# Check database connectivity
if ! pg_isready -h localhost -p 5432 -U agent_user; then
    log_message "DATABASE CONNECTION FAILED"
    echo "Database connection failed" | mail -s "Database Alert" "$ALERT_EMAIL"
fi

# Check Redis connectivity
if ! redis-cli ping > /dev/null 2>&1; then
    log_message "REDIS CONNECTION FAILED"
    echo "Redis connection failed" | mail -s "Redis Alert" "$ALERT_EMAIL"
fi
```

### 3. Application Health Checks
```python
# health_check.py
import time
import psutil
import redis
import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/health')
def health_check():
    """Comprehensive health check endpoint."""
    
    health_status = {
        'status': 'healthy',
        'timestamp': time.time(),
        'checks': {}
    }
    
    # System resources
    health_status['checks']['cpu'] = {
        'usage_percent': psutil.cpu_percent(interval=1),
        'status': 'ok'
    }
    
    health_status['checks']['memory'] = {
        'usage_percent': psutil.virtual_memory().percent,
        'available_gb': round(psutil.virtual_memory().available / (1024**3), 2),
        'status': 'ok'
    }
    
    health_status['checks']['disk'] = {
        'usage_percent': psutil.disk_usage('/').percent,
        'free_gb': round(psutil.disk_usage('/').free / (1024**3), 2),
        'status': 'ok'
    }
    
    # Database connectivity
    try:
        conn = psycopg2.connect(DATABASE_URL)
        conn.close()
        health_status['checks']['database'] = {'status': 'ok'}
    except Exception as e:
        health_status['checks']['database'] = {
            'status': 'error',
            'error': str(e)
        }
        health_status['status'] = 'unhealthy'
    
    # Redis connectivity
    try:
        r = redis.from_url(REDIS_URL)
        r.ping()
        health_status['checks']['redis'] = {'status': 'ok'}
    except Exception as e:
        health_status['checks']['redis'] = {
            'status': 'error',
            'error': str(e)
        }
        health_status['status'] = 'unhealthy'
    
    # Set overall status based on critical checks
    if health_status['checks']['memory']['usage_percent'] > 90:
        health_status['status'] = 'warning'
    
    if health_status['checks']['disk']['usage_percent'] > 95:
        health_status['status'] = 'critical'
    
    return jsonify(health_status)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)
```

## Security Hardening

### 1. System Security
```bash
# security_hardening.sh
#!/bin/bash

# Update system
apt-get update && apt-get upgrade -y

# Install security tools
apt-get install -y fail2ban ufw rkhunter chkrootkit

# Configure firewall
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

# Configure fail2ban
cat > /etc/fail2ban/jail.local << EOF
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log

[nginx-http-auth]
enabled = true
filter = nginx-http-auth
logpath = /var/log/nginx/error.log

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
logpath = /var/log/nginx/error.log
EOF

systemctl restart fail2ban

# Secure shared memory
echo "tmpfs /run/shm tmpfs defaults,noexec,nosuid 0 0" >> /etc/fstab

# Disable unused network protocols
echo "install dccp /bin/true" >> /etc/modprobe.d/blacklist-rare-network.conf
echo "install sctp /bin/true" >> /etc/modprobe.d/blacklist-rare-network.conf
echo "install rds /bin/true" >> /etc/modprobe.d/blacklist-rare-network.conf
echo "install tipc /bin/true" >> /etc/modprobe.d/blacklist-rare-network.conf

# Set kernel parameters
cat > /etc/sysctl.d/99-security.conf << EOF
# IP Spoofing protection
net.ipv4.conf.default.rp_filter = 1
net.ipv4.conf.all.rp_filter = 1

# Ignore ICMP redirects
net.ipv4.conf.all.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0

# Ignore send redirects
net.ipv4.conf.all.send_redirects = 0

# Disable source packet routing
net.ipv4.conf.all.accept_source_route = 0
net.ipv6.conf.all.accept_source_route = 0

# Log Martians
net.ipv4.conf.all.log_martians = 1

# Ignore ping requests
net.ipv4.icmp_echo_ignore_all = 1
EOF

sysctl -p /etc/sysctl.d/99-security.conf
```

### 2. Application Security
```python
# security.py
import os
import hashlib
import secrets
from functools import wraps
from flask import request, jsonify, current_app
import jwt
import bcrypt

class SecurityManager:
    """Application security manager."""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize security for Flask app."""
        app.config.setdefault('SECRET_KEY', secrets.token_hex(32))
        app.config.setdefault('JWT_SECRET', secrets.token_hex(32))
        app.config.setdefault('BCRYPT_ROUNDS', 12)
        
        # Security headers
        @app.after_request
        def add_security_headers(response):
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response.headers['Content-Security-Policy'] = "default-src 'self'"
            return response
    
    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        return bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(rounds=current_app.config['BCRYPT_ROUNDS'])
        ).decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def generate_token(self, payload: dict, expires_in: int = 3600) -> str:
        """Generate a JWT token."""
        payload['exp'] = time.time() + expires_in
        return jwt.encode(
            payload,
            current_app.config['JWT_SECRET'],
            algorithm='HS256'
        )
    
    def verify_token(self, token: str) -> dict:
        """Verify and decode a JWT token."""
        try:
            return jwt.decode(
                token,
                current_app.config['JWT_SECRET'],
                algorithms=['HS256']
            )
        except jwt.ExpiredSignatureError:
            raise ValueError('Token has expired')
        except jwt.InvalidTokenError:
            raise ValueError('Invalid token')
    
    def require_auth(self, f):
        """Decorator to require authentication."""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({'error': 'No token provided'}), 401
            
            try:
                if token.startswith('Bearer '):
                    token = token[7:]
                payload = self.verify_token(token)
                request.user = payload
            except ValueError as e:
                return jsonify({'error': str(e)}), 401
            
            return f(*args, **kwargs)
        return decorated_function
    
    def rate_limit(self, max_requests: int = 100, window: int = 3600):
        """Rate limiting decorator."""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                client_ip = request.remote_addr
                key = f"rate_limit:{client_ip}:{f.__name__}"
                
                # Check current request count
                current_requests = redis_client.get(key)
                if current_requests and int(current_requests) >= max_requests:
                    return jsonify({'error': 'Rate limit exceeded'}), 429
                
                # Increment request count
                pipe = redis_client.pipeline()
                pipe.incr(key)
                pipe.expire(key, window)
                pipe.execute()
                
                return f(*args, **kwargs)
            return decorated_function
        return decorator

# Initialize security manager
security = SecurityManager()
```

## Backup and Recovery

### 1. Database Backup
```bash
# backup_database.sh
#!/bin/bash

BACKUP_DIR="/home/agent/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="enhanced_agent_prod"
DB_USER="agent_user"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Create database backup
pg_dump -h localhost -U "$DB_USER" -d "$DB_NAME" -f "$BACKUP_DIR/db_backup_$DATE.sql"

# Compress backup
gzip "$BACKUP_DIR/db_backup_$DATE.sql"

# Upload to S3 (optional)
if [ -n "$AWS_S3_BUCKET" ]; then
    aws s3 cp "$BACKUP_DIR/db_backup_$DATE.sql.gz" "s3://$AWS_S3_BUCKET/backups/"
fi

# Clean old backups (keep last 30 days)
find "$BACKUP_DIR" -name "db_backup_*.sql.gz" -mtime +30 -delete

echo "Database backup completed: db_backup_$DATE.sql.gz"
```

### 2. Application Data Backup
```bash
# backup_data.sh
#!/bin/bash

BACKUP_DIR="/home/agent/backups"
DATA_DIR="/home/agent/data"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup application data
tar -czf "$BACKUP_DIR/data_backup_$DATE.tar.gz" -C "$DATA_DIR" .

# Backup configuration files
tar -czf "$BACKUP_DIR/config_backup_$DATE.tar.gz" \
    /home/agent/app/.env.production \
    /etc/nginx/sites-available/enhanced-ai-agent \
    /etc/supervisor/conf.d/enhanced-ai-agent.conf

# Upload to S3 (optional)
if [ -n "$AWS_S3_BUCKET" ]; then
    aws s3 cp "$BACKUP_DIR/data_backup_$DATE.tar.gz" "s3://$AWS_S3_BUCKET/backups/"
    aws s3 cp "$BACKUP_DIR/config_backup_$DATE.tar.gz" "s3://$AWS_S3_BUCKET/backups/"
fi

# Clean old backups
find "$BACKUP_DIR" -name "*_backup_*.tar.gz" -mtime +30 -delete

echo "Data backup completed: data_backup_$DATE.tar.gz"
```

### 3. Automated Backup Schedule
```bash
# Add to crontab
crontab -e

# Daily database backup at 2 AM
0 2 * * * /home/agent/scripts/backup_database.sh

# Weekly data backup on Sundays at 3 AM
0 3 * * 0 /home/agent/scripts/backup_data.sh

# Monthly full system backup on 1st day at 4 AM
0 4 1 * * /home/agent/scripts/backup_full_system.sh
```

### 4. Recovery Procedures
```bash
# restore_database.sh
#!/bin/bash

BACKUP_FILE="$1"
DB_NAME="enhanced_agent_prod"
DB_USER="agent_user"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

# Stop application
sudo supervisorctl stop enhanced_agent:*

# Drop and recreate database
sudo -u postgres psql << EOF
DROP DATABASE IF EXISTS $DB_NAME;
CREATE DATABASE $DB_NAME;
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;
\q
EOF

# Restore database
if [[ "$BACKUP_FILE" == *.gz ]]; then
    gunzip -c "$BACKUP_FILE" | psql -h localhost -U "$DB_USER" -d "$DB_NAME"
else
    psql -h localhost -U "$DB_USER" -d "$DB_NAME" -f "$BACKUP_FILE"
fi

# Start application
sudo supervisorctl start enhanced_agent:*

echo "Database restored from $BACKUP_FILE"
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Application Won't Start
```bash
# Check logs
tail -f /home/agent/logs/error.log

# Check service status
sudo supervisorctl status enhanced_agent:*

# Check system resources
htop
df -h
free -h

# Check port availability
netstat -tlnp | grep :8000

# Restart services
sudo supervisorctl restart enhanced_agent:*
```

#### 2. Database Connection Issues
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test database connection
psql -h localhost -U agent_user -d enhanced_agent_prod

# Check database logs
sudo tail -f /var/log/postgresql/postgresql-*.log

# Reset database connection
sudo systemctl restart postgresql
```

#### 3. High Memory Usage
```bash
# Check memory usage by process
ps aux --sort=-%mem | head -20

# Check for memory leaks
valgrind --tool=memcheck --leak-check=full python enhanced_agent_core.py

# Restart application to free memory
sudo supervisorctl restart enhanced_agent:*

# Add swap space if needed
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### 4. SSL Certificate Issues
```bash
# Check certificate expiration
openssl x509 -in /etc/letsencrypt/live/your-domain.com/cert.pem -text -noout | grep "Not After"

# Renew certificate
sudo certbot renew

# Test SSL configuration
openssl s_client -connect your-domain.com:443 -servername your-domain.com

# Check Nginx configuration
sudo nginx -t
```

#### 5. Performance Issues
```bash
# Check system load
uptime
iostat -x 1

# Profile the application
python -m cProfile -o profile.stats enhanced_agent_core.py

# Analyze slow queries
sudo -u postgres psql enhanced_agent_prod -c "SELECT query, mean_time, calls FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Check network connectivity
ping -c 4 google.com
traceroute google.com
```

### Debug Mode
```bash
# Enable debug mode
export AGENT_DEBUG=true
export AGENT_LOG_LEVEL=DEBUG

# Run with verbose output
python enhanced_agent_core.py --verbose --debug

# Enable SQL query logging
export DATABASE_ECHO=true
```

### Log Analysis
```bash
# Search for errors
grep -i error /home/agent/logs/*.log

# Monitor logs in real-time
tail -f /home/agent/logs/agent.log | grep -i error

# Analyze access patterns
awk '{print $1}' /home/agent/logs/access.log | sort | uniq -c | sort -nr | head -20

# Check response times
awk '{print $10}' /home/agent/logs/access.log | sort -n | tail -20
```

This comprehensive deployment guide provides everything needed to successfully deploy and maintain the Enhanced AI Agent System in various environments, from local development to production cloud deployments.

