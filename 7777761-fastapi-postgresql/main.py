#En esta parte quite los antiguos router y agrege los que estoy utilizando

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from routers import usuario, archivo, mascota, pagina, comentario, caja

app = FastAPI()
app.add_middleware( CORSMiddleware,
                   allow_origins=["http://localhost:5173"],
                   allow_methods=["*"],
                   allow_headers=["*"]
)
Base.metadata.create_all(engine)

app.include_router(usuario.router)
app.include_router(archivo.router)
app.include_router(mascota.router)
app.include_router(pagina.router)
app.include_router(comentario.router)
app.include_router(caja.router)