from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum

class ConsumoTipo(str, Enum):
    AGUA = "agua"
    ENERGIA = "energia"
    TRANSPORTE = "transporte"
    DESPERDICIO = "desperdicio"

class ConsumoBase(BaseModel):
    tipo: ConsumoTipo
    quantidade: float
    unidade: str
    descricao: Optional[str] = None
    data: Optional[datetime] = None


class ConsumoCreate(ConsumoBase):
    usuario_id: str

class ConsumoResponse(ConsumoBase):
    id: int
    usuario_id: str
    criado_em: datetime
    atualizado_em: datetime
    # Pydantic v2: permitir leitura a partir de objetos ORM (SQLAlchemy)
    model_config = ConfigDict(from_attributes=True)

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
    criado_em: datetime
    model_config = ConfigDict(from_attributes=True)

class ConsumoStats(BaseModel):
    tipo: str
    total: float
    media: float
    contagem: int

class UsuarioConsumoStats(BaseModel):
    usuario_id: str
    stats: list[ConsumoStats]
    total_consumo: float
    carbono_pegada: float

class UsuarioStatResponse(BaseModel):
    usuario_id: int
    total_consumo: float
    consumo_por_categoria: Dict[str, float]
    economia_total: float