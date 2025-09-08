# EcoTrack

Repositório com backend (FastAPI/Python) e frontend (ReactJS/Javascript/TailwindCSS) para monitorar hábitos de consumo com impacto ambiental.

Projeto feito como parte de avaliação do laboratório de desenvolvimento fullstack no meu curso de bacharelado em Engenharia de Software (FAMETRO)

## Estrutura

```
backend/                # API FastAPI + Postgres + Mongo
frontend/
  ecotrack-frontend/    # SPA React servida por Nginx em produção
docker-compose.yml      # Stack de desenvolvimento (Postgres, Mongo, API, Frontend)
docker-compose.prod.yml # Stack de produção (imagens de registry)
```

## Início rápido (Docker Compose)

1. Copie o arquivo de ambiente do backend:

```powershell
Copy-Item backend/.env.example backend/.env
```

2. Suba todos os serviços na raiz do repositório:

```powershell
docker compose up --build
```

URLs padrão:

- Frontend: http://localhost:3000
- API: http://localhost:8000 (OpenAPI em /docs | health em /health)

Notas:

- Em produção e no compose, o frontend (Nginx) faz proxy de `/api/*` → backend na porta 8000.
- O frontend usa Axios com baseURL padrão `'/api/v1'` (ou `REACT_APP_API_BASE_URL` se definida).

## Desenvolvimento local sem Docker

- Backend: veja `backend/README.md` para criar venv, instalar dependências e iniciar o Uvicorn.
- Frontend:

```powershell
cd frontend/ecotrack-frontend
npm install
npm start
```

Por padrão, o CRA proxya `/api` para `http://localhost:8000`. Para apontar diretamente sem proxy:

```powershell
$env:REACT_APP_API_BASE_URL = 'http://localhost:8000/api/v1'; npm start
```

## Variáveis de ambiente (principais)

- Backend (`backend/.env`):
  - `DATABASE_URL` (ex.: `postgresql+psycopg2://ecouser:ecopass@postgres:5432/ecotrack`)
  - `MONGODB_URL` (ex.: `mongodb://mongo:27017/ecotrack`)
  - `CORS_ALLOW_ORIGINS` (ex.: `http://localhost:3000` ou `*` em dev)
- Frontend: `REACT_APP_API_BASE_URL` opcional (senão usa `'/api/v1'`).

## CI

GitHub Actions realiza build do frontend e smoke tests do backend em pushes/PRs para `main`.

## Produção (opcional)

Imagens podem ser referenciadas via `docker-compose.prod.yml` (GHCR). Ajuste `REPO_OWNER` e variáveis no ambiente antes de subir.
