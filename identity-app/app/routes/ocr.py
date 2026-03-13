"""
Rutas del sistema de OCR
"""
from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import Optional

from app.models.schemas import OCRCedulaResponse, OCRPlacaResponse
from app.services.ocr_service import OCRService
from app.config.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/ocr", tags=["OCR"])
ocr_service = OCRService()


@router.post("/cedula", response_model=OCRCedulaResponse)
async def process_cedula(file: UploadFile = File(...)):
    """
    Procesa imagen de cédula de identidad
    
    - Extrae datos automáticamente
    - Soporta JPG, PNG
    - Retorna: nombre, número, fecha nacimiento, nacionalidad, sexo
    """
    validate_file(file)
    
    try:
        contents = await file.read()
        result = ocr_service.process_cedula(contents)
        
        logger.info(f"Cédula procesada: {result.get('numero_cedula', 'N/A')}")
        
        return OCRCedulaResponse(**result)
        
    except Exception as e:
        logger.error(f"Error procesando cédula: {str(e)}")
        return OCRCedulaResponse(
            success=False,
            error=f"Error procesando imagen: {str(e)}"
        )


@router.post("/placa", response_model=OCRPlacaResponse)
async def process_placa(file: UploadFile = File(...)):
    """
    Procesa imagen de placa vehicular
    
    - Extrae número de placa
    - Soporta JPG, PNG
    - Retorna: número de placa, texto completo encontrado
    """
    validate_file(file)
    
    try:
        contents = await file.read()
        result = ocr_service.process_placa(contents)
        
        logger.info(f"Placa procesada: {result.get('placa', 'N/A')}")
        
        return OCRPlacaResponse(**result)
        
    except Exception as e:
        logger.error(f"Error procesando placa: {str(e)}")
        return OCRPlacaResponse(
            success=False,
            error=f"Error procesando imagen: {str(e)}"
        )


def validate_file(file: UploadFile) -> None:
    """
    Valida que el archivo sea una imagen soportada
    
    Args:
        file: Archivo a validar
        
    Raises:
        HTTPException: Si el archivo no es válido
    """
    allowed_types = ["image/jpeg", "image/png", "image/jpg"]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no soportado. Soporta: JPG, PNG"
        )
