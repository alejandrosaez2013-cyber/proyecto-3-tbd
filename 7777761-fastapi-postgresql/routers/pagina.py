from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
import models

from database import get_db
from schemas.pagina import PaginaCreate, PaginaRead, PaginaUpdate
from models import Usuario
from routers.usuario import obtener_usuario_actual

router = APIRouter(prefix="/paginas", tags=["Paginas"])

#Esta funcion obtiene la lista de paginas menos lo que no son publicos y luego agrega los del usuario solicitante que son privados, y no estaban en la lista
@router.get("/", response_model=list[PaginaRead])
async def listar_paginas(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar paginas")

    paginas = db.execute(select(models.Pagina).where(models.Pagina.publico == True)).scalars().all()
    m=0
    for usuario_mascota in usuario_actual.mascotas:
        for usuario_pagina in usuario_mascota.paginas:
            for pagina1 in paginas:
                if usuario_pagina.id == pagina1.id:
                    m = 1
            if m != 1:
                paginas.append(usuario_pagina)
            m = 0
    
    return paginas

#Esta funcion crea una pagina, utiliza el metodo utilizado en crear archivo para no dar error, debido a un problema similar con caja
@router.post("/", status_code=201)
async def crear_pagina(pagina: PaginaCreate ,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden anadir paginas")

    data = pagina.model_dump()

    cajas = data.pop("cajas", [])

    nuevo_pagina = models.Pagina(**data)

    for caja in cajas:
        caja_db = db.get(models.ConfiguracionCajaComentario, caja["id"])

        if caja_db is None:
            raise HTTPException(
                status_code=404,
                detail=f"Mascota con id {caja["id"]} no existe"
            )

        nuevo_pagina.cajas.append(caja_db)


    db.add(nuevo_pagina)
    db.commit()
    db.refresh(nuevo_pagina)
    return nuevo_pagina

#Esta funcion borra un archivo, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno del archivo
@router.delete("/{id}", status_code=204)
async def eliminar_pagina(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    pagina = db.get(models.Pagina,id )

    if not pagina:
        raise HTTPException(status_code=404, detail="Pagina no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar paginas")

    m=0
    for usuario_mascota in usuario_actual.mascotas:
        for usuario_pagina in usuario_mascota.paginas:
            if usuario_pagina.id == pagina.id:
                db.delete(pagina)
                db.commit()
                m=1
    
    if m !=1:
        raise HTTPException(status_code=401, detail="Solo el dueno puede eliminar la paginas")

#Esta funcion recupera una pagina
@router.get("/{id}", response_model=PaginaRead)
async def obtener_pagina(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    pagina = db.get(models.Pagina,id )

    if not pagina:
        raise HTTPException(status_code=404, detail="Pagina no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener paginas")

    if pagina.publico == False:
        raise HTTPException(status_code=401, detail="Privado")    

    print(pagina)
    
    return(pagina)

#Esta funcion actualiza un archivo, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno del archivo
@router.patch("/{id}")
async def actualizar_pagina(id: int, data: PaginaUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    pagina = db.get(models.Pagina, id)

    if not pagina:
        raise HTTPException(status_code=404, detail="Pagina no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar paginas")

    data_update = data.model_dump(exclude_unset=True)
    for usuario_mascota in usuario_actual.mascotas:
        for usuario_pagina in usuario_mascota.paginas:
            if usuario_pagina.id == pagina.id:
                for key, value in data_update.items():
                    setattr(pagina, key, value)
                    
                db.commit()
                db.refresh(pagina)
                return pagina
    
    raise HTTPException(status_code=401, detail="Solo el dueno puede actualizar la paginas")
