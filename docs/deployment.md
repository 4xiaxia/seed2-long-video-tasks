# Deployment Guide

Complete guide for deploying the Seed2 Video Transformer platform to production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Infrastructure Setup](#infrastructure-setup)
3. [Docker Deployment](#docker-deployment)
4. [Database Setup](#database-setup)
5. [Environment Configuration](#environment-configuration)
6. [SSL/TLS Configuration](#ssltls-configuration)
7. [Monitoring Setup](#monitoring-setup)
8. [Backup Strategy](#backup-strategy)
9. [Scaling Considerations](#scaling-considerations)
10. [Health Checks](#health-checks)
11. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

**Minimum (Small Scale):**
- CPU: 4 cores
- RAM: 8 GB
- Storage: 100 GB SSD
- Network: 100 Mbps

**Recommended (Production):**
- CPU: 8+ cores
- RAM: 16+ GB
- Storage: 500 GB SSD (expandable)
- Network: 1 Gbps

### Software Requirements

- Docker 24.0+
- Docker Compose 2.20+
- Git
- OpenSSL (for certificates)

### External Services

Required:
- AWS S3 or S3-compatible storage
- Seedance 2.0 API account
- OpenAI API account

Optional:
- CDN (CloudFlare, AWS CloudFront)
- Monitoring (DataDog, New Relic)
- Log aggregation (ELK, Splunk)

## Infrastructure Setup

### 1. Server Provisioning

Choose your deployment platform:

**AWS EC2:**
```bash
# Launch EC2 instance
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.xlarge \
  --key-name your-key-pair \
  --security-group-ids sg-xxxxxxxxx \
  --subnet-id subnet-xxxxxxxxx \
  --block-device-mappings "DeviceName=/dev/sda1,Ebs={VolumeSize=200}"
```

**DigitalOcean Droplet:**
```bash
# Create droplet via API
curl -X POST "https://api.digitalocean.com/v2/droplets" \
  -H "Authorization: Bearer $DO_TOKEN" \
  -d '{"name":"seed2-video","region":"nyc3","size":"s-4vcpu-8gb","image":"ubuntu-22-04-x64"}'
```

**Manual VPS:**
- Ubuntu 22.04 LTS (recommended)
- Debian 11+
- CentOS 8+

### 2. Initial Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Install system dependencies
sudo apt install -y git curl wget ufw fail2ban
```

### 3. Firewall Configuration

```bash
# Configure UFW
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# Configure fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

## Docker Deployment

### 1. Clone Repository

```bash
# Create application directory
sudo mkdir -p /opt/seed2video
sudo chown $USER:$USER /opt/seed2video
cd /opt/seed2video

# Clone repository
git clone https://github.com/yourusername/seed2-long-video-tasks.git .
```

### 2. Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: seed2-postgres
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups
    networks:
      - seed2-network
    restart: always
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: seed2-redis
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    networks:
      - seed2-network
    restart: always
    healthcheck:
      test: ["CMD", "redis-cli", "--raw", "incr", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: ./backend
      target: production
    container_name: seed2-api
    env_file:
      - .env.production
    environment:
      DATABASE_URL: postgresql+asyncpg://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      CELERY_BROKER_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
    volumes:
      - upload_temp:/tmp/uploads
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - seed2-network
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  worker:
    build:
      context: ./backend
      target: worker
    container_name: seed2-worker
    env_file:
      - .env.production
    environment:
      DATABASE_URL: postgresql+asyncpg://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      CELERY_BROKER_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
    volumes:
      - upload_temp:/tmp/uploads
    depends_on:
      - postgres
      - redis
    networks:
      - seed2-network
    restart: always
    deploy:
      replicas: 2

  beat:
    build:
      context: ./backend
      target: beat
    container_name: seed2-beat
    env_file:
      - .env.production
    environment:
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      CELERY_BROKER_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
    depends_on:
      - redis
    networks:
      - seed2-network
    restart: always

  nginx:
    image: nginx:alpine
    container_name: seed2-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./frontend/out:/usr/share/nginx/html:ro
    depends_on:
      - api
    networks:
      - seed2-network
    restart: always

  frontend:
    build:
      context: ./frontend
      target: production
    container_name: seed2-frontend
    environment:
      NEXT_PUBLIC_API_URL: https://api.yourdomain.com
      NEXT_PUBLIC_WS_URL: wss://api.yourdomain.com
    networks:
      - seed2-network
    restart: always

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  upload_temp:
    driver: local

networks:
  seed2-network:
    driver: bridge
```

### 3. Build and Deploy

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Check status
docker-compose -f docker-compose.prod.yml ps
```

## Database Setup

### 1. Run Migrations

```bash
# Run database migrations
docker-compose -f docker-compose.prod.yml exec api alembic upgrade head

# Verify migrations
docker-compose -f docker-compose.prod.yml exec api alembic current
```

### 2. Create Admin User

```bash
# Connect to API container
docker-compose -f docker-compose.prod.yml exec api python

# In Python shell:
from app.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
import asyncio

async def create_admin():
    async with AsyncSessionLocal() as db:
        admin = User(
            email="admin@yourdomain.com",
            hashed_password=get_password_hash("your-secure-password"),
            full_name="Admin User",
            is_active=True
        )
        db.add(admin)
        await db.commit()
        print("Admin user created")

asyncio.run(create_admin())
```

## Environment Configuration

### Production Environment Variables

Create `.env.production`:

```bash
# Application
APP_NAME=Seed2 Video Transformer
APP_VERSION=1.0.0
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# API
API_V1_PREFIX=/api/v1
HOST=0.0.0.0
PORT=8000

# Security
SECRET_KEY=your-super-secret-key-change-this-immediately
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database
DB_USER=seed2user
DB_PASSWORD=secure-db-password
DB_NAME=seed2video
DATABASE_URL=postgresql+asyncpg://seed2user:secure-db-password@postgres:5432/seed2video
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_PASSWORD=secure-redis-password
REDIS_URL=redis://:secure-redis-password@redis:6379/0
REDIS_CACHE_DB=1

# Celery
CELERY_BROKER_URL=redis://:secure-redis-password@redis:6379/0
CELERY_RESULT_BACKEND=redis://:secure-redis-password@redis:6379/1
CELERY_TASK_ALWAYS_EAGER=false

# AWS S3
S3_ENDPOINT_URL=https://s3.amazonaws.com
S3_ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
S3_SECRET_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
S3_BUCKET_NAME=seed2video-production
S3_REGION=us-east-1
S3_USE_SSL=true

# OpenAI
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_MAX_TOKENS=4000

# Seedance 2.0
SEEDANCE_API_URL=https://api.seedance.com/v2
SEEDANCE_API_KEY=your-seedance-api-key
SEEDANCE_WEBHOOK_SECRET=your-webhook-secret

# CORS
CORS_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=["*"]
CORS_ALLOW_HEADERS=["*"]

# File Upload
MAX_UPLOAD_SIZE=5368709120
ALLOWED_VIDEO_FORMATS=["mp4","mov","avi","mkv","webm"]

# Processing
WHISPER_MODEL=base
SCENE_DETECTION_THRESHOLD=27.0
MAX_CONCURRENT_TASKS=4

# Export
EXPORT_FORMATS=["mp4","mov","webm"]
EXPORT_PRESETS=["1080p","720p","480p","instagram","tiktok","youtube"]
```

### Security Checklist

- [ ] Change all default passwords
- [ ] Generate strong SECRET_KEY: `openssl rand -hex 32`
- [ ] Use environment-specific credentials
- [ ] Enable SSL/TLS for all services
- [ ] Restrict database access to local network
- [ ] Configure firewall rules
- [ ] Enable fail2ban
- [ ] Set up SSH key authentication
- [ ] Disable root login
- [ ] Regular security updates

## SSL/TLS Configuration

### 1. Obtain SSL Certificate

**Let's Encrypt (Recommended):**

```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

**Manual Certificate:**

```bash
# Create SSL directory
mkdir -p nginx/ssl

# Copy your certificates
cp /path/to/certificate.crt nginx/ssl/
cp /path/to/private.key nginx/ssl/
cp /path/to/ca_bundle.crt nginx/ssl/
```

### 2. Nginx Configuration

Create `nginx/nginx.conf`:

```nginx
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 5G;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript
               application/json application/javascript application/xml+rss;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/s;
    limit_req_zone $binary_remote_addr zone=auth_limit:10m rate=10r/m;

    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    # API Backend
    upstream backend {
        server api:8000;
    }

    # Frontend
    upstream frontend {
        server frontend:3000;
    }

    # HTTPS Server
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/certificate.crt;
        ssl_certificate_key /etc/nginx/ssl/private.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
        }

        # API
        location /api {
            limit_req zone=api_limit burst=20 nodelay;

            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 300s;
            proxy_connect_timeout 75s;
        }

        # Authentication endpoints (stricter rate limit)
        location /api/v1/auth {
            limit_req zone=auth_limit burst=5 nodelay;

            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket
        location /ws {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_read_timeout 86400;
        }

        # API Docs
        location /docs {
            proxy_pass http://backend;
            proxy_set_header Host $host;
        }
    }
}
```

## Monitoring Setup

### 1. Health Check Endpoint

The API includes a health check endpoint:

```bash
# Check API health
curl https://yourdomain.com/health

# Response
{
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "celery": "active"
}
```

### 2. Prometheus Metrics

Add to `docker-compose.prod.yml`:

```yaml
  prometheus:
    image: prom/prometheus:latest
    container_name: seed2-prometheus
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    ports:
      - "9090:9090"
    networks:
      - seed2-network
    restart: always

  grafana:
    image: grafana/grafana:latest
    container_name: seed2-grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=secure-password
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/dashboards:/etc/grafana/provisioning/dashboards
    ports:
      - "3001:3000"
    networks:
      - seed2-network
    restart: always
```

Create `monitoring/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'seed2-api'
    static_configs:
      - targets: ['api:8000']

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:5432']

  - job_name: 'redis'
    static_configs:
      - targets: ['redis:6379']
```

### 3. Log Aggregation

```bash
# Install filebeat
docker run -d \
  --name=seed2-filebeat \
  --user=root \
  --volume="$(pwd)/filebeat.yml:/usr/share/filebeat/filebeat.yml:ro" \
  --volume="/var/lib/docker/containers:/var/lib/docker/containers:ro" \
  --volume="/var/run/docker.sock:/var/run/docker.sock:ro" \
  docker.elastic.co/beats/filebeat:8.11.0
```

## Backup Strategy

### 1. Database Backups

Create backup script `scripts/backup-db.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/opt/seed2video/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/db_backup_$DATE.sql.gz"

# Create backup
docker-compose -f docker-compose.prod.yml exec -T postgres \
  pg_dump -U seed2user seed2video | gzip > "$BACKUP_FILE"

# Upload to S3
aws s3 cp "$BACKUP_FILE" s3://your-backup-bucket/database/

# Delete old backups (keep last 30 days)
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

### 2. Automated Backups

```bash
# Add to crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * /opt/seed2video/scripts/backup-db.sh >> /var/log/seed2-backup.log 2>&1
```

### 3. Redis Backups

```bash
# Manual backup
docker-compose -f docker-compose.prod.yml exec redis redis-cli BGSAVE

# Copy RDB file
docker cp seed2-redis:/data/dump.rdb ./backups/redis-$(date +%Y%m%d).rdb
```

## Scaling Considerations

### Horizontal Scaling

**Multiple Worker Instances:**

```yaml
  worker:
    # ... existing config ...
    deploy:
      replicas: 4  # Run 4 worker instances
```

**Load Balancing:**

Use AWS ELB, DigitalOcean Load Balancer, or HAProxy:

```nginx
upstream backend_cluster {
    least_conn;
    server api1:8000;
    server api2:8000;
    server api3:8000;
}
```

### Vertical Scaling

**Increase Container Resources:**

```yaml
  api:
    # ... existing config ...
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

### Database Optimization

```sql
-- Create indexes
CREATE INDEX idx_videos_project_id ON videos(project_id);
CREATE INDEX idx_videos_status ON videos(processing_status);
CREATE INDEX idx_generations_project_id ON generations(project_id);

-- Enable connection pooling
ALTER SYSTEM SET max_connections = 200;
ALTER SYSTEM SET shared_buffers = '2GB';
ALTER SYSTEM SET effective_cache_size = '6GB';
```

## Health Checks

### Service Health Monitoring

Create `scripts/health-check.sh`:

```bash
#!/bin/bash

check_service() {
    SERVICE=$1
    URL=$2

    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" $URL)

    if [ $HTTP_CODE -eq 200 ]; then
        echo "✓ $SERVICE is healthy"
        return 0
    else
        echo "✗ $SERVICE is unhealthy (HTTP $HTTP_CODE)"
        return 1
    fi
}

check_service "API" "https://yourdomain.com/health"
check_service "Frontend" "https://yourdomain.com/"

# Check database
docker-compose -f docker-compose.prod.yml exec -T postgres pg_isready -U seed2user
if [ $? -eq 0 ]; then
    echo "✓ Database is healthy"
else
    echo "✗ Database is unhealthy"
fi

# Check Redis
docker-compose -f docker-compose.prod.yml exec -T redis redis-cli ping
if [ $? -eq 0 ]; then
    echo "✓ Redis is healthy"
else
    echo "✗ Redis is unhealthy"
fi
```

Run every 5 minutes via cron:

```bash
*/5 * * * * /opt/seed2video/scripts/health-check.sh >> /var/log/seed2-health.log 2>&1
```

## Troubleshooting

### Common Issues

**1. Container Won't Start**

```bash
# Check logs
docker-compose logs api

# Check container status
docker-compose ps

# Restart specific service
docker-compose restart api
```

**2. Database Connection Failed**

```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Verify connection
docker-compose exec api python -c "from app.database import engine; print(engine)"

# Check migrations
docker-compose exec api alembic current
```

**3. Celery Worker Issues**

```bash
# Check worker logs
docker-compose logs worker

# Restart workers
docker-compose restart worker

# Monitor tasks
docker-compose exec worker celery -A app.workers.celery_app inspect active
```

**4. High Memory Usage**

```bash
# Check container stats
docker stats

# Restart services with memory limits
docker-compose -f docker-compose.prod.yml up -d --force-recreate
```

**5. SSL Certificate Expired**

```bash
# Renew Let's Encrypt certificate
sudo certbot renew

# Reload nginx
docker-compose exec nginx nginx -s reload
```

### Performance Tuning

**PostgreSQL:**

```sql
-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM videos WHERE processing_status = 'completed';

-- Vacuum database
VACUUM ANALYZE;

-- Check slow queries
SELECT query, calls, total_time, mean_time
FROM pg_stat_statements
ORDER BY total_time DESC
LIMIT 10;
```

**Redis:**

```bash
# Monitor Redis
docker-compose exec redis redis-cli --stat

# Check memory usage
docker-compose exec redis redis-cli INFO memory
```

### Rollback Procedure

```bash
# 1. Stop services
docker-compose -f docker-compose.prod.yml down

# 2. Restore database backup
gunzip < backups/db_backup_20240216_020000.sql.gz | \
  docker-compose exec -T postgres psql -U seed2user seed2video

# 3. Checkout previous version
git checkout v1.0.0

# 4. Restart services
docker-compose -f docker-compose.prod.yml up -d
```

## Maintenance Windows

Schedule regular maintenance:

```bash
# Create maintenance script
cat > scripts/maintenance.sh << 'EOF'
#!/bin/bash
echo "Starting maintenance..."

# 1. Database optimization
docker-compose exec -T postgres psql -U seed2user seed2video -c "VACUUM ANALYZE;"

# 2. Clear old logs
find /var/log/seed2-*.log -mtime +30 -delete

# 3. Clean up old exports
# Implementation depends on your retention policy

# 4. Update Docker images
docker-compose pull

# 5. Restart services with zero downtime
docker-compose up -d --no-deps --build api

echo "Maintenance completed"
EOF

chmod +x scripts/maintenance.sh
```

Run weekly:

```bash
# Add to crontab
0 3 * * 0 /opt/seed2video/scripts/maintenance.sh >> /var/log/seed2-maintenance.log 2>&1
```

## Security Best Practices

1. Regular security updates: `sudo apt update && sudo apt upgrade`
2. Monitor access logs: `tail -f /var/log/nginx/access.log`
3. Use strong passwords and rotate regularly
4. Enable 2FA for admin accounts
5. Regular security audits
6. Keep dependencies updated
7. Monitor for vulnerabilities
8. Implement rate limiting
9. Use WAF (Web Application Firewall)
10. Regular penetration testing

## Support

For deployment support:
- Documentation: https://docs.seed2video.com/deployment
- Email: devops@seed2video.com
- Slack: #deployment channel
