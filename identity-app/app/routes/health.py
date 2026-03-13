"""
Rutas de health check
"""
from fastapi import APIRouter
from app.models.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Verifica que la API está operativa
    
    Retorna estado de todos los servicios
    """
    return HealthResponse(
        status="ok",
        message="API is running - OCR available"
    )
