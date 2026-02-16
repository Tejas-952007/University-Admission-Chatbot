# 🚀 Deployment Guide

Complete guide for deploying the University Admission Chatbot to production environments.

---

## Table of Contents

1. [Deployment Options](#deployment-options)
2. [Local Development](#local-development)
3. [Production Deployment](#production-deployment)
4. [Cloud Platforms](#cloud-platforms)
5. [Docker Deployment](#docker-deployment)
6. [Environment Configuration](#environment-configuration)
7. [Security Hardening](#security-hardening)
8. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Deployment Options

| Environment | Use Case | Complexity | Cost |
|-------------|----------|------------|------|
| **Local** | Development, Testing | Low | Free |
| **VPS** | Small-scale production | Medium | $5-20/month |
| **Heroku** | Quick deployment | Low | $7-25/month |
| **AWS/GCP** | Enterprise-scale | High | Variable |
| **Docker** | Containerized deployment | Medium | Depends on host |

---

## Local Development

### Prerequisites
- Python 3.8+
- 4GB RAM minimum
- 2GB free disk space

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Tejas-952007/University-Admission-Chatbot.git
cd University-Admission-Chatbot

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
nano .env  # Add your GEMINI_API_KEY

# 5. Initialize vector database
python setup_rag.py

# 6. Run development server
python app.py
```

**Access**: http://localhost:5001

---

## Production Deployment

### Option 1: Linux VPS (Ubuntu 22.04)

#### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.10 python3.10-venv python3-pip nginx git -y

# Create application user
sudo useradd -m -s /bin/bash chatbot
sudo su - chatbot
```

#### Step 2: Application Setup

```bash
# Clone repository
cd ~
git clone https://github.com/Tejas-952007/University-Admission-Chatbot.git
cd University-Admission-Chatbot

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn  # Production WSGI server

# Configure environment
nano .env
# Add:
# GEMINI_API_KEY=your_key_here
# PORT=8000

# Initialize vector database
python setup_rag.py
```

#### Step 3: Systemd Service

Create `/etc/systemd/system/chatbot.service`:

```ini
[Unit]
Description=University Admission Chatbot
After=network.target

[Service]
Type=notify
User=chatbot
Group=chatbot
WorkingDirectory=/home/chatbot/University-Admission-Chatbot
Environment="PATH=/home/chatbot/University-Admission-Chatbot/venv/bin"
ExecStart=/home/chatbot/University-Admission-Chatbot/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:8000 \
    --timeout 120 \
    --access-logfile /var/log/chatbot/access.log \
    --error-logfile /var/log/chatbot/error.log \
    app:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Start service**:
```bash
sudo mkdir -p /var/log/chatbot
sudo chown chatbot:chatbot /var/log/chatbot

sudo systemctl daemon-reload
sudo systemctl start chatbot
sudo systemctl enable chatbot
sudo systemctl status chatbot
```

#### Step 4: Nginx Reverse Proxy

Create `/etc/nginx/sites-available/chatbot`:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeout settings
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Static files (if any)
    location /static {
        alias /home/chatbot/University-Admission-Chatbot/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

**Enable site**:
```bash
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Step 5: SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

**HTTPS Configuration** (automatically added by certbot):
```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # Strong SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384';
    ssl_prefer_server_ciphers on;

    # ... rest of config
}
```

---

## Cloud Platforms

### Heroku Deployment

#### Step 1: Prepare Files

Create `Procfile`:
```
web: gunicorn --workers 4 --timeout 120 app:app
```

Create `runtime.txt`:
```
python-3.10.12
```

Update `requirements.txt`:
```
# ... existing dependencies
gunicorn==21.2.0
```

#### Step 2: Deploy

```bash
# Login to Heroku
heroku login

# Create app
heroku create your-chatbot-app

# Set environment variables
heroku config:set GEMINI_API_KEY=your_api_key_here
heroku config:set PORT=8000

# Deploy
git push heroku main

# Initialize vector database (one-time)
heroku run python setup_rag.py

# View logs
heroku logs --tail
```

**Access**: https://your-chatbot-app.herokuapp.com

---

### AWS EC2 Deployment

#### Launch Instance

1. **AMI**: Ubuntu Server 22.04 LTS
2. **Instance Type**: t2.medium (4GB RAM)
3. **Storage**: 20GB gp3
4. **Security Group**:
   - Port 22 (SSH) - Your IP only
   - Port 80 (HTTP) - 0.0.0.0/0
   - Port 443 (HTTPS) - 0.0.0.0/0

#### Setup (Same as VPS above)

```bash
ssh -i your-key.pem ubuntu@ec2-xx-xx-xx-xx.compute.amazonaws.com
# Follow VPS setup steps
```

#### Optional: Use AWS Secrets Manager

```python
import boto3

def get_secret():
    client = boto3.client('secretsmanager', region_name='us-east-1')
    response = client.get_secret_value(SecretId='chatbot/gemini-key')
    return json.loads(response['SecretString'])['GEMINI_API_KEY']
```

---

### Google Cloud Run (Serverless)

#### Step 1: Dockerize Application

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Initialize vector database
RUN python setup_rag.py

# Expose port
ENV PORT=8080
EXPOSE 8080

# Run with gunicorn
CMD exec gunicorn --bind :$PORT --workers 2 --threads 4 --timeout 120 app:app
```

#### Step 2: Deploy to Cloud Run

```bash
# Build and push image
gcloud builds submit --tag gcr.io/your-project-id/chatbot

# Deploy
gcloud run deploy chatbot \
    --image gcr.io/your-project-id/chatbot \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GEMINI_API_KEY=your_api_key

# Get URL
gcloud run services describe chatbot --region us-central1 --format 'value(status.url)'
```

---

## Docker Deployment

### Dockerfile (Optimized)

```dockerfile
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 chatbot && chown -R chatbot:chatbot /app
USER chatbot

# Initialize vector database
RUN python setup_rag.py

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/')"

# Run application
CMD ["gunicorn", "--workers", "4", "--bind", "0.0.0.0:8000", "--timeout", "120", "app:app"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  chatbot:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - PORT=8000
    volumes:
      - ./chroma_db:/app/chroma_db  # Persist vector database
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 5s
      retries: 3

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - chatbot
    restart: unless-stopped
```

### Commands

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f chatbot

# Stop
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

---

## Environment Configuration

### Production .env Template

```env
# === Required ===
GEMINI_API_KEY=your_production_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# === Application ===
PORT=8000
FLASK_ENV=production
SECRET_KEY=generate_random_secret_key_here

# === Rate Limiting ===
RATE_LIMIT=100 per hour

# === ScaleDown.ai (Optional) ===
SCALEDOWN_API_KEY=your_scaledown_key
SCALEDOWN_API_URL=https://api.scaledown.xyz
SCALEDOWN_RATE=auto

# === Vector Database ===
LOCAL_KB_FIRST=1
LOCAL_KB_MIN_SCORE=0.5
LOCAL_KB_DEBUG=0

# === Logging ===
LOG_LEVEL=INFO
LOG_FILE=/var/log/chatbot/app.log
```

### Generate Secret Key

```python
import secrets
print(secrets.token_hex(32))
```

---

## Security Hardening

### 1. Environment Variables

**Never commit `.env` to git**:
```bash
echo ".env" >> .gitignore
```

### 2. API Key Rotation

```bash
# Rotate Gemini API key every 90 days
# Update .env and restart service
sudo systemctl restart chatbot
```

### 3. Firewall Configuration

```bash
# Ubuntu UFW
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

### 4. Rate Limiting (Production)

Update `app.py`:
```python
Config.RATE_LIMIT = "100 per hour"  # More strict for production
```

### 5. HTTPS Only

Add to Nginx config:
```nginx
# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

### 6. API Request Validation

```python
# Add to app.py
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
```

---

## Monitoring & Maintenance

### Log Management

**View logs**:
```bash
# Systemd service logs
sudo journalctl -u chatbot -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Application logs
tail -f /var/log/chatbot/access.log
tail -f /var/log/chatbot/error.log
```

**Log rotation** (`/etc/logrotate.d/chatbot`):
```
/var/log/chatbot/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 chatbot chatbot
    sharedscripts
    postrotate
        systemctl reload chatbot > /dev/null 2>&1 || true
    endscript
}
```

### Health Checks

**Endpoint** (add to `app.py`):
```python
@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "timestamp": time.time(),
        "vector_db": "ok" if collection else "error"
    }), 200
```

**Monitoring script**:
```bash
#!/bin/bash
# /home/chatbot/check_health.sh

RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)

if [ $RESPONSE -ne 200 ]; then
    echo "Health check failed! Restarting service..."
    sudo systemctl restart chatbot
    # Send alert email/SMS
fi
```

**Cron job**:
```cron
*/5 * * * * /home/chatbot/check_health.sh
```

### Performance Monitoring

**Install monitoring tools**:
```bash
pip install prometheus-flask-exporter
```

**Add to app.py**:
```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
# Metrics available at /metrics endpoint
```

### Backup Strategy

**Backup script** (`/home/chatbot/backup.sh`):
```bash
#!/bin/bash
BACKUP_DIR="/home/chatbot/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup vector database
tar -czf "$BACKUP_DIR/chroma_db_$DATE.tar.gz" chroma_db/

# Backup knowledge base
cp knowledge_base.json "$BACKUP_DIR/knowledge_base_$DATE.json"

# Keep only last 7 days
find $BACKUP_DIR -type f -mtime +7 -delete
```

**Cron job** (daily at 2 AM):
```cron
0 2 * * * /home/chatbot/backup.sh
```

### Update Procedure

```bash
# 1. Pull latest code
cd ~/University-Admission-Chatbot
git pull origin main

# 2. Activate virtual environment
source venv/bin/activate

# 3. Update dependencies
pip install -r requirements.txt

# 4. Reinitialize vector database (if knowledge_base.json changed)
python setup_rag.py

# 5. Restart service
sudo systemctl restart chatbot

# 6. Verify
curl http://localhost:8000/health
```

---

## Troubleshooting

### Service Won't Start

```bash
# Check logs
sudo journalctl -u chatbot -n 50

# Check permissions
ls -la /home/chatbot/University-Admission-Chatbot

# Test manually
cd ~/University-Admission-Chatbot
source venv/bin/activate
gunicorn --bind 127.0.0.1:8000 app:app
```

### High Memory Usage

```bash
# Check memory
free -h

# Reduce Gunicorn workers
# In systemd service: --workers 2 (instead of 4)

# Restart service
sudo systemctl restart chatbot
```

### Vector Database Issues

```bash
# Reinitialize
cd ~/University-Admission-Chatbot
rm -rf chroma_db/
python setup_rag.py
sudo systemctl restart chatbot
```

### SSL Certificate Expired

```bash
# Renew manually
sudo certbot renew

# Reload Nginx
sudo systemctl reload nginx
```

---

## Performance Tuning

### Gunicorn Configuration

```python
# gunicorn.conf.py
workers = 4  # 2 * CPU cores + 1
worker_class = 'sync'
worker_connections = 1000
timeout = 120
keepalive = 5

# Logging
accesslog = '/var/log/chatbot/access.log'
errorlog = '/var/log/chatbot/error.log'
loglevel = 'info'

# Process naming
proc_name = 'chatbot'
```

Run with:
```bash
gunicorn -c gunicorn.conf.py app:app
```

### Nginx Tuning

```nginx
# worker_processes: number of CPU cores
worker_processes auto;

events {
    worker_connections 2048;
}

http {
    # Enable caching
    proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=chatbot_cache:10m max_size=1g inactive=60m;
    
    server {
        location / {
            proxy_cache chatbot_cache;
            proxy_cache_valid 200 5m;
            # ... rest of config
        }
    }
}
```

---

## Cost Estimation

### AWS EC2 (t2.medium)

| Item | Cost/Month |
|------|------------|
| EC2 Instance | $33.87 |
| 20GB Storage | $2.00 |
| Data Transfer (100GB) | $9.00 |
| **Total** | **~$45/month** |

### Heroku

| Plan | Cost/Month |
|------|------------|
| Hobby Dyno | $7 |
| **Total** | **$7/month** |

### Google Cloud Run

| Item | Cost/Month |
|------|------------|
| Compute (1000 req/day) | $0.24 |
| Memory | $0.40 |
| **Total** | **~$1/month** (low traffic) |

---

## Deployment Checklist

- [ ] Environment variables configured
- [ ] Vector database initialized
- [ ] HTTPS/SSL certificate installed
- [ ] Firewall rules configured
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Monitoring setup
- [ ] Backup strategy implemented
- [ ] Health checks running
- [ ] Domain DNS configured
- [ ] Load testing completed
- [ ] Documentation updated

---

## Support

For deployment issues:
- GitHub Issues: [Report a problem](https://github.com/Tejas-952007/University-Admission-Chatbot/issues)
- Documentation: [Main README](../README.md)

---

**Last Updated**: February 2024  
**Version**: 2.0.0
