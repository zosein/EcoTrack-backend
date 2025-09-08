from fastapi import APIRouter, HTTPException
from datetime import date, datetime, timedelta
from app.schemas.consumo import ConsumoResponse, MetaResponse
from app.database.database import SessionLocal
from app.models.consumo import Consumo
from app.models.meta import Meta
from sqlalchemy import func, extract


router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/{usuario_id}")
async def get_dashboard_data(usuario_id: str):
    db = SessionLocal()
    try:
        # Ultimos 5 registros de consumo
        consumo_recente = db.query(Consumo)\
            .filter(Consumo.usuario_id == usuario_id)\
            .order_by(Consumo.criado_em.desc())\
            .limit(5).all()

        # Metas ativas
        metas_atuais = db.query(Meta).filter(Meta.usuario_id == usuario_id).all()

        # Estatísticas por tipo de consumo
        stats = db.query(
            Consumo.tipo,
            func.sum(Consumo.quantidade).label("total")
        ).filter(Consumo.usuario_id == usuario_id)\
         .group_by(Consumo.tipo).all()
        
        # Tendências simples (últimos 30 dias) agregadas por dia
        data_final = datetime.now().date()
        data_inicial = data_final - timedelta(days=30)
        tendencias_diarias = db.query(
            func.date(Consumo.data).label("dia"),
            func.sum(Consumo.quantidade).label("total")
        ).filter(
            Consumo.usuario_id == usuario_id,
            Consumo.data >= data_inicial,
            Consumo.data <= data_final
        ).group_by(func.date(Consumo.data)).order_by(func.date(Consumo.data)).all()

        tendencias = [{"date": str(row.dia), "value": float(row.total or 0)} for row in tendencias_diarias]

        return {
            "consumo_recente": [ConsumoResponse.model_validate(c) for c in consumo_recente],
            "metas_atuais": [MetaResponse.model_validate(m) for m in metas_atuais],
            "consumo_por_tipo": {stat.tipo.value: float(stat.total) for stat in stats},
            "tendencias": tendencias,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
 
@router.get("/{usuario_id}/mensal")
async def get_mensal_resumo(usuario_id: str, year: int = 2004, month: int = 1):
    db = SessionLocal()
    try:
        # Resumo mensal de consumo
        resumo_mensal = db.query(
            Consumo.tipo,
            func.sum(Consumo.quantidade).label("total"),
            func.count(Consumo.id).label("contagem")
        ).filter(
            Consumo.usuario_id == usuario_id,
            extract('year', Consumo.data) == year,
            extract('month', Consumo.data) == month
        ).group_by(Consumo.tipo).all()

        #Metas para o mês
        metas_mes = db.query(Meta).filter(
            Meta.usuario_id == usuario_id,
            extract('year', Meta.data_inicio) <= year,
            extract('month', Meta.data_inicio) <= month,
            extract('year', Meta.data_fim) >= year,
            extract('month', Meta.data_fim) >= month
        ).all()
        

        return {
            "usuario_id": usuario_id,
            "periodo": f"{year}-{month:02d}",
            "consumo_resumo": [
                {
                    "tipo": stat.tipo.value,
                    "total": float(stat.total),
                    "contagem": stat.contagem
                } for stat in resumo_mensal
            ],
            "metas_atuais": [MetaResponse.model_validate(m) for m in metas_mes]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/{usuario_id}/tendencias")
async def get_consumo_tendencias(usuario_id: str, dias: int = 30):
    db = SessionLocal()
    try:
        data_final = datetime.now().date()
        data_inicial = data_final - timedelta(days=dias)

        # Tendências diárias de consumo
        tendencias_diarias = db.query(
            Consumo.data,
            Consumo.tipo,
            func.sum(Consumo.quantidade).label("total")
        ).filter(
            Consumo.usuario_id == usuario_id,
            Consumo.data >= data_inicial,
            Consumo.data <= data_final
        ).group_by(Consumo.data, Consumo.tipo)\
         .order_by(Consumo.data).all()
        
        #Organizar dados por data
        tendencias_por_data = {}
        for tendencia in tendencias_diarias:
            data_str = tendencia.data.isoformat()
            if data_str not in tendencias_por_data:
                tendencias_por_data[data_str] = {}
            tendencias_por_data[data_str][tendencia.tipo.value] = float(tendencia.total)

        return {
            "usuario_id": usuario_id,
            "periodo_dias": dias,
            "data_inicial": data_inicial.isoformat(),
            "data_final": data_final.isoformat(),
            "tendencias": tendencias_por_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()