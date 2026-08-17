# MOD_03 - Autenticación y Rotación de Sesión (Cookies Manager)

## 1. Responsabilidad del Módulo
Proveer una ventana modal independiente para pegar el contenido exportado desde extensiones Netscape (Get cookies.txt), validarlo y guardarlo en `cookies.txt` para evitar bloqueos HTTP 403 Forbidden y retos de bot.

## 2. Frontera de Archivos
* **Punto de entrada modal:** `src/MODULOS/cookies/cookies_modal.py`

## 3. Dependencias de SHARED_CORE
* `src/SHARED_CORE/config/config_manager.py` (Ruta y constante de `ARCHIVO_COOKIES`)

## 4. Estado de Requerimientos
* [x] Ventana modal `CTkToplevel` con gestión limpia de foco (`transient` / `focus`).
* [x] Carga automática del archivo `cookies.txt` existente al abrir.
* [x] Guardado directo y retroalimentación mediante `messagebox`.
* [x] Prevención de múltiples instancias abiertas simultáneamente.