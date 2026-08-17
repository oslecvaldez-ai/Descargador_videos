# SHARED_CORE - Núcleo de Funciones y Servicios Compartidos

## 1. Responsabilidad del Núcleo
Actuar como punto de acceso común y neutral para toda la aplicación, centralizando la persistencia de datos, utilidades de sistema operativo, análisis de texto y componentes visuales reutilizables. Ningún módulo se comunica directamente con otro; consumen las herramientas de este núcleo.

---

## 2. Estructura de Subcarpetas y Archivos

### A. Configuración y Persistencia (`src/SHARED_CORE/config/`)
* **`config_manager.py`**:
  * Manejo del archivo `config.json` (lectura, validación de integridad y escritura).
  * Constantes globales del sistema (`ARCHIVO_CONFIG`, `ARCHIVO_URLS`, `ARCHIVO_COOKIES`, `CARPETA_DESCARGAS`, `RUTA_DESTINO_DEFECTO`, `ARCHIVO_ICONO`).
  * Diccionario de configuración por defecto (`CONFIG_POR_DEFECTO`) para recuperación ante fallos.

### B. Utilidades del Sistema y Lógica (`src/SHARED_CORE/utils/`)
* **`file_utils.py`**:
  * `abrir_explorador_ruta(ruta)`: Resuelve la apertura del explorador de archivos nativo según la plataforma (`win32`, `darwin`, `linux`) y crea el directorio si no existe.
* **`series_parser.py`**:
  * `extraer_nombre_serie(nombre_archivo)`: Extrae mediante expresiones regulares patrones de series, libros numerados (ej: "1 Juan", "2 Reyes") y prefijos separados por guiones.
* **`console_redirector.py`**:
  * `RedireccionConsola`: Clase adaptadora que redirige flujos de texto (`stdout`/`stderr`) directamente a un widget `CTkTextbox`.

### C. Componentes UI Comunes (`src/SHARED_CORE/ui_common/`)
* Componentes o estilos visuales compartidos de CustomTkinter que puedan ser consumidos por más de un módulo.

---

## 3. Reglas de Modificación
1. **Neutralidad:** No debe contener llamadas ni dependencias importadas desde `src/MODULOS/`.
2. **Punto Único de Verdad:** Si una función o constante es requerida por dos o más módulos, debe alojarse aquí antes de programarla en un módulo específico.
3. **Resiliencia:** Cualquier función de E/S de archivos o llamadas al sistema debe contar con manejo de excepciones (`try/except`) para proteger la ejecución de la app.