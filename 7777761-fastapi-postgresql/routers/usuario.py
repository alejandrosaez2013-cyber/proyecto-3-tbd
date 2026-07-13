from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from schemas.usuario import Token, TokenData, UsuarioCreate, UsuarioRead, UsuarioUpdate
import models
from security import crear_access_token, crear_hash_password, verificar_password, verificar_token
from config import settings
from models import Usuario

router = APIRouter(prefix="/usuarios", tags=["Usarios"])
oauth2_schema = OAuth2PasswordBearer(tokenUrl="usuarios/login")

#Esta funcion la recupero de los archivos entregados en clase, asta donde entiendo se encarga de verificar de que el token sea valido y no este expirado
def obtener_usuario_actual(token:str | None = Depends(oauth2_schema), db: Session = Depends(get_db)): 
    payload = verificar_token(token)
    
    if payload is None:raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "Token invalido o expirado",headers = {"WWW-Authenticate": "Bearer"})
    token_data = TokenData(id = payload.get("id"), username = payload.get("sub"))
    
    usuario = db.get(models.Usuario, token_data.id)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario

#Esta funcion obtiene la lista de usuario menos lo que no son publicos y luego verifica si el usuario solicitante esta en la lista, si no esta lo agrega, de esta
# funcion desarrolle las demas similares
@router.get("/", response_model=list[UsuarioRead])
async def listar_usuarios(db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden ver perfiles")

    usuarios = db.execute(select(models.Usuario).where(models.Usuario.publico == True)).scalars().all()
    m=0
    for usuario1 in usuarios:
        if usuario1.id == usuario_actual.id:
            m = 1
    if m != 1:
        usuarios.append(usuario_actual)

    return usuarios

#Esta funcion crea un archivo, ademas verifica que otro usuario no este registrado con el nombre, apellido, o correo
@router.post("/registro", response_model=UsuarioRead)
async def crear_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    print(usuario)
    existe_usuairo = (db.execute(
                select(models.Usuario)
                .where(models.Usuario.nombre == usuario.nombre, models.Usuario.apellido == usuario.apellido)
    )).scalar_one_or_none()
    
    existe_email = (db.execute(
                select(models.Usuario)
                .where(models.Usuario.email == usuario.email)
    )).scalar_one_or_none()

    if existe_usuairo or existe_email:
        raise HTTPException(status_code=409, detail="Información ya registrado")
    
    db_usuario = models.Usuario(
        nombre = usuario.nombre,
        apellido = usuario.apellido,
        email = usuario.email,
        imagen = usuario.imagen,
        publico = usuario.publico,
        hashed_password = crear_hash_password(usuario.password)      
    )
    
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario

#Esta es la funcion de login entregada en clase, hasta donde entiendo, verifica el usuario en la vase de datos y le da un token temporal
@router.post("/login")
async def login(credenciales_usuario: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = (db.execute(
                select(models.Usuario)
                .where(models.Usuario.nombre == credenciales_usuario.username)
    )).scalar_one_or_none()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Credenciales no validas")
    
    if not verificar_password(credenciales_usuario.password, usuario.hashed_password ):
        raise HTTPException(status_code=401, detail="Credenciales no validas")

    access_token = crear_access_token(data = {"sub": usuario.nombre, "id": usuario.id}, 
                                      expires_delta=timedelta(minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTOS))
    
    return Token(access_token=access_token, token_type="bearer") #{"mensaje":"Login exitoso"}

#Esta funcion devuelve los datos del usuario solicitante
@router.get("/me", response_model=UsuarioRead)
def obtener_usuario(usuario_actual: models.Usuario = Depends(obtener_usuario_actual)):
    return usuario_actual

#Esta funcion recupero un usuario que el usuario solicitante, solicite
@router.get("/{id}", response_model=UsuarioRead)
async def obtener_usuario(id: int, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    usuario = db.get(models.Usuario, id)
    print(usuario)

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden obtener perfiles")

    if usuario.publico == False:
        raise HTTPException(status_code=401, detail="Privado")    
    
    return(usuario)

#Esta funcion elimina un usuario
@router.delete("/{id}", status_code=204)
async def eliminar_usuario(id: int, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    usuario = db.get(models.Usuario,id )
    print(usuario)

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden eliminar perfiles")
    
    if usuario_actual.id != usuario.id:
        raise HTTPException(status_code=401, detail="Solo el dueno de la cuenta uede eliminar el perfil")
    
    db.delete(usuario)
    db.commit()

#Esta funcion actualiza un usuario
@router.patch("/{id}")
async def actualizar_usuario(id: int, data: UsuarioUpdate, db: Session = Depends(get_db), usuario_actual: Usuario = Depends(obtener_usuario_actual)):
    usuario = db.get(models.Usuario, id)

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    data_update = data.model_dump(exclude_unset=True)

    if not usuario_actual:
        raise HTTPException(status_code=401, detail="Solo registrados pueden actualizar perfiles")
    
    if usuario_actual.id != usuario.id:
        raise HTTPException(status_code=401, detail="Solo el dueno de la cuenta uede actualizar el perfil")
    
    for campo, valor in data_update.items():
        if campo == "hashed_password":
            valor = crear_hash_password(valor)
        setattr(usuario, campo, valor)
        
    db.commit()
    db.refresh(usuario)
    
    return usuario