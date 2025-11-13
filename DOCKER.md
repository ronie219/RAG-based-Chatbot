# Docker Setup Guide

This guide explains how to run the RAG Chatbot using Docker and Docker Compose.

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- At least 4GB of available RAM
- 10GB of free disk space (for models and dependencies)

## Quick Start

### 1. Create Environment File

Copy the example environment file:
```bash
cp .env.example .env
```

Or create `.env` manually with the following content:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=*
LLM_MODEL_NAME=gpt2
API_BASE_URL=http://backend:8000
EMBEDDINGS_MODEL=sentence-transformers/all-MiniLM-L6-v2
VECTOR_STORE_PATH=./vector_store
KNOWLEDGE_BASE_PATH=./knowledge_base
LOG_LEVEL=INFO
```

### 2. Build and Start Services

**Development:**
```bash
docker-compose up --build
```

**Production:**
```bash
docker-compose -f docker-compose.prod.yml up --build -d
```

### 3. Access the Application

- **Backend API**: http://localhost:8000
- **Frontend UI**: http://localhost:8501
- **API Endpoint**: http://localhost:8000/api/chat/

## Docker Commands

### Build Images
```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build frontend
```

### Start Services
```bash
# Start in foreground
docker-compose up

# Start in background
docker-compose up -d

# Start specific service
docker-compose up backend
```

### Stop Services
```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Execute Commands in Container
```bash
# Django management commands
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py createsuperuser

# Shell access
docker-compose exec backend bash
docker-compose exec frontend bash
```

### Rebuild After Code Changes
```bash
# Rebuild and restart
docker-compose up --build

# Rebuild specific service
docker-compose build backend && docker-compose up -d backend
```

## Environment Variables

All environment variables are loaded from the `.env` file. Key variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | `django-insecure-change-this-in-production` |
| `DEBUG` | Django debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts | `*` |
| `LLM_MODEL_NAME` | HuggingFace model name | `gpt2` |
| `API_BASE_URL` | Backend API URL | `http://backend:8000` |
| `EMBEDDINGS_MODEL` | Embeddings model name | `sentence-transformers/all-MiniLM-L6-v2` |
| `VECTOR_STORE_PATH` | Path to vector store | `./vector_store` |
| `KNOWLEDGE_BASE_PATH` | Path to knowledge base | `./knowledge_base` |
| `DEVICE` | Device for LLM (cpu/cuda) | Auto-detect |
| `LOG_LEVEL` | Logging level | `INFO` |

## Volumes

The following directories are mounted as volumes:

- `./knowledge_base` → `/app/knowledge_base` - Knowledge base documents
- `./vector_store` → `/app/vector_store` - FAISS vector store
- `./chatbot.log` → `/app/chatbot.log` - Application logs
- `./db.sqlite3` → `/app/db.sqlite3` - Django database

## First Run

On the first run, the containers will:

1. **Download dependencies** (~2-3 minutes)
2. **Download embedding model** (~200MB, ~1 minute)
3. **Download LLM model** (varies by model):
   - GPT-2: ~500MB, ~2 minutes
   - GPT-Neo 1.3B: ~5GB, ~10 minutes
   - GPT-J 6B: ~24GB, ~30+ minutes
4. **Create vector store** from knowledge base (~1-2 minutes)

**Total first-run time: 5-15 minutes** (depending on model and internet speed)

## Troubleshooting

### Issue: Container fails to start

Check logs:
```bash
docker-compose logs backend
docker-compose logs frontend
```

### Issue: Out of memory

1. Use a smaller model: Set `LLM_MODEL_NAME=gpt2` in `.env`
2. Increase Docker memory limit in Docker Desktop settings
3. Close other applications

### Issue: Models not downloading

1. Check internet connection
2. Verify HuggingFace is accessible
3. Check logs for specific errors:
   ```bash
   docker-compose logs backend | grep -i error
   ```

### Issue: Vector store not created

1. Ensure `knowledge_base/` contains `.txt` files
2. Check container logs:
   ```bash
   docker-compose logs backend | grep -i vector
   ```
3. Rebuild vector store:
   ```bash
   docker-compose exec backend rm -rf /app/vector_store/*
   docker-compose restart backend
   ```

### Issue: Frontend can't connect to backend

1. Verify both containers are running:
   ```bash
   docker-compose ps
   ```
2. Check network connectivity:
   ```bash
   docker-compose exec frontend ping backend
   ```
3. Verify `API_BASE_URL` in `.env` is set to `http://backend:8000`

### Issue: Port already in use

Change ports in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Change 8000 to 8001
  - "8502:8501"  # Change 8501 to 8502
```

## Production Deployment

### 1. Update Environment Variables

Edit `.env` for production:
```env
SECRET_KEY=your-strong-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
LLM_MODEL_NAME=gpt2
```

### 2. Use Production Compose File

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Set Up Reverse Proxy (Nginx)

Example Nginx configuration:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://localhost:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4. Use Production Database

Update `docker-compose.prod.yml` to use PostgreSQL:
```yaml
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: rag_chatbot
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DATABASE_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    environment:
      DATABASE_URL: postgresql://postgres:${DATABASE_PASSWORD}@db:5432/rag_chatbot
    depends_on:
      - db
```

## GPU Support (Optional)

To use GPU acceleration for LLM inference:

### 1. Install NVIDIA Docker

Follow instructions: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

### 2. Update docker-compose.yml

```yaml
services:
  backend:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    environment:
      - DEVICE=cuda
```

### 3. Use GPU-enabled Models

Set in `.env`:
```env
LLM_MODEL_NAME=EleutherAI/gpt-neo-1.3B
DEVICE=cuda
```

## Monitoring

### Check Container Status
```bash
docker-compose ps
```

### View Resource Usage
```bash
docker stats
```

### Check Health
```bash
# Backend health
curl http://localhost:8000/api/chat/

# Frontend health
curl http://localhost:8501/_stcore/health
```

## Clean Up

### Remove All Containers and Volumes
```bash
docker-compose down -v
```

### Remove Images
```bash
docker-compose down --rmi all
```

### Complete Cleanup
```bash
docker-compose down -v --rmi all
docker system prune -a
```

## Best Practices

1. **Never commit `.env` file** - Use `.env.example` as template
2. **Use volumes for persistent data** - Knowledge base, vector store, database
3. **Set resource limits** in production:
   ```yaml
   deploy:
     resources:
       limits:
         memory: 4G
         cpus: '2'
   ```
4. **Use health checks** - Already configured in docker-compose.yml
5. **Regular backups** - Backup volumes containing important data
6. **Monitor logs** - Set up log aggregation for production

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/4.0/howto/deployment/checklist/)

