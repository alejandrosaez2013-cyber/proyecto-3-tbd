from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr
from schemas.utils import MascotaBase
from schemas.comentario import ComentarioRead


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    apellido: str
    email: str #EmailStr
    imagen: str
    publico: bool
    mascotas: list[MascotaBase] = None
    comentarios: list[ComentarioRead] = None
    
class UsuarioCreate(BaseModel):
    nombre: str
    apellido: str
    email: EmailStr
    imagen: Optional[str] = None
    publico: Optional[bool] = None
    password: str

class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[EmailStr] = None
    imagen: Optional[str] = None
    publico: Optional[bool] = None
    hashed_password: Optional[str] = None
    
class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    nombre: Optional[str] = None
    id: Optional[int] = None