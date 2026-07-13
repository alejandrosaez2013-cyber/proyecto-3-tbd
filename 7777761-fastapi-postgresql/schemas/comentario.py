from typing import Optional
from datetime import datetime

from pydantic import BaseModel, ConfigDict
from schemas.utils import CajaBase, UsuarioBase


class ComentarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    publico: bool
    contenido: str
    fecha: datetime
    caja_id: int
    caja: CajaBase
    usuario_id: int
    usuario: UsuarioBase
    
class ComentarioCreate(BaseModel):
    publico: bool
    contenido: str
    fecha: datetime
    caja_id: int
    usuario_id: int

class ComentarioUpdate(BaseModel):
    publico: Optional[bool] = None
    contenido: Optional[str] = None