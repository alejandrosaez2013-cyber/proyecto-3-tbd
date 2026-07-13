from typing import Optional
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from schemas.utils import MascotaBase


class ArchivoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ubicacion: str
    involucrados: list[str] = None
    creado_en: Optional[datetime] = None
    url: str
    publico: bool
    mascotas: list[MascotaBase] = None
    
class ArchivoCreate(BaseModel):
    ubicacion: str
    involucrados: list[str] = None
    creado_en: datetime
    url: str
    publico: bool
    mascotas: list[MascotaBase] = None

class ArchivoUpdate(BaseModel):
    ubicacion: Optional[str] = None
    involucrados: list[str] = None
    url: Optional[str] = None
    publico: Optional[bool] = None