# MOD_01 - Gestión y Descarga de Videos (Downloader)

## 1. Responsabilidad del Módulo
Controlar la captura de enlaces de YouTube, la selección de resolución de video (1080p, 720p, 480p, 360p), la invocación del motor `yt-dlp` en un hilo secundario y la redirección de logs hacia la consola de la interfaz.

## 2. Frontera de Archivos
* **Punto de entrada visual:** `src/MODULOS/descargas/downloader_frame.py`
* **Motor de descarga:** `src/MODULOS/descargas/downloader_engine.py`

## 3. Dependencias de SHARED_CORE
* `src/SHARED_CORE/config/config_manager.py` (Lectura y guardado de calidad predeterminada)
* `src/SHARED_CORE/utils/console_redirector.py` (Captura de streams `stdout`/`stderr`)

## 4. Estado de Requerimientos
* [x] Cuadro de texto para inserción de URLs múltiples.
* [x] Carga automática y guardado manual hacia `urls.txt`.
* [x] Selector segmentado de calidad de video.
* [x] Ejecución desacoplada en hilo `threading.Thread` para no congelar la GUI.
* [x] Descarga con soporte de cookies y componentes remotos JS (Deno).
* [ ] Barra de progreso porcentual visual (opcional a futuro).