from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
import models

from database import get_db
from schemas.archivo import ArchivoCreate, ArchivoRead, ArchivoUpdate
from models import Usuario
from routers.usuario import obtener_usuario_actual

router = APIRouter(prefix="/archivos", tags=["Archivos"])

#Esta funcion obtiene la lista de archivos menos lo que no son publicos y luego agrega los del usuario solicitante que son privados, y no estaban en la lista
@router.get("/", response_model=list[ArchivoRead])
async def listar_archivos(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden listar archivos")

    archivos = db.execute(select(models.Archivo).where(models.Archivo.publico == True)).scalars().all()

    m=0
    for usuario_mascota in usuario_actual.mascotas:     #basicamente accede a sus archivos y va comaparan con la lista obtenida si esta m = 1, si no m=0 y lo agrega
        for usuario_archivos in usuario_mascota.archivos:
            for archivo1 in archivos:
                if usuario_archivos.id == archivo1.id:
                    m = 1
            if m != 1:
                archivos.append(usuario_archivos)
            m = 0

    return archivos

#Esta funcion crea un archivo 
@router.post("/", status_code=201)
async def crear_archivo(archivo: ArchivoCreate ,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden subir archivos")

    data = archivo.model_dump()     #Este codigo desde esta linea la 41 a la linea 56 igualmente se le pedi a chatgpt, el problema era que no como devolver solo
                                    #el id de la mascota debido a que est en una relacion muchos a muchos, hasta donde entiendo lo que hace este codigo
    mascotas = data.pop("mascotas", []) #Rescatar el id de las mascotas ingresadas por el usuario, busca las mascotas, e ingresa el/los objetos mascota a la lista

    nuevo_archivo = models.Archivo(**data)

    for mascota in mascotas:
        mascota_db = db.get(models.Mascota, mascota["id"])

        if mascota_db is None:
            raise HTTPException(
                status_code=404,
                detail=f"Mascota con id {mascota["id"]} no existe"
            )

        nuevo_archivo.mascotas.append(mascota_db)

    db.add(nuevo_archivo)
    db.commit()
    db.refresh(nuevo_archivo)
    return nuevo_archivo

#Esta funcion recupera un archivo
@router.get("/{id}", response_model=ArchivoRead)
async def obtener_archivo(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    archivo = db.get(models.Archivo,id)

    if not archivo:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener archivos")

    if archivo.publico == False:
        raise HTTPException(status_code=401, detail="Privado")    

    print(archivo)
    
    return(archivo)

#Esta funcion borra un archivo, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno del archivo
@router.delete("/{id}", status_code=204)
async def eliminar_archivo(id: int,db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    archivo = db.get(models.Archivo,id)

    if not archivo:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar archivos")

    m=0
    for usuario_mascota in usuario_actual.mascotas:
        for usuario_archivos in usuario_mascota.archivos:
            if usuario_archivos.id == archivo.id:
                print(archivo)
    
                db.delete(archivo)
                db.commit()
                m = 1
    
    if m != 1:
        raise HTTPException(status_code=401, detail="Solo el dueno puede eliminar archivos")

#Esta funcion actualiza un archivo, e utiliza un proceso inspirado en el de la funcion de mostrar lista para detectar si el usuario es dueno del archivo
@router.patch("/{id}")
async def actualizar_archivo(id: int,data: ArchivoUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    archivo = db.get(models.Archivo, id)

    if not archivo:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar archivos")

    for usuario_mascota in usuario_actual.mascotas:
        for usuario_archivos in usuario_mascota.archivos:
            if usuario_archivos.id == archivo.id:
                data_update = data.model_dump(exclude_unset=True)
                
                for key, value in data_update.items():
                    setattr(archivo, key, value)
                    
                db.commit()
                db.refresh(archivo)
                
                return archivo
    
    raise HTTPException(status_code=401, detail="Solo el dueno puede actualizar archivo")
