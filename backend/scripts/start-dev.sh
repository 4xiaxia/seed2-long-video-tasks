#!/bin/bash
# Development startup script

set -e

echo "Starting Long Video Backend in development mode..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "Please edit .env with your configuration and run this script again."
    exit 1
fi

# Check if poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "Poetry not found. Installing..."
    curl -sSL https://install.python-poetry.org | python3 -
fi

# Install dependencies
echo "Installing dependencies..."
poetry install

# Run migrations
echo "Running database migrations..."
poetry run alembic upgrade head

# Start services in background
echo "Starting Redis (Docker)..."
docker run -d --name longvideo-redis -p 6379:6379 redis:7-alpine || true

echo "Starting PostgreSQL (Docker)..."
docker run -d --name longvideo-postgres \
    -e POSTGRES_USER=postgres \
    -e POSTGRES_PASSWORD=postgres \
    -e POSTGRES_DB=longvideo \
    -p 5432:5432 \
    postgres:16-alpine || true

echo "Starting MinIO (Docker)..."
docker run -d --name longvideo-minio \
    -p 9000:9000 -p 9001:9001 \
    -e MINIO_ROOT_USER=minioadmin \
    -e MINIO_ROOT_PASSWORD=minioadmin \
    minio/minio server /data --console-address ":9001" || true

sleep 5

# Create MinIO bucket
docker run --rm --network host \
    -e MC_HOST_local=http://minioadmin:minioadmin@localhost:9000 \
    minio/mc mb local/longvideo --ignore-existing || true

echo ""
echo "Services started!"
echo ""
echo "Now start the following in separate terminals:"
echo ""
echo "1. API Server:"
echo "   poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2. Celery Worker (Video):"
echo "   poetry run celery -A app.workers.celery_app worker --loglevel=info -Q video"
echo ""
echo "3. Celery Worker (Generation):"
echo "   poetry run celery -A app.workers.celery_app worker --loglevel=info -Q generation"
echo ""
echo "4. Celery Worker (Export):"
echo "   poetry run celery -A app.workers.celery_app worker --loglevel=info -Q export"
echo ""
echo "5. Celery Beat:"
echo "   poetry run celery -A app.workers.celery_app beat --loglevel=info"
echo ""
echo "6. Flower (optional):"
echo "   poetry run celery -A app.workers.celery_app flower --port=5555"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "MinIO Console: http://localhost:9001 (minioadmin/minioadmin)"
