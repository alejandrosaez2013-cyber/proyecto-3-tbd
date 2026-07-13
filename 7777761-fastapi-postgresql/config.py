#En este archivo solo modifique el tiempo de vida del token para que no me moleste cada minuto

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "tu-secret-key-muy-secreta-cambiala-en-prod"
    ALGORTHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTOS: int = 100
    
    class Config:
        env_file  = ".env"
        
settings = Settings()