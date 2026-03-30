# 🏆 Free LLM Leaderboard

A real-time ranking dashboard for free LLM providers and models. Tracks, scores, and compares free-tier AI models across 9 providers.

![Dashboard Preview](https://img.shields.io/badge/status-live-brightgreen)
![Providers](https://img.shields.io/badge/providers-9-blue)
![Stack](https://img.shields.io/badge/stack-Python%20%2B%20React-orange)

## ✨ Features

- **9 Provider Coverage**: OpenRouter, Groq, Google AI Studio, HuggingFace, GitHub Models, Cloudflare Workers AI, Together AI, Fireworks AI, Cerebras
- **Smart Ranking**: Multi-factor scoring (context window, rate limits, agentic capabilities, coding prowess)
- **Real-time Updates**: WebSocket-powered live dashboard
- **Filtering & Sorting**: Filter by provider, capabilities (tool calling, reasoning, vision, etc.)
- **Color Indicators**: Green/Yellow/Red visual scoring at a glance
- **Export**: Download data as JSON or CSV
- **Auto-Refresh**: Scrapes every 30 minutes automatically
- **Zero Config**: SQLite storage, no external database needed

## 🚀 Quick Start

### Docker (Recommended)

```bash
docker-compose up --d
```

Open http://localhost:3000 — you're live!

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 (frontend proxies to backend on :8000)

## 📊 Scoring Methodology

| Component | Weight | Description |
|-----------|--------|-------------|
| **Context Window** | 25% | Log₂ scale. 1M tokens = 100, 128K ≈ 82, 8K ≈ 60 |
| **Rate Limits** | 30% | Combined RPM + TPM + RPD. Higher = better |
| **Agentic** | 25% | Tool calling (50pts), JSON mode (20pts), reasoning (15pts), multimodal (10pts), vision (5pts) |
| **Coding** | 20% | Code gen (40pts), tool calling (25pts), JSON (15pts), reasoning (15pts), context (5pts) |

### Color Indicators

| Color | Meaning |
|-------|---------|
| 🟢 Green | Score ≥ 70: Excellent |
| 🟡 Yellow | Score 40-69: Good |
| 🔴 Red | Score < 40: Limited |

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                  │
│  TailwindCSS + WebSocket + Sortable Columns         │
├─────────────────────────────────────────────────────┤
│                   Backend (FastAPI)                  │
│  REST API  │  WebSocket  │  Scheduler (30min)       │
├────────────┴─────────────┴─────────────────────────┤
│                 Ranking Engine                       │
│  Context Score + Rate Score + Agentic + Coding      │
├─────────────────────────────────────────────────────┤
│              Scraper Layer (Async)                   │
│  OpenRouter│Groq│Google│HF│GitHub│CF│Together│FW│CB  │
├─────────────────────────────────────────────────────┤
│                    SQLite                            │
│  models │ scrape_runs                               │
└─────────────────────────────────────────────────────┘
```

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/models` | GET | List models (filterable, sortable) |
| `/api/models/{id}` | GET | Get specific model |
| `/api/providers` | GET | List providers with stats |
| `/api/stats` | GET | Dashboard statistics |
| `/api/scrape` | POST | Trigger full scrape |
| `/api/scrape/{provider}` | POST | Trigger provider scrape |
| `/api/export/json` | GET | Export as JSON |
| `/api/export/csv` | GET | Export as CSV |
| `/api/scrape-history` | GET | Scrape run history |
| `/ws` | WebSocket | Real-time updates |

### Query Parameters for `/api/models`

| Parameter | Type | Description |
|-----------|------|-------------|
| `provider` | string | Filter by provider name |
| `tool_calling` | bool | Filter tool calling models |
| `multimodal` | bool | Filter multimodal models |
| `reasoning` | bool | Filter reasoning models |
| `code_gen` | bool | Filter code generation models |
| `vision` | bool | Filter vision models |
| `min_context` | int | Minimum context window |
| `min_rpm` | int | Minimum RPM |
| `min_score` | float | Minimum score |
| `sort_by` | string | Sort field (score, context_window, rpm) |
| `sort_order` | string | asc or desc |
| `limit` | int | Results per page (1-500) |
| `offset` | int | Pagination offset |

## 🔧 Configuration

Environment variables (or `.env` file):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./data/leaderboard.db` | Database connection |
| `SCRAPE_INTERVAL_MINUTES` | `30` | How often to scrape |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed CORS origins |
| `LOG_LEVEL` | `INFO` | Logging level |

## 🧪 Testing

```bash
cd backend
pip install -r requirements.txt pytest pytest-asyncio httpx
pytest -v
```

## 📁 Project Structure

```
free-llm-leaderboard/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app & lifespan
│   │   ├── config.py            # Settings
│   │   ├── models/
│   │   │   └── database.py      # SQLAlchemy models & DB init
│   │   ├── scrapers/
│   │   │   ├── base.py          # Base scraper class
│   │   │   ├── registry.py      # Scraper registry
│   │   │   ├── openrouter.py    # OpenRouter scraper
│   │   │   ├── groq.py          # Groq scraper
│   │   │   ├── google.py        # Google AI Studio scraper
│   │   │   ├── huggingface.py   # HuggingFace scraper
│   │   │   ├── github_models.py # GitHub Models scraper
│   │   │   ├── cloudflare.py    # Cloudflare Workers AI scraper
│   │   │   ├── together.py      # Together AI scraper
│   │   │   ├── fireworks.py     # Fireworks AI scraper
│   │   │   └── cerebras.py      # Cerebras scraper
│   │   ├── services/
│   │   │   ├── ranking.py       # Scoring engine
│   │   │   ├── scraper_service.py # Orchestration service
│   │   │   └── scheduler.py     # APScheduler setup
│   │   └── api/
│   │       ├── routes.py        # REST endpoints
│   │       └── websocket.py     # WebSocket handler
│   ├── tests/
│   │   ├── test_ranking.py      # Ranking engine tests
│   │   ├── test_scrapers.py     # Scraper tests
│   │   └── test_api.py          # API endpoint tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── main.jsx             # Entry point
│   │   ├── App.jsx              # Main app component
│   │   └── index.css            # TailwindCSS styles
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

## 🤝 Contributing

1. Add new providers in `backend/app/scrapers/`
2. Register in `backend/app/scrapers/registry.py`
3. Update model lists with accurate rate limits
4. Run tests before submitting

## 📄 License

MIT — do whatever you want with it.
