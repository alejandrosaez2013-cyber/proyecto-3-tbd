from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
import models

from database import get_db
from schemas.comentario import ComentarioCreate, ComentarioRead, ComentarioUpdate
from models import Usuario
from routers.usuario import obtener_usuario_actual

router = APIRouter(prefix="/comentarios", tags=["Comentarios"])

#Esta funcion obtiene la lista de comentarios menos lo que no son publicos y luego agrega los del usuario solicitante que son privados, y no estaban en la lista
@router.get("/", response_model=list[ComentarioRead])
async def listar_comentarios(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar comentarios")

    comentarios = db.execute(select(models.Comentario).where(models.Comentario.publico == True)).scalars().all()

    m=0
    for usuario_comentarios in usuario_actual.comentarios:
        for comentario1 in comentarios:
            if usuario_comentarios.id == comentario1.id:
                m = 1
        if m != 1:
            comentarios.append(usuario_comentarios)
        m=0

    return comentarios

#Esta funcion lista los comentarios del usuario
@router.get("/me", response_model=list[ComentarioRead])
async def listar_mis_comentarios(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar comentarios")

    return usuario_actual.comentarios

#Esta funcion crea un comentario
@router.post("/", status_code=201)
async def crear_comentario(comentario: ComentarioCreate ,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden hacer comentarios")

    nuevo_comentario = models.Comentario(**comentario.model_dump())
    db.add(nuevo_comentario)
    db.commit()
    db.refresh(nuevo_comentario)
    return nuevo_comentario

#Esta funcion recupera un comentario
@router.get("/{id}", response_model=ComentarioRead)
async def obtener_comentario(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    comentario = db.get(models.Comentario,id)

    if not comentario:
        raise HTTPException(status_code=404, detail="Comentario no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener comentarios")

    if comentario.publico == False:
        raise HTTPException(status_code=401, detail="Privado")    

    print(comentario)
    
    return(comentario)

#Esta funcion borra un comentario, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el comentario es dueno del comenatario
@router.delete("/{id}", status_code=204)
async def eliminar_comentario(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    comentario = db.get(models.Comentario,id )

    if not comentario:
        raise HTTPException(status_code=404, detail="Comentario no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar comentarios")

    m=0
    for usuario_comentarios in usuario_actual.comentarios:
        if usuario_comentarios.id == comentario.id:
            print(comentario)
    
            db.delete(comentario)
            db.commit()
            m=1

    if m != 1:
        raise HTTPException(status_code=401, detail="Solo el dueno puede eliminar el comentario")

#Esta funcion actualiza un comentario, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el comentario es dueno del comenatario
@router.patch("/{id}")
async def actualizar_comentario(id: int,data: ComentarioUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    comentario = db.get(models.Comentario, id)

    if not comentario:
        raise HTTPException(status_code=404, detail="Comentario no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar comentarios")

    for usuario_comentarios in usuario_actual.comentarios:
        if usuario_comentarios.id == comentario.id:
            print(comentario)
            data_update = data.model_dump(exclude_unset=True)
            
            for key, value in data_update.items():
                setattr(comentario, key, value)
                
            db.commit()
            db.refresh(comentario)
            
            return comentario

    raise HTTPException(status_code=401, detail="Solo el dueno puede actualizar el comentario")
