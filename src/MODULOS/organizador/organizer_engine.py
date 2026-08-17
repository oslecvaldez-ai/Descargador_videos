import os
import shutil
from src.SHARED_CORE.config.config_manager import CARPETA_DESCARGAS
from src.SHARED_CORE.utils.series_parser import extraer_nombre_serie


def ejecutar_organizacion(carpeta_destino, callback_log):
    """Mueve y clasifica archivos desde 'descargas/' hacia la ruta de destino."""
    callback_log(f"\n=========================================\nOrganizando y moviendo archivos hacia: {carpeta_destino}\n=========================================\n")
    
    if not os.path.exists(CARPETA_DESCARGAS):
        callback_log("No existe la carpeta local de descargas.\n")
        return

    if not os.path.exists(carpeta_destino):
        try:
            os.makedirs(carpeta_destino)
        except Exception as e:
            callback_log(f"✖ Error: No se puede acceder o crear el destino '{carpeta_destino}'.\n{e}\n")
            return

    archivos = [f for f in os.listdir(CARPETA_DESCARGAS) if os.path.isfile(os.path.join(CARPETA_DESCARGAS, f))]
    extensiones_validas = ('.mp4', '.mkv', '.webm', '.avi', '.mp3', '.m4a')
    archivos_mover = [f for f in archivos if f.lower().endswith(extensiones_validas)]

    if not archivos_mover:
        callback_log("No hay archivos listos para mover en 'descargas'.\n")
        return

    movidos = 0
    for archivo in archivos_mover:
        ruta_origen = os.path.join(CARPETA_DESCARGAS, archivo)
        serie = extraer_nombre_serie(archivo)

        if serie:
            dir_final = os.path.join(carpeta_destino, serie)
            if not os.path.exists(dir_final):
                os.makedirs(dir_final)
            ruta_final = os.path.join(dir_final, archivo)
            callback_log(f"-> Moviendo a [{serie}]: {archivo}\n")
        else:
            ruta_final = os.path.join(carpeta_destino, archivo)
            callback_log(f"-> Moviendo a [Raíz]: {archivo}\n")

        try:
            if os.path.exists(ruta_final):
                os.remove(ruta_final)
            shutil.move(ruta_origen, ruta_final)
            movidos += 1
        except Exception as ex:
            callback_log(f"  ✖ Error al mover '{archivo}': {ex}\n")

    callback_log(f"\n✔ ¡Listo! Se movieron {movidos} de {len(archivos_mover)} archivo(s) a {carpeta_destino}\n")