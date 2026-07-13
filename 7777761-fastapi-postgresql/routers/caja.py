from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
import models

from database import get_db
from schemas.caja import CajaCreate, CajaRead, CajaUpdate
from models import Usuario
from routers.usuario import obtener_usuario_actual

router = APIRouter(prefix="/cajas", tags=["Cajas"])

#En este codigo me refiero a caja al objeto que guarda la configuracion de la caja de comentarios

#Esta funcion obtiene la lista de cajas
@router.get("/", response_model=list[CajaRead])
async def listar_cajas(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar cajas")

    cajas = db.execute(select(models.ConfiguracionCajaComentario)).scalars().all()
    return cajas

#Esta funcion crea una caja
@router.post("/", status_code=201)
async def crear_caja(caja: CajaCreate ,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden crear cajas")

    nuevo_caja = models.ConfiguracionCajaComentario(**caja.model_dump())
    db.add(nuevo_caja)
    db.commit()
    db.refresh(nuevo_caja)
    return nuevo_caja

#Esta funcion recupera una caja
@router.get("/{id}", response_model=CajaRead)
async def obtener_caja(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    caja = db.get(models.ConfiguracionCajaComentario,id)

    if not caja:
        raise HTTPException(status_code=404, detail="Caja no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener caja")

    print(caja)
    
    return(caja)

#Esta funcion borra una caja
@router.delete("/{id}", status_code=204)
async def eliminar_caja(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    caja = db.get(models.ConfiguracionCajaComentario,id)

    if not caja:
        raise HTTPException(status_code=404, detail="Caja no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar caja")
    
    if usuario_actual.id != caja.id:
        raise HTTPException(status_code=401, detail="Solo el dueno puede eliminar el caja")

    print(caja)
    
    db.delete(caja)
    db.commit()

#Esta funcion actualiza una caja
@router.patch("/{id}")
async def actualizar_caja(id: int,data: CajaUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    caja = db.get(models.ConfiguracionCajaComentario, id)

    if not caja:
        raise HTTPException(status_code=404, detail="Caja no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar caja")
    
    if usuario_actual.id != caja.id:
        raise HTTPException(status_code=401, detail="Solo el dueno puede actualizar el caja")

    data_update = data.model_dump(exclude_unset=True)
    
    for key, value in data_update.items():
        setattr(caja, key, value)
        
    db.commit()
    db.refresh(caja)
    
    return caja
