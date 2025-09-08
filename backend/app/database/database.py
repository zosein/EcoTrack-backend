from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from urllib.parse import urlparse, quote, quote_plus

# Carregar .env com encoding seguro
load_dotenv(override=True, encoding="utf-8")

def _sanitize_db_url(raw: str) -> str:
   
    if not raw:
        raise ValueError("DATABASE_URL não encontrada no ambiente")

    # Permite 'postgresql://' ou 'postgresql+psycopg2://'
    raw = raw.strip()
    if raw.startswith("postgres://"):
        # compatibilidade antiga do Heroku
        raw = "postgresql" + raw[len("postgres"):]
    if raw.startswith("postgresql://"):
        raw = raw.replace("postgresql://", "postgresql+psycopg2://", 1)

    parsed = urlparse(raw)
    # urlparse não separa user:pass sem netloc; assume netloc padrão
    username = parsed.username or ""
    password = parsed.password or ""
    host = parsed.hostname or "localhost"
    port = parsed.port
    database = parsed.path[1:] if parsed.path.startswith("/") else parsed.path

    # Escapar somente quando necessário (evitar double-encoding)
    def needs_quote(s: str) -> bool:
        safe = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~-"
        return any(ch not in safe for ch in s)

    user_enc = quote(username) if needs_quote(username) else username
    pass_enc = quote_plus(password) if needs_quote(password) else password

    # Reconstruir DSN (sem parâmetros extras)
    if port:
        dsn = f"postgresql+psycopg2://{user_enc}:{pass_enc}@{host}:{port}/{database}"
    else:
        dsn = f"postgresql+psycopg2://{user_enc}:{pass_enc}@{host}/{database}"
    return dsn

def _mask(url: str) -> str:
    # Apenas para logs locais, não imprime senha
    try:
        p = urlparse(url)
        user = p.username or ""
        host = p.hostname or ""
        db = (p.path or "").lstrip("/")
        return f"{p.scheme}://{user}:***@{host}{':' + str(p.port) if p.port else ''}/{db}"
    except Exception:
        return "URL inválida"

RAW_DATABASE_URL = os.getenv("DATABASE_URL")
DATABASE_URL = _sanitize_db_url(RAW_DATABASE_URL)

# Opcional: log local, sem senha (remova em produção)
# print(f"[DB] Conectando: {_mask(DATABASE_URL)}")

engine = create_engine(
    DATABASE_URL,
    echo=False,           # deixe False para não vazar SQL no console
    pool_pre_ping=True,   # evita conexões quebradas
    future=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

# MongoDB
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
mongo_client = MongoClient(MONGODB_URL)
mongo_db = mongo_client.ecotrack