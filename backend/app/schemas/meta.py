from pydantic import BaseModel, ConfigDict
from datetime import datetime, date
from typing import Optional
from enum import Enum


class ConsumoTipo(str, Enum):
    AGUA = "agua"
    ENERGIA = "energia"
    TRANSPORTE = "transporte"
    DESPERDICIO = "desperdicio"

class MetaBase(BaseModel):
    tipo: ConsumoTipo
    meta: float
    periodo: str  # e.g., "mensal", "anual"
    data_inicio: datetime
    data_fim: datetime

class MetaCreate(MetaBase):
    usuario_id: str

class MetaResponse(MetaBase):
    id: int
    usuario_id: str
    criado_em: datetime
    model_config = ConfigDict(from_attributes=True)


