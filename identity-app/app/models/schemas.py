"""
Modelos (Schemas) Pydantic para validación de datos
"""
from pydantic import BaseModel
from typing import Optional


class OCRCedulaResponse(BaseModel):
    """Respuesta del OCR de cédula con scores de confianza"""
    success: bool
    nombres: Optional[str] = None
    nombres_confidence: Optional[float] = None
    apellidos: Optional[str] = None
    apellidos_confidence: Optional[float] = None
    numero_cedula: Optional[str] = None
    numero_cedula_confidence: Optional[float] = None
class OCRPlacaResponse(BaseModel):
    """Respuesta del OCR de placa vehicular"""
    success: bool
    placa: Optional[str] = None
    raw_text: Optional[str] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Respuesta del health check"""
    status: str
    message: str

