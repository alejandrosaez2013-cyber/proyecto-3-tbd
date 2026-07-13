from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
import models

from database import get_db
from schemas.mascota import MascotaCreate, MascotaRead, MascotaUpdate
from models import Usuario
from routers.usuario import obtener_usuario_actual

router = APIRouter(prefix="/mascotas", tags=["Mascotas"])

#Esta funcion obtiene la lista de mascotas menos lo que no son publicos y luego agrega los del usuario solicitante que son privados, y no estaban en la lista
@router.get("/", response_model=list[MascotaRead])
async def listar_mascotas(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar mascotas")

    mascotas = db.execute(select(models.Mascota).where(models.Mascota.publico == True)).scalars().all()

    m=0
    for usuario_mascota in usuario_actual.mascotas:
        for mascota1 in mascotas:
            if usuario_mascota.id == mascota1.id:
                m = 1
        if m != 1:
            mascotas.append(usuario_mascota)
        m=0

    return mascotas

#Esta funcion crea una mascota
@router.post("/", status_code=201)
async def crear_mascota(mascota: MascotaCreate ,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden crear mascotas")

    nuevo_mascota = models.Mascota(**mascota.model_dump())
    db.add(nuevo_mascota)
    db.commit()
    db.refresh(nuevo_mascota)
    return nuevo_mascota

#Esta funcion recupera una mascota
@router.get("/{id}", response_model=MascotaRead)
async def obtener_mascota(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    mascota = db.get(models.Mascota,id)

    if not mascota:
        raise HTTPException(status_code=404, detail="Mascota no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener mascotas")

    if mascota.publico == False:
        raise HTTPException(status_code=401, detail="Privado")    

    print(mascota)
    
    return(mascota)

#Esta funcion borra una mascota, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno de la mascota
@router.delete("/{id}", status_code=204)
async def eliminar_mascota(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    mascota = db.get(models.Mascota,id)

    if not mascota:
        raise HTTPException(status_code=404, detail="Mascota no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar mascotas")

    m=0
    for usuario_mascota in usuario_actual.mascotas:
            if usuario_mascota.id == mascota.id:
                print(mascota)
    
                db.delete(mascota)
                db.commit()
                m = 1
    
    if m != 1:
        raise HTTPException(status_code=401, detail="Solo el dueno puede eliminar la mascota")

#Esta funcion actualiza una mascota, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno de la mascota
@router.patch("/{id}")
async def actualizar_mascota(id: int,data: MascotaUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    mascota = db.get(models.Mascota, id)

    if not mascota:
        raise HTTPException(status_code=404, detail="Mascota no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar mascotas")


    for usuario_mascota in usuario_actual.mascotas:
            if usuario_mascota.id == mascota.id:
                data_update = data.model_dump(exclude_unset=True)

                for key, value in data_update.items():
                    setattr(mascota, key, value)
                    
                db.commit()
                db.refresh(mascota)
                
                return mascota
    
    raise HTTPException(status_code=401, detail="Solo el dueno puede actualizar la mascota")
