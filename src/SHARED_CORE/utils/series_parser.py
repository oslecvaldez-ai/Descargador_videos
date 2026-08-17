import os
import re


def extraer_nombre_serie(nombre_archivo):
    """Analiza el nombre del archivo para detectar libros numerados o series."""
    nombre_base = os.path.splitext(nombre_archivo)[0].strip()

    match_num_libro = re.match(r'^([1-3]\s+[a-zA-ZáéíóúÁÉÍÓÚñÑ]+)\s+\d+', nombre_base, re.IGNORECASE)
    if match_num_libro:
        return match_num_libro.group(1).upper().strip()

    match_palabra_num = re.match(r'^([a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+?)\s+(?:cap[íi]tulo\s+|cap\s+|\#)?\d+', nombre_base, re.IGNORECASE)
    if match_palabra_num:
        grupo = match_palabra_num.group(1).strip()
        if len(grupo) >= 3:
            return grupo.upper()

    partes = re.split(r'\s*[-–—_]\s*', nombre_base)
    if len(partes) > 1 and len(partes[0].strip()) >= 3:
        posible_cat = partes[0].strip()
        if re.search(r'[a-zA-ZáéíóúÁÉÍÓÚñÑ]', posible_cat):
            return posible_cat.upper()

    return None