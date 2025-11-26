# Socrates - Quick Start Guide

Get up and running with Socrates in 5 minutes!

## Prerequisites

Before you begin, ensure you have:
- Python 3.9 or higher
- Redis server
- API key for at least one LLM provider (OpenAI, Anthropic, or Gemini)

## Setup Steps

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here
GEMINI_API_KEY=your-key-here
```

### 4. Initialize Database

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Start Redis

In a separate terminal:
```bash
redis-server
```

### 6. Start Celery Worker

In another terminal:
```bash
celery -A socrates worker -l info
```

### 7. Start Django Server

```bash
python manage.py runserver
```

## Quick Usage Examples

### Web Interface

1. Open http://localhost:8000
2. Click "Create New Problem"
3. Fill in:
   - Domain: `math`
   - Description: `Solve: x^2 + 5x + 6 = 0`
4. Click "Submit Problem"
5. Watch the solution process!

### CLI Tool

```bash
# Interactive mode
python cli.py solve --domain math --interactive

# From command line
python cli.py solve \
  --domain math \
  --description "Find the derivative of f(x) = x^3 + 2x^2 - 5x + 1"

# Save to file
python cli.py solve \
  --domain code \
  --file problem.txt \
  --output solution.json
```

### REST API

```bash
# Create problem
curl -X POST http://localhost:8000/api/problems/ \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "math",
    "description": "Prove that the square root of 2 is irrational",
    "solver_provider": "openai",
    "critic_provider": "anthropic"
  }'

# Check status (replace {id} with problem ID)
curl http://localhost:8000/api/problems/{id}/status/

# Get full result
curl http://localhost:8000/api/problems/{id}/
```

## Common Issues

### "API key not configured"
- Make sure you've set the API key in `.env`
- Restart the Django server after changing `.env`

### "Redis connection failed"
- Start Redis: `redis-server`
- Check Redis is running: `redis-cli ping` (should return PONG)

### "Celery worker not processing"
- Make sure Celery worker is running
- Check celery.log for errors
- Restart Celery worker

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check the [framework specification](solver_critic_framework.md)
- Explore the API at http://localhost:8000/api/
- Access admin interface at http://localhost:8000/admin/

## Support

Having issues? Check:
1. All services are running (Redis, Celery, Django)
2. API keys are correctly configured in `.env`
3. Virtual environment is activated
4. Dependencies are installed

For more help, see the full README or create an issue on GitHub.

---

Happy problem solving! 🚀
