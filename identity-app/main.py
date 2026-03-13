"""
Punto de entrada de la aplicación
"""
from app import create_app
from app.config.settings import settings
from app.config.logging import get_logger

logger = get_logger(__name__)

app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"🚀 Iniciando {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"📍 Servidor en http://{settings.HOST}:{settings.PORT}")
    logger.info(f"📚 Documentación en http://{settings.HOST}:{settings.PORT}/docs")
    
    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        log_level="info"
    )
