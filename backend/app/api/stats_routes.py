from fastapi import APIRouter
from typing import Optional
from app.database.database import SessionLocal
from app.models.consumo import Consumo
from sqlalchemy import func


router = APIRouter(prefix="/api/v1/stats", tags=["stats"])

# Restore simple stats endpoint without extended filter params
@router.get("/{usuario_id}")
async def get_consumo_stats(usuario_id: str):
    db = SessionLocal()
    try:
        rows = db.query(
            Consumo.tipo,
            func.sum(Consumo.quantidade).label("total"),
            func.avg(Consumo.quantidade).label("media"),
            func.count(Consumo.id).label("contagem"),
        ).filter(Consumo.usuario_id == usuario_id).group_by(Consumo.tipo).all()

        carbono_fatores = {
            "agua": 0.0003,
            "energia": 0.05,
            "transporte": 0.2,
            "desperdicio": 1.1,
        }

        total_carbono = 0.0
        total_consumo = 0.0
        statistics = []

        for r in rows:
            tipo_val = r.tipo.value if hasattr(r.tipo, "value") else str(r.tipo)
            total = float(r.total or 0)
            media = float(r.media or 0)
            contagem = int(r.contagem or 0)
            total_carbono += total * float(carbono_fatores.get(tipo_val, 0))
            total_consumo += total
            statistics.append({
                "type": tipo_val,
                "total": total,
                "average": media,
                "count": contagem,
            })

        return {
            "user_id": usuario_id,
            "total_consumption": total_consumo,
            "carbon_footprint": total_carbono,
            "statistics": statistics,
        }
    finally:
        db.close()

@router.get("/comparacao/{usuario_id}")
async def comparar_com_media(usuario_id:str):
    db = SessionLocal()
    try:
        # Média de todos os usuários
        media_query = db.query(
            Consumo.tipo,
            func.avg(Consumo.quantidade).label("media_quantidade")
        ).group_by(Consumo.tipo).all()
        media_dict = {stat.tipo.value: float(stat.media_quantidade) for stat in media_query }

        # Consumo do usuário específico
        user_query = db.query(
            Consumo.tipo,
            func.avg(Consumo.quantidade).label("user_media")
        ).filter(Consumo.usuario_id == usuario_id).group_by(Consumo.tipo).all()

        user_dict = {stat.tipo.value: float(stat.user_media) for stat in user_query }

        # Comparar
        comparacao = {}
        for consumo_tipo in media_dict:
            usuario_valor = user_dict.get(consumo_tipo, 0)
            media_valor = media_dict.get(consumo_tipo, 0)
            comparacao[consumo_tipo] = {
                "usuario_media": usuario_valor,
                "media_geral": media_valor,
                "diferenca": usuario_valor - media_valor,
                "porcentagem": ((usuario_valor - media_valor) / media_valor * 100) if media_valor>0 else 0
            }

        return {
            "usuario_id": usuario_id,
            "comparacao": comparacao
        }
    
    finally:
        db.close()
