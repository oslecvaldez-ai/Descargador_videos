import os


CARPETAS_IGNORAR = {
    '__pycache__', '.venv', 'venv', 'env', 'build', 'dist', 
    '.git', '.idea', '.vscode', 'node_modules'
}


def generar_arbol(guardar_archivo=False):
    """Genera y muestra/guarda la estructura de directorios del proyecto."""
    lineas = []
    ruta_raiz = os.path.abspath('.')

    for raiz, dirs, archivos in os.walk(ruta_raiz):
        dirs[:] = [d for d in dirs if d not in CARPETAS_IGNORAR]
        
        nivel = raiz.replace(ruta_raiz, '').count(os.sep)
        if nivel > 4:
            continue
            
        nombre_dir = os.path.basename(raiz)
        if raiz == ruta_raiz:
            lineas.append(".")
        else:
            lineas.append(f"{'  ' * nivel}└── {nombre_dir}/")
            
        for f in archivos:
            if not f.endswith(('.pyc', '.spec')):
                lineas.append(f"{'  ' * (nivel + 1)}├── {f}")

    salida = "\n".join(lineas)
    
    if guardar_archivo:
        with open("ESTRUCTURA_PROYECTO.txt", "w", encoding="utf-8") as f:
            f.write(salida)
        print("✔ Estructura guardada en ESTRUCTURA_PROYECTO.txt")
    else:
        print(salida)


if __name__ == '__main__':
    import sys
    guardar = "--to-file" in sys.argv or "-f" in sys.argv
    generar_arbol(guardar)