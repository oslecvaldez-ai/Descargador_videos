# MOD_02 - Clasificación y Almacenamiento (Organizer)

## 1. Responsabilidad del Módulo
Escanear los archivos completados en el directorio temporal `descargas/`, identificar patrones de nombres (libros bíblicos, series, capítulos) y moverlos automáticamente a sus carpetas correspondientes dentro de la ruta final configurada (por ejemplo `G:\MIS_VIDEOS`).

## 2. Frontera de Archivos
* **Punto de entrada visual:** `src/MODULOS/organizador/organizer_frame.py`
* **Motor de organización:** `src/MODULOS/organizador/organizer_engine.py`

## 3. Dependencias de SHARED_CORE
* `src/SHARED_CORE/config/config_manager.py` (Lectura y guardado de `ruta_destino`)
* `src/SHARED_CORE/utils/series_parser.py` (Lógica regex para extracción de series/libros)
* `src/SHARED_CORE/utils/file_utils.py` (Apertura de explorador de archivos nativo)

## 4. Estado de Requerimientos
* [x] Campo de texto y explorador para definir la ruta de destino final.
* [x] Detección inteligente por expresiones regulares (Libros numerados, Capítulos, Prefijos con guion).
* [x] Creación automática de subcarpetas temáticas si no existen.
* [x] Movimiento seguro con `shutil.move` y sobreescritura limpia.
* [x] Ejecución en hilo secundario con reporte de logs en tiempo real.