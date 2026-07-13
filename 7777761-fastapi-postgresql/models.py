#Para este archivo modifique el material entregado en clase para que se acomodara a lo que necesitava

from datetime import datetime
from typing import Optional
import uuid

from sqlalchemy import UUID, Boolean, DateTime, ForeignKey, Integer, String, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ARRAY    #Este nuevo impot es para poder tener listas de arreglos

from database import Base

#Este es la clase inicial la del usuario, alamacena sus datos, tiene una relacion uno es muchos con mascota, y comentario
class Usuario(Base):
    __tablename__ = "usuarios"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    apellido: Mapped[str] = mapped_column(String(50))    
    email: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    imagen: Mapped[str] = mapped_column(String(255), nullable=True)
    publico: Mapped[bool] = mapped_column(Boolean, default=False)   
    mascotas: Mapped[list["Mascota"]] = relationship(back_populates="dueno", cascade="all")
    comentarios: Mapped[list["Comentario"]] = relationship(back_populates="usuario", cascade="all")

#Este es la clase que almacena los datos de gestion de un archivo que puede ser, un video, o una imagen, tiene una relacion muchos a muchos con mascota
class Archivo(Base):
    __tablename__ = "archivos"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    ubicacion: Mapped[str] = mapped_column(String(100),nullable=True)
    involucrados: Mapped[list[str]] = mapped_column(ARRAY(String(40)),default=list) #Esto es una lista de arreglos, para almacenar nombres
    creado_en: Mapped[datetime] = mapped_column(DateTime, default = datetime.now)
    url: Mapped[str] = mapped_column(String(255), unique=True)
    publico: Mapped[bool] = mapped_column(Boolean, default=False)
    mascotas: Mapped[list["Mascota"]] = relationship(back_populates="archivos", secondary="mascota_archivos")

#Este es la clase debe almacenar los datos de las mascotas, tiene muchos atributos debido al enfoque del poroyecto, tiene una relacion muchos a muchos con archivo
#muchos a uno con usuario, uno a muchos con pagina
class Mascota(Base):
    __tablename__ = "mascotas"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    edad: Mapped[int] = mapped_column(Integer)
    imagen: Mapped[str] = mapped_column(String(255), nullable=True)
    colores: Mapped[list[str]] = mapped_column(ARRAY(String(40)),default=list) #Esto de la lista de arreglos se lo pregunte a chat gpt, y me respondio un ejemplo similar a este
    altura: Mapped[float] = mapped_column(Float)
    peso: Mapped[float] = mapped_column(Float)
    especie: Mapped[str] = mapped_column(String(50))
    raza: Mapped[str] = mapped_column(String(50))
    comida_fovorita: Mapped[str] = mapped_column(String(50))
    tipo_comida: Mapped[str] = mapped_column(String(50))
    patrones_de_piel: Mapped[list[str]] = mapped_column(ARRAY(String(40)),default=list)
    datos_extra: Mapped[list[str]] = mapped_column(ARRAY(String(40)),default=list)
    nacimiento: Mapped[datetime] = mapped_column(DateTime)
    publico: Mapped[bool] = mapped_column(Boolean, default=False)
    dueno_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))    
    dueno: Mapped["Usuario"] = relationship(back_populates="mascotas")
    paginas: Mapped[list["Pagina"]] = relationship(back_populates="mascota")
    archivos: Mapped[list["Archivo"]] = relationship(secondary="mascota_archivos", back_populates="mascotas")

#Esta clase Almacena la direccion de la pagina, su mascota correspondiente, y la configuracion estetica de la caja de comentarios, tiene una relacion muchos a uno
# con mascota, y una uno a uno con Cajacomentarios
class Pagina(Base):
    __tablename__ = "paginas"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(255), unique=True)  #Igualmenete esto de url se lo pregunte a chat gpt pensando que me responderia con algun formato especial, en vez de eso me recomendo usar un string grande
    publico: Mapped[bool] = mapped_column(Boolean, default=False)
    mascota_id: Mapped[int] = mapped_column(ForeignKey("mascotas.id"))
    mascota: Mapped["Mascota"] = relationship(back_populates="paginas")
    cajacomentarios: Mapped["ConfiguracionCajaComentario"] = relationship(back_populates="pagina", uselist=False)

#Esta clase almacena un comentario y sus respectivos datos, tiene una relacion muchos a uno con usuario, y una relacion muchos a uno con Configuracioncajacomentarios 
class Comentario(Base):
    __tablename__ = "comentarios"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    publico: Mapped[bool] = mapped_column(Boolean, default=False)
    contenido: Mapped[str] = mapped_column(String(200))
    fecha: Mapped[datetime] = mapped_column(DateTime, default = datetime.now)
    caja_id: Mapped[int] = mapped_column(ForeignKey("cajas.id"))     
    caja: Mapped["ConfiguracionCajaComentario"] = relationship(back_populates="comentarios")
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))    
    usuario: Mapped["Usuario"] = relationship(back_populates="comentarios")

#Esta calse almacena los datos esteticos configurables de la caja de comentarios, tiene una relacion uno a uno con pagina, y una relacion uno a muchos con comentario
class ConfiguracionCajaComentario(Base):
    __tablename__ = "cajas"

    id: Mapped[int] = mapped_column(primary_key=True)
    tipografia: Mapped[str] = mapped_column(String(50))
    color_fondo: Mapped[str] = mapped_column(String(20))
    color_vorde: Mapped[str] = mapped_column(String(20))
    comentarios: Mapped[list["Comentario"]] = relationship(back_populates="caja")
    pagina_id: Mapped[int] = mapped_column(ForeignKey("paginas.id"), unique=True)    
    pagina: Mapped["Pagina"] = relationship(back_populates="cajacomentarios")

class Mascota_Archivos(Base):
    __tablename__ = "mascota_archivos"
    
    mascota_id: Mapped[int] = mapped_column(ForeignKey("mascotas.id"), primary_key=True)
    archivo_id: Mapped[int] = mapped_column(ForeignKey("archivos.id"), primary_key=True)
