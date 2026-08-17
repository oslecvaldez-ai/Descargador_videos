import os
import json

ARCHIVO_CONFIG = 'config.json'
ARCHIVO_URLS = 'urls.txt'
ARCHIVO_COOKIES = 'cookies.txt'
CARPETA_DESCARGAS = 'descargas'
RUTA_DESTINO_DEFECTO = r'G:\MIS_VIDEOS'
ARCHIVO_ICONO = 'app_icon.ico'

CONFIG_POR_DEFECTO = {
    "modo_apariencia": "Dark",
    "tema_color": "blue",
    "calidad_predeterminada": "1080",
    "ruta_destino": RUTA_DESTINO_DEFECTO
}


def cargar_configuracion():
    """Lee config.json; si no existe o está corrupto, recurre al fallback seguro."""
    if os.path.exists(ARCHIVO_CONFIG):
        try:
            with open(ARCHIVO_CONFIG, 'r', encoding='utf-8') as f:
                datos = json.load(f)
                config = CONFIG_POR_DEFECTO.copy()
                config.update(datos)
                return config
        except Exception:
            pass
    guardar_configuracion(CONFIG_POR_DEFECTO)
    return CONFIG_POR_DEFECTO.copy()


def guardar_configuracion(config_dict):
    """Guarda la configuración en config.json."""
    try:
        with open(ARCHIVO_CONFIG, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error al escribir {ARCHIVO_CONFIG}: {e}")