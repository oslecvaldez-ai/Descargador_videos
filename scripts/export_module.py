import os
import sys

CARPETAS_IGNORAR = {
    '__pycache__', '.venv', 'venv', 'env', 'build', 'dist', 
    '.git', '.idea', '.vscode', 'node_modules'
}

EXTENSIONES_VALIDAS = ('.py', '.json', '.md', '.txt')


def exportar(ruta_modulo):
    """Consolida todos los archivos de un módulo o core en un único archivo de texto."""
    if not os.path.exists(ruta_modulo):
        print(f"✖ La ruta '{ruta_modulo}' no existe.")
        return

    nombre_limpio = ruta_modulo.replace('/', '_').replace('\\', '_').strip('_')
    archivo_salida = f"CONSOLIDADO_{nombre_limpio}.txt"

    print(f"Empaquetando archivos de '{ruta_modulo}' en {archivo_salida}...")

    contenido_total = []
    ruta_base = os.path.abspath('.')

    for raiz, dirs, archivos in os.walk(ruta_modulo):
        dirs[:] = [d for d in dirs if d not in CARPETAS_IGNORAR]
        
        for f in archivos:
            if f.endswith(EXTENSIONES_VALIDAS):
                ruta_completa = os.path.join(raiz, f)
                ruta_relativa = os.path.relpath(ruta_completa, ruta_base)
                
                encabezado = f"========================================\nFILE: {ruta_relativa}\n========================================\n"
                try:
                    with open(ruta_completa, 'r', encoding='utf-8', errors='ignore') as arch:
                        contenido = arch.read()
                    contenido_total.append(f"{encabezado}{contenido}\n\n")
                except Exception as e:
                    print(f"Error leyendo {ruta_relativa}: {e}")

    with open(archivo_salida, 'w', encoding='utf-8') as salida:
        salida.writelines(contenido_total)

    print(f"✔ ¡Listo! Archivo generado: {archivo_salida}")


if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else "src/SHARED_CORE"
    exportar(ruta)