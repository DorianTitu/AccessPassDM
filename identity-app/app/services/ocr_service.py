"""
Servicio de OCR usando EasyOCR
"""
import easyocr
from typing import Optional, List, Tuple
from PIL import Image
import cv2
import numpy as np
import io

from app.config.logging import get_logger
from app.utils.extractors import extract_cedula_data, extract_placa_data

logger = get_logger(__name__)


class OCRService:
    """
    Servicio de OCR para procesamiento de imágenes
    """
    
    _instance: Optional['OCRService'] = None
    _reader: Optional[easyocr.Reader] = None
    
    def __new__(cls):
        """Patrón Singleton para evitar múltiples instancias del Reader"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Inicializa el reader de OCR"""
        try:
            logger.info("Inicializando EasyOCR Reader...")
            self._reader = easyocr.Reader(['es', 'en'], gpu=False)
            logger.info("EasyOCR Reader inicializado correctamente")
        except Exception as e:
            logger.error(f"Error inicializando OCR: {str(e)}")
            self._reader = None
    
    def is_available(self) -> bool:
        """Verifica si el servicio OCR está disponible"""
        return self._reader is not None
    
    def extract_text(self, image_bytes: bytes) -> tuple[bool, str, Optional[str]]:
        """
        Extrae texto de una imagen
        
        Args:
            image_bytes: Bytes de la imagen
            
        Returns:
            Tupla (éxito, texto_extraído, error/mensaje)
        """
        if not self.is_available():
            return False, "", "OCR no disponible"
        
        try:
            # Cargar imagen
            image = Image.open(io.BytesIO(image_bytes))
            image_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Ejecutar OCR
            results = self._reader.readtext(image_array)
            
            # Combinar texto
            extracted_text = '\n'.join([text for (_, text, _) in results])
            
            return True, extracted_text, None
            
        except Exception as e:
            error_msg = f"Error procesando imagen: {str(e)}"
            logger.error(error_msg)
            return False, "", error_msg
    
    def extract_text_with_confidence(self, image_bytes: bytes) -> tuple[bool, List[dict], Optional[str]]:
        """
        Extrae texto de una imagen con bounding boxes y confianza
        
        Args:
            image_bytes: Bytes de la imagen
            
        Returns:
            Tupla (éxito, lista_de_resultados, error/mensaje)
        """
        if not self.is_available():
            return False, [], "OCR no disponible"
        
        try:
            # Cargar imagen
            image = Image.open(io.BytesIO(image_bytes))
            image_array = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            image_height, image_width = image_array.shape[:2]
            
            # Ejecutar OCR
            results = self._reader.readtext(image_array)
            
            # Procesar resultados con información de posición
            processed_results = []
            for bbox, text, confidence in results:
                # Calcular posición relativa
                if bbox:
                    y_coords = [point[1] for point in bbox]
                    x_coords = [point[0] for point in bbox]
                    y_max = max(y_coords) / image_height if image_height > 0 else 0
                    y_min = min(y_coords) / image_height if image_height > 0 else 0
                    x_max = max(x_coords) / image_width if image_width > 0 else 0
                    x_min = min(x_coords) / image_width if image_width > 0 else 0
                    
                    processed_results.append({
                        "text": text,
                        "confidence": float(confidence),
                        "bbox": bbox,
                        "position": {
                            "y_min": float(y_min),
                            "y_max": float(y_max),
                            "x_min": float(x_min),
                            "x_max": float(x_max)
                        }
                    })
            
            return True, processed_results, None
            
        except Exception as e:
            error_msg = f"Error procesando imagen: {str(e)}"
            logger.error(error_msg)
            return False, [], error_msg
    
    def process_cedula(self, image_bytes: bytes) -> dict:
        """
        Procesa imagen de cédula con detección de confianza
        
        Args:
            image_bytes: Bytes de la imagen
            
        Returns:
            Diccionario con datos extraídos y scores de confianza
        """
        success, results_with_confidence, error = self.extract_text_with_confidence(image_bytes)
        
        if not success:
            return {
                "success": False,
                "error": error,
                "raw_text": None
            }
        
        cedula_data = extract_cedula_data(results_with_confidence)
        
        # Reconstruir texto completo para raw_text
        text = '\n'.join([item["text"] for item in results_with_confidence])
        
        return {
            "success": True,
            "nombres": cedula_data.get("nombres"),
            "nombres_confidence": cedula_data.get("nombres_confidence"),
            "apellidos": cedula_data.get("apellidos"),
            "apellidos_confidence": cedula_data.get("apellidos_confidence"),
            "numero_cedula": cedula_data.get("numero_cedula"),
            "numero_cedula_confidence": cedula_data.get("numero_cedula_confidence"),
            "fecha_nacimiento": cedula_data.get("fecha_nacimiento"),
            "nacionalidad": cedula_data.get("nacionalidad"),
            "lugar_nacimiento": cedula_data.get("lugar_nacimiento"),
            "sexo": cedula_data.get("sexo"),
            "raw_text": text,
            "error": None
        }
    
    def process_placa(self, image_bytes: bytes) -> dict:
        """
        Procesa imagen de placa vehicular
        
        Args:
            image_bytes: Bytes de la imagen
            
        Returns:
            Diccionario con datos extraídos
        """
        success, text, error = self.extract_text(image_bytes)
        
        if not success:
            return {
                "success": False,
                "error": error,
                "raw_text": None
            }
        
        placa_data = extract_placa_data(text)
        
        return {
            "success": True,
            "placa": placa_data.get("placa"),
            "raw_text": text,
            "error": None
        }
