from sqlalchemy import Column, Integer, String, Float, DateTime, Enum
from app.database.database import Base
from datetime import datetime
from enum import Enum as PyEnum

class ConsumoTipo(str, PyEnum):
    AGUA = "agua"
    ENERGIA = "energia"
    TRANSPORTE = "transporte"
    DESPERDICIO = "desperdicio"

class Objetivos(Base):
    __tablename__ = "objetivos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(String, index=True)
    tipo = Column(Enum(ConsumoTipo))
    meta = Column(Float)
    periodo = Column(String)  # e.g., "mensal", "anual"
    data_inicio = Column(DateTime)
    data_fim = Column(DateTime)
    criado_em = Column(DateTime, default=datetime.now)
    atualizado_em = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Consumo(Base):
    __tablename__ = "consumos"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(String, index=True)
    tipo = Column(Enum(ConsumoTipo))
    quantidade = Column(Float)
    unidade = Column(String)
    descricao = Column(String, nullable=True)
    data = Column(DateTime, default=datetime.now)
    criado_em = Column(DateTime, default=datetime.now)
    atualizado_em = Column(DateTime, default=datetime.now, onupdate=datetime.now)