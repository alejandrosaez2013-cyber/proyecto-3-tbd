from typing import Optional

from pydantic import BaseModel, ConfigDict
from schemas.utils import MascotaBase, CajaBase


class PaginaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    publico: bool
    mascota_id: int
    mascota: MascotaBase
    cajacomentarios: CajaBase
    
class PaginaCreate(BaseModel):
    url: str
    publico: bool
    mascota_id: int

class PaginaUpdate(BaseModel):
    url: Optional[str] = None
    publico: Optional[bool] = None