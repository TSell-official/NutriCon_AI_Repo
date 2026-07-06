# Deployment Guide

## Local Development

### Backend
```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env  # Edit with your Cerebras API key
cd ..
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Docker Deployment

### Build and Run
```bash
docker-compose -f docker/docker-compose.yml up --build
```

### Services
| Service | Port | Description |
|---------|------|-------------|
| Backend | 8000 | FastAPI + Uvicorn |
| Frontend | 5173 | Vite dev / Nginx prod |

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| CEREBRAS_API_KEY | Yes | — | Cerebras API key |
| LLM_PROVIDER | No | cerebras | LLM provider: cerebras/openai/local |
| DATABASE_URL | No | sqlite:///./nutricon.db | Database connection |
| CORS_ORIGINS | No | http://localhost:5173 | Allowed CORS origins |
| SECRET_KEY | Yes | — | App secret key |
| LOG_LEVEL | No | INFO | Logging level |

## Production Checklist
- [ ] Change SECRET_KEY to a random value
- [ ] Set APP_ENV=production and APP_DEBUG=false
- [ ] Configure CORS_ORIGINS for your domain
- [ ] Set up PostgreSQL and update DATABASE_URL
- [ ] Enable HTTPS via reverse proxy (nginx/Caddy)
- [ ] Set up monitoring and log aggregation
