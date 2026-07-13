from datetime import datetime
from typing import Optional
import uuid

from pydantic import BaseModel

#Todos estos esquemas los utilizo al final en las funciones de create para conectar las tablas sin tener mayores problemas
class UsuarioBase(BaseModel):
    id: int

class ArchivoBase(BaseModel):
    id: int

class MascotaBase(BaseModel):
    id: int

class PaginaBase(BaseModel):
    id: int

class CajaBase(BaseModel):
    id: int

class ComentarioBase(BaseModel):
    id: int


    