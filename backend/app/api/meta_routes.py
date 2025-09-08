from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas.meta import MetaCreate, MetaResponse
from app.database.database import SessionLocal
from app.models.meta import Meta

router = APIRouter(prefix="/api/v1/meta", tags=["meta"])

@router.post("/", response_model=MetaResponse)
async def criar_meta(meta: MetaCreate):
    db = SessionLocal()
    try:
        db_meta = Meta(**meta.model_dump())
        db.add(db_meta)
        db.commit()
        db.refresh(db_meta)
        return db_meta
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/{usuario_id}", response_model=List[MetaResponse])
async def get_usuario_metas(usuario_id: str):
    db = SessionLocal()
    try:
        metas = db.query(Meta).filter(Meta.usuario_id == usuario_id).all()
        return metas
    finally:
        db.close()

@router.put("/{meta_id}", response_model=MetaResponse)
async def update_meta(meta_id: int, meta: MetaCreate):
    db = SessionLocal()
    try:
        db_meta = db.query(Meta).filter(Meta.id == meta_id).first()
        if not db_meta:
            raise HTTPException(status_code=404, detail="Meta not found")
        
        for key, value in meta.model_dump().items():
            setattr(db_meta, key, value)

        db.commit()
        db.refresh(db_meta)
        return db_meta
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.delete("/{meta_id}")
async def delete_meta(meta_id: int):
    db = SessionLocal()
    try:
        db_meta = db.query(Meta).filter(Meta.id == meta_id).first()
        if not db_meta:
            raise HTTPException(status_code=404, detail="Meta not found")
        
        db.delete(db_meta)
        db.commit()
        return {"detail": "Meta deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()