"""
Utilidades para extracción de datos desde OCR
"""
import re
from typing import Dict, Optional, List


def extract_cedula_data(ocr_results: List[dict]) -> Dict[str, Optional[str]]:
    """
    Extrae datos de cédula del resultado de OCR con confianza
    Optimizado para cédulas ecuatorianas donde los campos tienen posiciones consistentes
    
    Args:
        ocr_results: Lista de resultados de OCR con bounding boxes y confianza
        
    Returns:
        Diccionario con datos extraídos y scores de confianza
    """
    data = {
        "nombres": None,
        "nombres_confidence": 0.0,
        "apellidos": None,
        "apellidos_confidence": 0.0,
        "numero_cedula": None,
        "numero_cedula_confidence": 0.0,
        "fecha_nacimiento": None,
        "nacionalidad": None,
        "lugar_nacimiento": None,
        "sexo": None
    }
    
    # Palabras clave para filtrar
    palabras_invalidas = [
        "CONDICIÓN", "CIUDADANIA", "REPÚBLICA", "ECUADOR", "IDENTIDAD",
        "CÉDULA", "CEDULA", "FECHA", "DOCUMENTO", "NACIMIENTO", "LUGAR",
        "NACIONALIDAD", "SEXO", "VENCIMIENTO", "REGISTRO", "DIRECCIÓN",
        "GENERAL", "CIVIL"
    ]
    
    # Palabras que detienen la búsqueda
    palabras_parada = [
        "NOMBRES", "APELLIDOS", "FECHA", "SEXO", "NACIONAL", "VENCIMIENTO",
        "NACIMIENTO", "LUGAR", "DIRECCIÓN", "No", "DOCUMENTO"
    ]
    
    # Buscar labels y extraer valores después
    apellidos_idx = None
    nombres_idx = None
    nui_idx = None
    
    # Encontrar índices de labels
    for i, result in enumerate(ocr_results):
        text_upper = result["text"].upper()
        
        if "APELLIDO" in text_upper and apellidos_idx is None:
            apellidos_idx = i
        elif "NOMBRE" in text_upper and nombres_idx is None:
            nombres_idx = i
        elif "NUI" in text_upper and nui_idx is None:
            nui_idx = i
    
    # Extraer valores después de los labels
    # APELLIDOS: buscar el siguiente texto válido después de "APELLIDOS"
    # Regla: máximo 2 PALABRAS TOTALES (no items), solo mayúsculas
    if apellidos_idx is not None and apellidos_idx + 1 < len(ocr_results):
        apellidos_words = []
        palabra_count = 0
        primera_confianza = None
        
        # Buscar en máximo 3 items después del label
        for j in range(apellidos_idx + 1, min(apellidos_idx + 4, len(ocr_results))):
            candidate = ocr_results[j]["text"].strip()
            
            # Detener si encuentra una palabra de parada
            if any(palabra in candidate.upper() for palabra in palabras_parada):
                break
            
            # Validar que no sea una palabra inválida
            if any(palabra in candidate.upper() for palabra in palabras_invalidas):
                continue
            
            # Validar que sea principalmente letras (>80% letras)
            if candidate and not candidate.isdigit():
                letter_count = sum(1 for c in candidate if c.isalpha() or c.isspace())
                if letter_count / len(candidate) > 0.8 and len(candidate) > 2:
                    # Dividir en palabras y tomar máximo lo que falte hasta 2
                    words = candidate.upper().split()
                    remaining = 2 - palabra_count
                    
                    for word in words:
                        if remaining <= 0:
                            break
                        if word:  # No agregar palabras vacías
                            apellidos_words.append(word)
                            palabra_count += 1
                            remaining -= 1
                            if primera_confianza is None:
                                primera_confianza = ocr_results[j]["confidence"]
                    
                    # Detener si ya tenemos 2 palabras
                    if palabra_count >= 2:
                        break
        
        if apellidos_words:
            data["apellidos"] = " ".join(apellidos_words[:2])  # Máximo 2 palabras
            if primera_confianza is not None:
                data["apellidos_confidence"] = primera_confianza
    
    # NOMBRES: buscar el siguiente texto válido después de "NOMBRES"
    # Regla: máximo 2 PALABRAS TOTALES (no items), solo mayúsculas
    if nombres_idx is not None and nombres_idx + 1 < len(ocr_results):
        nombres_words = []
        palabra_count = 0
        primera_confianza = None
        
        # Buscar en máximo 3 items después del label
        for j in range(nombres_idx + 1, min(nombres_idx + 4, len(ocr_results))):
            candidate = ocr_results[j]["text"].strip()
            
            # Detener si encuentra una palabra de parada
            if any(palabra in candidate.upper() for palabra in palabras_parada):
                break
            
            # Validar que no sea una palabra inválida
            if any(palabra in candidate.upper() for palabra in palabras_invalidas):
                continue
            
            # Validar que sea principalmente letras (>80% letras)
            if candidate and not candidate.isdigit():
                letter_count = sum(1 for c in candidate if c.isalpha() or c.isspace())
                if letter_count / len(candidate) > 0.8 and len(candidate) > 2:
                    # Dividir en palabras y tomar máximo lo que falte hasta 2
                    words = candidate.upper().split()
                    remaining = 2 - palabra_count
                    
                    for word in words:
                        if remaining <= 0:
                            break
                        if word:  # No agregar palabras vacías
                            nombres_words.append(word)
                            palabra_count += 1
                            remaining -= 1
                            if primera_confianza is None:
                                primera_confianza = ocr_results[j]["confidence"]
                    
                    # Detener si ya tenemos 2 palabras
                    if palabra_count >= 2:
                        break
        
        if nombres_words:
            data["nombres"] = " ".join(nombres_words[:2])  # Máximo 2 palabras
            if primera_confianza is not None:
                data["nombres_confidence"] = primera_confianza
    
    # NÚMERO DE CÉDULA: buscar número de exactamente 10 dígitos cerca de NUI
    # Regla: siempre 10 dígitos exactos
    if nui_idx is not None:
        # Buscar en el texto del NUI mismo
        nui_text = ocr_results[nui_idx]["text"]
        cedula_match = re.search(r'(\d{10})', nui_text)
        if cedula_match:
            cedula_candidate = cedula_match.group(1)
            # Validar que sea exactamente 10 dígitos
            if len(cedula_candidate) == 10:
                data["numero_cedula"] = cedula_candidate
                data["numero_cedula_confidence"] = ocr_results[nui_idx]["confidence"]
        # Si no está en el mismo texto, buscar en los texts cercanos
        elif nui_idx + 1 < len(ocr_results):
            for j in range(nui_idx + 1, min(nui_idx + 3, len(ocr_results))):
                cedula_match = re.search(r'(\d{10})', ocr_results[j]["text"])
                if cedula_match:
                    cedula_candidate = cedula_match.group(1)
                    # Validar que sea exactamente 10 dígitos
                    if len(cedula_candidate) == 10:
                        data["numero_cedula"] = cedula_candidate
                        data["numero_cedula_confidence"] = ocr_results[j]["confidence"]
                        break
    
    # Si no se encontró NUI label, buscar número de exactamente 10 dígitos en la zona inferior
    if data["numero_cedula"] is None:
        for result in ocr_results:
            if result["position"]["y_min"] > 0.65:  # Zona inferior
                cedula_match = re.search(r'(\d{10})', result["text"])
                if cedula_match:
                    cedula_candidate = cedula_match.group(1)
                    # Validar que sea exactamente 10 dígitos
                    if len(cedula_candidate) == 10:
                        data["numero_cedula"] = cedula_candidate
                        data["numero_cedula_confidence"] = result["confidence"]
                        break
    
    # Buscar otros datos en todos los resultados
    all_text = ' '.join([item["text"] for item in ocr_results])
    
    # Extraer nacionalidad
    if 'ECUATORIANA' in all_text.upper():
        data["nacionalidad"] = "ECUATORIANA"
    
    # Extraer sexo
    if 'HOMBRE' in all_text.upper():
        data["sexo"] = "HOMBRE"
    elif 'MUJER' in all_text.upper():
        data["sexo"] = "MUJER"
    
    # Extraer fecha de nacimiento
    fecha_patterns = [
        r'(\d{1,2})\s*(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|ENE|FEB|MAR|ABR|MAY|JUN|JUL|AGO|SEP|OCT|NOV|DIC)\s*(\d{4})',
        r'(\d{1,2})\s*([A-Z]{3})\s*(\d{4})'
    ]
    for pattern in fecha_patterns:
        match = re.search(pattern, all_text, re.IGNORECASE)
        if match:
            data["fecha_nacimiento"] = match.group(0)
            break
    
    return data


def extract_placa_data(text: str) -> Dict[str, Optional[str]]:
    """
    Extrae número de placa vehicular del texto OCR
    
    Args:
        text: Texto extraído por OCR
        
    Returns:
        Diccionario con datos extraídos
    """
    data = {"placa": None}
    
    # Patrones de placas ecuatorianas
    placa_patterns = [
        r'([A-Z]{2,3}[-\s]*\d{3,4})',  # AAA-123
        r'([A-Z]{3}\d{3})',             # AAA123
        r'ECUADOR\s*([A-Z]{2,3}[.-\s]*\d{3,4})',  # ECUADOR PBN-9867
    ]
    
    for pattern in placa_patterns:
        match = re.search(pattern, text.upper())
        if match:
            placa = match.group(1).replace('-', '').replace(' ', '').replace('.', '')
            if len(placa) >= 5:  # Validar longitud mínima
                data["placa"] = placa
                break
    
    # Si no se encontró, buscar en líneas
    if not data["placa"]:
        lines = text.split('\n')
        for line in lines:
            line = line.strip().upper()
            if 'ECUADOR' in line and len(line) > 5:
                parts = line.replace('ECUADOR', '').strip()
                if parts and len(parts) >= 5:
                    data["placa"] = parts.replace(' ', '').replace('-', '')
                    break
    
    return data
