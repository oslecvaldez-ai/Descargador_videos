# MAIN_PLAN - YouTube HD Downloader & Studio Organizer

## 1. Objetivo del Proyecto

Aplicación de escritorio multiplataforma (Windows, Linux, macOS) orientada a la descarga masiva y eficiente de videos de YouTube en alta definición (hasta 1080p), con gestión ágil de autenticación (cookies.txt), tolerancia a rotación de sesiones y organización automática de archivos multimedia por libros/series hacia unidades de almacenamiento locales o externas.

---

## 2. Stack Tecnológico

- **Lenguaje:** Python 3.10+
- **Interfaz Gráfica:** CustomTkinter (soporte nativo para modo Dark/Light y temas de acento)
- **Motor de Descarga:** yt-dlp
- **Procesamiento y Fusión Multimedia:** FFmpeg (fusión de streams de video y audio en contenedor MP4)
- **Motor JavaScript:** Deno (resolución de retos n-sig / JavaScript de YouTube)
- **Empaquetado y Distribución:** PyInstaller

---

## 3. Arquitectura y Persistencia de Datos

- **Archivo de Configuración (`config.json`):**
  - `modo_apariencia`: "Dark" | "Light" | "System"
  - `tema_color`: "blue" | "dark-blue" | "green"
  - `calidad_predeterminada`: "1080" | "720" | "480" | "360"
  - `ruta_destino`: Ruta de almacenamiento final (por defecto `G:\MIS_VIDEOS`)
- **Archivos de Trabajo en Tiempo de Ejecución:**
  - `urls.txt`: Lista de enlaces por lotes.
  - `cookies.txt`: Tokens de autenticación Netscape para bypass de HTTP 403 Forbidden.
  - `descargas/`: Directorio temporal de descargas locales.

---

## 4. Reglas de Negocio Globales

1. **Ejecución Asíncrona (No congelar la GUI):** Todo proceso intensivo (descargas de red o movimiento masivo de archivos) debe ejecutarse obligatoriamente en hilos secundarios (`threading.Thread`).
2. **Resiliencia de Configuración:** La pérdida o corrupción de `config.json` jamás debe provocar una excepción fatal; el sistema debe recurrir al fallback por defecto y regenerar el archivo.
3. **Compatibilidad Multiplataforma Estricta:** Las llamadas al explorador de archivos deben resolver dinámicamente el sistema operativo (`win32` -> `os.startfile`, `linux` -> `xdg-open`, `darwin` -> `open`).
4. **Aislamiento Modular:** Cada módulo define fronteras estrictas. No se permite acoplamiento directo entre módulos visuales; la comunicación se realiza a través de `SHARED_CORE`.

---

## 5. Estructura del Sistema y Módulos

```text
DESCARGADOR_YT/
│
├── MAIN_PLAN.md
├── DOCS_CONTEXT/
│   ├── MOD_01_DESCARGAS.md
│   ├── MOD_02_ORGANIZADOR.md
│   ├── MOD_03_COOKIES.md
│   └── MOD_04_AJUSTES_AYUDA.md
│
├── config.json
├── urls.txt
├── cookies.txt
├── app_icon.ico
├── main.py
│
└── src/
    ├── SHARED_CORE/
    │   ├── config/
    │   │   └── config_manager.py
    │   ├── utils/
    │   │   ├── file_utils.py
    │   │   ├── series_parser.py
    │   │   └── console_redirector.py
    │   └── ui_common/
    │       └── custom_widgets.py
    │
    └── MODULOS/
        ├── descargas/
        │   ├── downloader_engine.py
        │   └── downloader_frame.py
        ├── organizador/
        │   ├── organizer_engine.py
        │   └── organizer_frame.py
        ├── cookies/
        │   └── cookies_modal.py
        └── ajustes_ayuda/
            ├── settings_modal.py
            └── help_modal.py
```

---

## 6. Listado Oficial de Módulos

- **`MOD_01_DESCARGAS`**: Gestión de URLs, selector de resolución, panel de logs y motor `yt-dlp`.
- **`MOD_02_ORGANIZADOR`**: Selector de disco destino y clasificación automática por carpetas temáticas/series.
- **`MOD_03_COOKIES`**: Editor y actualizador de sesión `cookies.txt`.
- **`MOD_04_AJUSTES_AYUDA`**: Personalización visual de CustomTkinter y documentación multi-SO integrada.
