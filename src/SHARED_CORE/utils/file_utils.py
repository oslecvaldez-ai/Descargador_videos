import os
import sys
import subprocess
from tkinter import messagebox


def abrir_explorador_ruta(ruta):
    """Abre la ruta en el gestor de archivos nativo del SO activo."""
    ruta_abs = os.path.abspath(ruta)
    if not os.path.exists(ruta_abs):
        try:
            os.makedirs(ruta_abs)
        except Exception as e:
            messagebox.showerror("Error", f"No se puede acceder a: {ruta_abs}\n{e}")
            return

    if sys.platform == 'win32':
        os.startfile(ruta_abs)
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', ruta_abs])
    else:
        subprocess.Popen(['xdg-open', ruta_abs])