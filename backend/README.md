# EcoTrack Backend

API em FastAPI com PostgreSQL e MongoDB.

## Requisitos

- Python 3.12+
- Postgres e Mongo (quando rodar sem Docker)

## Ambiente

Crie `backend/.env` a partir de `backend/.env.example` e ajuste conforme necessário:

```
DATABASE_URL=postgresql+psycopg2://ecouser:ecopass@postgres:5432/ecotrack
MONGODB_URL=mongodb://mongo:27017/ecotrack
CORS_ALLOW_ORIGINS=*
```

## Rodando com Docker

Na raiz do repositório:

```powershell
docker compose up --build
```

Serviços:

- API: http://localhost:8000 (OpenAPI em /docs | health em /health)
- Postgres, MongoDB

## Rodando localmente (sem Docker)

1. Virtualenv e dependências:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Variables (`.env`): defina `DATABASE_URL`, `MONGODB_URL` e `CORS_ALLOW_ORIGINS`.

3. Inicializar tabelas (opcional, cria metadados):

```powershell
python -m app.database.init_db
```

4. Iniciar servidor:

```powershell
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints úteis

- `GET /health` – verificação de saúde
- `GET /docs` – documentação OpenAPI
- `GET /api/v1/consumo/{usuario_id}` – lista consumos do usuário
- `POST /api/v1/consumo/` – cria consumo
- `GET /api/v1/stats/{usuario_id}` – estatísticas agregadas
- `GET /api/v1/dashboard/{usuario_id}` – dados do dashboard (recentes, metas, distribuição, tendências)

## Notas técnicas

- SQLAlchemy 2.x e Pydantic v2 (respostas usam `model_validate`/`from_attributes`).
- Sanitização do DSN em `app/database/database.py` aceita `postgres://` e normaliza para `postgresql+psycopg2://`.
- CORS configurável via `CORS_ALLOW_ORIGINS` (múltiplos domínios separados por vírgula).
