from typing import Optional

from pydantic import BaseModel, ConfigDict
from schemas.utils import PaginaBase, ComentarioBase


class CajaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tipografia: str
    color_fondo: str
    color_vorde: str
    comentarios: list[ComentarioBase] = None
    pagina_id: int
    pagina: PaginaBase
    
class CajaCreate(BaseModel):
    tipografia: Optional[str] = None
    color_fondo: Optional[str] = None
    color_vorde: Optional[str] = None
    pagina_id: int

class CajaUpdate(BaseModel):
    tipografia: Optional[str] = None
    color_fondo: Optional[str] = None
    color_vorde: Optional[str] = None
