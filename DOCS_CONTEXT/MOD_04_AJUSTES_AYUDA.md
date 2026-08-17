# MOD_04 - Ajustes Visuales e Instrucciones del Sistema (Settings & Help)

## 1. Responsabilidad del Módulo
Administrar las preferencias visuales de la aplicación (modo claro/oscuro, temas de color) con persistencia inmediata en `config.json`, y desplegar la guía de instalación y dependencias del sistema para Windows, Linux y macOS.

## 2. Frontera de Archivos
* **Modal de Ajustes:** `src/MODULOS/ajustes_ayuda/settings_modal.py`
* **Modal de Ayuda e Instrucciones:** `src/MODULOS/ajustes_ayuda/help_modal.py`

## 3. Dependencias de SHARED_CORE
* `src/SHARED_CORE/config/config_manager.py` (Lectura y guardado de `modo_apariencia` y `tema_color`)

## 4. Estado de Requerimientos
* [x] Selector de modo de apariencia (`Dark`, `Light`, `System`) en tiempo real.
* [x] Selector de tema de color (`blue`, `dark-blue`, `green`).
* [x] Prevención de bloqueos de interfaz al alternar temas.
* [x] Pestañas de ayuda con comandos de instalación para Windows, Linux y macOS.