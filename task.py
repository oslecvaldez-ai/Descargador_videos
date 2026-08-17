import os
import sys
import shutil
import subprocess

from scripts.list_tree import generar_arbol
from scripts.export_module import exportar


def compilar_exe():
    """Limpia compilaciones previas y genera el ejecutable con PyInstaller."""
    if sys.platform == 'win32':
        subprocess.run(["powershell", "-Command", "Stop-Process -Name DescargadorHD -Force -ErrorAction SilentlyContinue"], capture_output=True)

    for carpeta in ['build', 'dist']:
        if os.path.exists(carpeta):
            shutil.rmtree(carpeta, ignore_errors=True)

    comando = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--collect-all", "customtkinter",
        "--icon=app_icon.ico",
        "--name=DescargadorHD",
        "main.py"
    ]
    subprocess.run(comando)


if __name__ == '__main__':
    comando = sys.argv[1] if len(sys.argv) > 1 else "help"

    acciones = {
        "tree": lambda: generar_arbol(False),
        "tree:file": lambda: generar_arbol(True),
        "export:core": lambda: exportar("src/SHARED_CORE"),
        "export:descargas": lambda: exportar("src/MODULOS/descargas"),
        "export:organizador": lambda: exportar("src/MODULOS/organizador"),
        "export:cookies": lambda: exportar("src/MODULOS/cookies"),
        "export:ajustes": lambda: exportar("src/MODULOS/ajustes_ayuda"),
        "export:docs": lambda: exportar("DOCS_CONTEXT"),
        "build": compilar_exe
    }

    if comando in acciones:
        acciones[comando]()
    else:
        print("Comandos disponibles:")
        print("  python task.py tree               -> Muestra el árbol de archivos")
        print("  python task.py tree:file          -> Guarda el árbol en ESTRUCTURA_PROYECTO.txt")
        print("  python task.py export:core        -> Consolida SHARED_CORE")
        print("  python task.py export:descargas   -> Consolida Módulo Descargas")
        print("  python task.py export:organizador -> Consolida Módulo Organizador")
        print("  python task.py export:cookies     -> Consolida Módulo Cookies")
        print("  python task.py export:ajustes     -> Consolida Módulo Ajustes y Ayuda")
        print("  python task.py export:docs        -> Consolida DOCS_CONTEXT")
        print("  python task.py build              -> Compila el ejecutable .exe limpio")