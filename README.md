# Socrates - Adversarial LLM Framework

**Socrates** is a powerful adversarial LLM framework implementing the **Solver + Critic + Referee** pattern for solving complex problems with high accuracy and reliability.

## 🎯 Overview

The framework uses three specialized LLM agents working together:

- **Solver**: Proposes structured solutions with reasoning and tool calls
- **Critic**: Evaluates logic, validates assumptions, and demands revisions
- **Referee** (optional): Produces final validated report with confidence assessment

This adversarial approach ensures solutions are thoroughly vetted through multiple rounds of refinement before delivery.

## ✨ Features

- 🚀 **Django REST API** - Full-featured API for problem submission and result retrieval
- 🌐 **Web Interface** - Beautiful, modern UI for managing problems and viewing solutions
- 💻 **CLI Tool** - Standalone command-line interface for local usage
- 🔄 **Background Processing** - Celery-based task queue for long-running solutions
- 🤖 **Multi-Provider Support** - OpenAI GPT-4, Anthropic Claude, and Google Gemini
- 📊 **Comprehensive Logging** - Detailed execution logs and performance metrics
- 🎨 **Domain Specialization** - Optimized for math, physics, code, logic, and more

## 🏗️ Architecture

```
┌─────────────┐
│   Problem   │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│   Solver    │────▶│   Critic    │
│  (Proposes) │◀────│ (Evaluates) │
└─────────────┘     └──────┬──────┘
       │                   │
       │              Approved?
       │                   │
       └───────┬───────────┘
               │
               ▼
        ┌─────────────┐
        │   Referee   │
        │ (Validates) │
        └──────┬──────┘
               │
               ▼
        ┌─────────────┐
        │  Solution   │
        └─────────────┘
```

## 📦 Installation

### Prerequisites

- Python 3.9+
- Redis (for Celery task queue)
- API keys for at least one LLM provider (OpenAI, Anthropic, or Google Gemini)

### Setup

1. **Clone the repository**
```bash
cd /Users/yev/Sites/socrates
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Run migrations**
```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **Start Redis** (in a separate terminal)
```bash
redis-server
```

7. **Start Celery worker** (in a separate terminal)
```bash
celery -A socrates worker -l info
```

8. **Run development server**
```bash
python manage.py runserver
```

Visit http://localhost:8000 to access the web interface.

## 🚀 Usage

### Web Interface

1. Navigate to http://localhost:8000
2. Click "Create New Problem"
3. Fill in problem details and configuration
4. Submit and monitor progress
5. View results when complete

### REST API

**Create a problem:**
```bash
curl -X POST http://localhost:8000/api/problems/ \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "math",
    "description": "Solve the equation: x^2 + 5x + 6 = 0",
    "solver_provider": "openai",
    "critic_provider": "anthropic",
    "max_rounds": 3,
    "min_confidence": 0.75
  }'
```

**Get problem status:**
```bash
curl http://localhost:8000/api/problems/{problem_id}/status/
```

**Get solution:**
```bash
curl http://localhost:8000/api/problems/{problem_id}/
```

**API Documentation:**
- Browsable API: http://localhost:8000/api/
- Admin Interface: http://localhost:8000/admin/

### CLI Tool

**Solve a problem interactively:**
```bash
python cli.py solve --domain math --interactive
```

**Solve from a file:**
```bash
python cli.py solve --domain physics --file problem.txt
```

**Custom configuration:**
```bash
python cli.py solve \
  --domain code \
  --description "Write a function to reverse a linked list" \
  --solver openai \
  --critic anthropic \
  --referee gemini \
  --max-rounds 5 \
  --output result.json
```

**Check configuration:**
```bash
python cli.py status
```

## ⚙️ Configuration

Key settings in `.env`:

- **API Keys**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`
- **Default Models**: `OPENAI_DEFAULT_MODEL`, `ANTHROPIC_DEFAULT_MODEL`, `GEMINI_DEFAULT_MODEL`
- **Framework**: `MAX_ROUNDS`, `MIN_CONFIDENCE`, `SOLVER_PROVIDER`, `CRITIC_PROVIDER`, `USE_REFEREE`
- **Celery**: `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`

## 📚 Supported Domains

- **Mathematics** - Equations, proofs, calculations
- **Physics** - Problems with dimensional analysis
- **Chemistry** - Molecular calculations, reactions
- **Economics** - Models, sensitivity analysis
- **Code/Programming** - Algorithm design, debugging
- **Logic & Reasoning** - Logical puzzles, deduction
- **Other** - General problem solving

## 🔧 Development

**Run tests:**
```bash
pytest
```

**Format code:**
```bash
black .
```

**Lint:**
```bash
flake8
```

## 📊 Database Models

- **Problem**: Problem specification and execution status
- **SolutionRound**: Each iteration of Solver-Critic loop
- **Solution**: Final validated solution
- **ExecutionLog**: Detailed execution logs

## 🔒 Security Notes

- Never commit API keys to version control
- Use strong `DJANGO_SECRET_KEY` in production
- Set `DEBUG=False` in production
- Configure `ALLOWED_HOSTS` properly
- Use HTTPS in production
- Implement rate limiting for API endpoints

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📧 Support

For issues and questions:
- GitHub Issues: Create an issue
- Documentation: See framework specification in `solver_critic_framework.md`

## 🙏 Acknowledgments

Built on the Solver-Critic-Referee framework for adversarial problem solving with LLMs.

---

**Socrates** - *Making AI think harder about your problems*
