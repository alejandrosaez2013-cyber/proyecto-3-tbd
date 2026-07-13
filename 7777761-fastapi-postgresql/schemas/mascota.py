from typing import Optional
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from schemas.utils import UsuarioBase, ArchivoBase
from schemas.pagina import PaginaRead


class MascotaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    edad: int
    colores: list[str] = None
    imagen: str
    altura: float
    peso: float
    especie: str
    raza: str
    comida_fovorita: str
    tipo_comida: str
    patrones_de_piel: list[str] = None
    datos_extra: list[str] = None
    nacimiento: Optional[datetime] = None
    publico: bool
    dueno_id: int
    dueno: UsuarioBase
    paginas: list[PaginaRead] = None
    archivos: list[ArchivoBase] = None
    
class MascotaCreate(BaseModel):
    nombre: str
    edad: Optional[int] = None
    colores: list[str] = None
    imagen: str
    altura: Optional[float] = None
    peso: Optional[float] = None
    especie: Optional[str] = None
    raza: Optional[str] = None
    comida_fovorita: Optional[str] = None
    tipo_comida: Optional[str] = None
    patrones_de_piel: list[str] = None
    datos_extra: list[str] = None
    nacimiento: Optional[datetime] = None
    publico: bool
    dueno_id: int

class MascotaUpdate(BaseModel):
    nombre: Optional[str] = None
    edad: Optional[int] = None
    colores: list[str] = None
    imagen: Optional[str] =None
    altura: Optional[float] = None
    peso: Optional[float] = None
    especie: Optional[str] = None
    raza: Optional[str] = None
    comida_fovorita: Optional[str] = None
    tipo_comida: Optional[str] = None
    patrones_de_piel: list[str] = None
    datos_extra: list[str] = None
    nacimiento: Optional[datetime] = None
    publico: Optional[bool] = None