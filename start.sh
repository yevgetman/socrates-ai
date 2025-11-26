#!/bin/bash

# Socrates Startup Script
# This script helps you start all required services

set -e

echo "=================================="
echo "Socrates - Adversarial LLM Framework"
echo "=================================="
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  Warning: Virtual environment not activated"
    echo "Please run: source venv/bin/activate"
    echo ""
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found"
    echo "Please copy .env.example to .env and configure your API keys"
    echo "  cp .env.example .env"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if Redis is running
if ! redis-cli ping > /dev/null 2>&1; then
    echo "❌ Error: Redis is not running"
    echo "Please start Redis in a separate terminal:"
    echo "  redis-server"
    exit 1
fi

echo "✓ Redis is running"

# Run migrations
echo ""
echo "Running database migrations..."
python manage.py migrate

# Create static directory if it doesn't exist
mkdir -p static

echo ""
echo "✓ Setup complete!"
echo ""
echo "Starting services..."
echo ""

# Start services in background
echo "Starting Celery worker..."
celery -A socrates worker -l info > celery.log 2>&1 &
CELERY_PID=$!
echo "✓ Celery worker started (PID: $CELERY_PID)"

echo ""
echo "Starting Django development server..."
python manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!
echo "✓ Django server started (PID: $DJANGO_PID)"

echo ""
echo "=================================="
echo "🚀 Socrates is running!"
echo "=================================="
echo ""
echo "Web Interface: http://localhost:8000"
echo "API Docs: http://localhost:8000/api/"
echo "Admin: http://localhost:8000/admin/"
echo ""
echo "Logs:"
echo "  Django: This terminal"
echo "  Celery: celery.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for Django process
wait $DJANGO_PID

# Cleanup
echo ""
echo "Stopping services..."
kill $CELERY_PID 2>/dev/null || true
echo "✓ Services stopped"
