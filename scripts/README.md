# Scripts de Automatización e Inyección de Contexto DGC

Este directorio contiene las herramientas de soporte para la metodología de Desarrollo Guiado por Contexto (DGC). Su propósito es facilitar la inspección del proyecto y la consolidación de código para interactuar con agentes de Inteligencia Artificial sin pérdida de contexto.

---

## 📂 Archivos en este Directorio

* **`list_tree.py`**: Genera un mapa visual del árbol de carpetas y archivos del proyecto, ignorando directorios temporales, entornos virtuales y caché (`__pycache__`, `dist`, `build`, etc.).
* **`export_module.py`**: Recorre un módulo o carpeta específica y consolida todos sus archivos (`.py`, `.json`, `.md`) dentro de un único archivo `CONSOLIDADO_[ruta].txt` con encabezados de separación limpios.
* **`README.md`**: Manual de referencia técnica sobre el uso de los scripts.

---

## 🚀 Uso mediante el Orquestador Central (`task.py`)

Desde la raíz del proyecto, puedes ejecutar cualquier tarea mediante `python task.py`:

```bash
# Inspeccionar la estructura del proyecto en la consola
python task.py tree

# Guardar la estructura en ESTRUCTURA_PROYECTO.txt
python task.py tree:file

# Consolidar el núcleo compartido
python task.py export:core

# Consolidar módulos específicos
python task.py export:descargas
python task.py export:organizador
python task.py export:cookies
python task.py export:ajustes
python task.py export:docs

# Limpiar y compilar el binario ejecutable
python task.py build
```

---

## 🛠️ Ejecución Directa de los Scripts

También puedes invocar los scripts de forma individual pasando rutas personalizadas:

```bash
# Exportar una ruta arbitraria
python scripts/export_module.py src/SHARED_CORE/config

# Generar árbol y guardarlo en archivo
python scripts/list_tree.py --to-file
```

---

## 📋 Flujo de Trabajo con IA
1. Ejecuta el comando de exportación del módulo en el que vas a trabajar (ej: `python task.py export:descargas`).
2. Abre el chat con la IA y adjunta el archivo generado `CONSOLIDADO_src_MODULOS_descargas.txt` junto con el archivo de especificación `DOCS_CONTEXT/MOD_01_DESCARGAS.md`.
3. Solicita la tarea o corrección manteniendo el contexto completamente aislado.