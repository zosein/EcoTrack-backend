from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime, date
from app.schemas.consumo import ConsumoCreate, ConsumoResponse
from app.database.database import SessionLocal
from app.models.consumo import Consumo

router = APIRouter(prefix="/api/v1/consumo", tags=["consumo"])

@router.post("/", response_model=ConsumoResponse)
async def criar_consumo(consumo: ConsumoCreate):
    db = SessionLocal()
    try:
        db_consumo = Consumo(**consumo.model_dump())
        db.add(db_consumo)
        db.commit()
        db.refresh(db_consumo)
        return db_consumo
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/{usuario_id}", response_model=List[ConsumoResponse])
async def get_usuario_consumos(
    usuario_id: str,
    tipo: Optional[str] = None,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    skip: int = 0,
    limite: int = 100
):
    db = SessionLocal()
    try:
        query = db.query(Consumo).filter(Consumo.usuario_id == usuario_id)
        if tipo:
            query = query.filter(Consumo.tipo == tipo)
        if data_inicio:
            query = query.filter(Consumo.data >= datetime.combine(data_inicio, datetime.min.time()))
        if data_fim:
            query = query.filter(Consumo.data <= datetime.combine(data_fim, datetime.max.time()))
        consumos = query.offset(skip).limit(limite).all()
        return consumos
    finally:
        db.close()

@router.put("/{consumo_id}", response_model=ConsumoResponse)
async def update_consumo(consumo_id: int, consumo: ConsumoCreate):
    db = SessionLocal()
    try:
        db_consumo = db.query(Consumo).filter(Consumo.id == consumo_id).first()
        if not db_consumo:
            raise HTTPException(status_code=404, detail="Consumo not found")
        
        for key, value in consumo.model_dump().items():
            setattr(db_consumo, key, value)

        db.commit()
        db.refresh(db_consumo)
        return db_consumo
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.delete("/{consumo_id}")
async def delete_consumo(consumo_id: int):
    db = SessionLocal()
    try:
        db_consumo = db.query(Consumo).filter(Consumo.id == consumo_id).first()
        if not db_consumo:
            raise HTTPException(status_code=404, detail="Consumo not found")
        
        db.delete(db_consumo)
        db.commit()
        return {"detail": "Consumo deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
