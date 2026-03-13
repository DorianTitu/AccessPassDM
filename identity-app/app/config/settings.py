"""
Configuración global de la aplicación
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuración de la aplicación con variables de entorno"""
    
    # API
    APP_NAME: str = "Identity OCR API"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 3210
    
    # OCR
    OCR_LANGUAGES: list = ["es", "en"]
    OCR_GPU: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


