import os
import sys
import re
import json
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
import yt_dlp

# Archivos de configuración y constantes
ARCHIVO_CONFIG = 'config.json'
ARCHIVO_URLS = 'urls.txt'
ARCHIVO_COOKIES = 'cookies.txt'
CARPETA_DESCARGAS = 'descargas'
RUTA_DESTINO_DEFECTO = r'G:\MIS_VIDEOS'
ARCHIVO_ICONO = 'app_icon.ico'

# Configuración por defecto (Fallback seguro)
CONFIG_POR_DEFECTO = {
    "modo_apariencia": "Dark",              # "Dark", "Light", "System"
    "tema_color": "blue",                   # "blue", "dark-blue", "green"
    "calidad_predeterminada": "1080",       # "1080", "720", "480", "360"
    "ruta_destino": RUTA_DESTINO_DEFECTO
}


def cargar_configuracion():
    """Lee config.json; si no existe o está corrupto, usa los valores por defecto."""
    if os.path.exists(ARCHIVO_CONFIG):
        try:
            with open(ARCHIVO_CONFIG, 'r', encoding='utf-8') as f:
                datos = json.load(f)
                config = CONFIG_POR_DEFECTO.copy()
                config.update(datos)
                return config
        except Exception:
            pass
    
    guardar_configuracion(CONFIG_POR_DEFECTO)
    return CONFIG_POR_DEFECTO.copy()


def guardar_configuracion(config_dict):
    """Guarda la configuración actual en config.json."""
    try:
        with open(ARCHIVO_CONFIG, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error al escribir {ARCHIVO_CONFIG}: {e}")


# Inicializar configuración antes de levantar la interfaz
config_activa = cargar_configuracion()
ctk.set_appearance_mode(config_activa.get("modo_apariencia", "Dark"))
ctk.set_default_color_theme(config_activa.get("tema_color", "blue"))


class RedireccionConsola:
    """Redirige las salidas de consola al cuadro de log de la interfaz."""
    def __init__(self, textbox):
        self.textbox = textbox

    def write(self, string):
        self.textbox.configure(state='normal')
        self.textbox.insert(tk.END, string)
        self.textbox.see(tk.END)
        self.textbox.configure(state='disabled')

    def flush(self):
        pass


def extraer_nombre_serie(nombre_archivo):
    """Analiza el nombre del archivo para detectar libros/series."""
    nombre_base = os.path.splitext(nombre_archivo)[0].strip()

    match_num_libro = re.match(r'^([1-3]\s+[a-zA-ZáéíóúÁÉÍÓÚñÑ]+)\s+\d+', nombre_base, re.IGNORECASE)
    if match_num_libro:
        return match_num_libro.group(1).upper().strip()

    match_palabra_num = re.match(r'^([a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+?)\s+(?:cap[íi]tulo\s+|cap\s+|\#)?\d+', nombre_base, re.IGNORECASE)
    if match_palabra_num:
        grupo = match_palabra_num.group(1).strip()
        if len(grupo) >= 3:
            return grupo.upper()

    partes = re.split(r'\s*[-–—_]\s*', nombre_base)
    if len(partes) > 1 and len(partes[0].strip()) >= 3:
        posible_cat = partes[0].strip()
        if re.search(r'[a-zA-ZáéíóúÁÉÍÓÚñÑ]', posible_cat):
            return posible_cat.upper()

    return None


class DescargadorModerno(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.config = config_activa
        self.ventana_ajustes = None
        self.ventana_cookies = None
        self.ventana_instrucciones = None

        self.title("YouTube HD Studio & Organizer")
        self.geometry("880x900")
        self.minsize(780, 720)

        if os.path.exists(ARCHIVO_ICONO):
            try:
                self.iconbitmap(ARCHIVO_ICONO)
            except Exception:
                pass

        self.crear_interfaz()
        self.cargar_urls_iniciales()

    def crear_interfaz(self):
        # Encabezado
        frame_header = ctk.CTkFrame(self, corner_radius=12)
        frame_header.pack(fill="x", padx=16, pady=(16, 8))

        lbl_titulo = ctk.CTkLabel(
            frame_header, 
            text="🎬 YOUTUBE HD DOWNLOADER", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        lbl_titulo.pack(side="left", padx=16, pady=12)

        btn_ajustes = ctk.CTkButton(
            frame_header,
            text="⚙️ Ajustes Visuales",
            width=140,
            command=self.abrir_ventana_ajustes
        )
        btn_ajustes.pack(side="right", padx=(4, 12), pady=12)

        btn_ayuda = ctk.CTkButton(
            frame_header,
            text="📖 Guía Instalación",
            width=140,
            command=self.abrir_instrucciones
        )
        btn_ayuda.pack(side="right", padx=4, pady=12)

        # Tarjeta 1: Autenticación de Cookies
        card_cookies = ctk.CTkFrame(self, corner_radius=10)
        card_cookies.pack(fill="x", padx=16, pady=6)

        lbl_ck = ctk.CTkLabel(card_cookies, text="🔐 Autenticación de Cookies:", font=ctk.CTkFont(weight="bold"))
        lbl_ck.pack(side="left", padx=14, pady=10)

        lbl_ck_desc = ctk.CTkLabel(card_cookies, text="Evita el error 403 actualizando tu sesión activa")
        lbl_ck_desc.pack(side="left", padx=4, pady=10)

        btn_cookies = ctk.CTkButton(
            card_cookies,
            text="📋 Pegar Cookies",
            width=140,
            fg_color="#D32F2F",
            hover_color="#9A0007",
            command=self.abrir_ventana_cookies
        )
        btn_cookies.pack(side="right", padx=12, pady=10)

        # Tarjeta 2: URLs
        card_urls = ctk.CTkFrame(self, corner_radius=10)
        card_urls.pack(fill="both", expand=True, padx=16, pady=6)

        lbl_urls = ctk.CTkLabel(card_urls, text="🔗 Lista de Enlaces (uno por línea):", font=ctk.CTkFont(weight="bold"))
        lbl_urls.pack(anchor="w", padx=14, pady=(10, 4))

        self.txt_urls = ctk.CTkTextbox(card_urls, font=("Consolas", 12), corner_radius=8)
        self.txt_urls.pack(fill="both", expand=True, padx=14, pady=4)

        frame_url_btns = ctk.CTkFrame(card_urls, fg_color="transparent")
        frame_url_btns.pack(fill="x", padx=14, pady=(4, 10))

        btn_guardar = ctk.CTkButton(frame_url_btns, text="💾 Guardar en urls.txt", width=140, command=self.guardar_urls_archivo)
        btn_guardar.pack(side="left", padx=(0, 8))

        btn_limpiar = ctk.CTkButton(frame_url_btns, text="🗑️ Limpiar", width=90, fg_color="#555", hover_color="#666", command=lambda: self.txt_urls.delete("1.0", tk.END))
        btn_limpiar.pack(side="left")

        # Tarjeta 3: Configuración y Destino
        card_config = ctk.CTkFrame(self, corner_radius=10)
        card_config.pack(fill="x", padx=16, pady=6)

        lbl_cal = ctk.CTkLabel(card_config, text="⚙️ Calidad Máxima:", font=ctk.CTkFont(weight="bold"))
        lbl_cal.grid(row=0, column=0, padx=14, pady=(10, 4), sticky="w")

        calidades_map = {"1080": "1080p (Full HD)", "720": "720p (HD)", "480": "480p (SD)", "360": "360p (Baja)"}
        valor_def_calidad = calidades_map.get(self.config.get("calidad_predeterminada", "1080"), "1080p (Full HD)")

        self.combo_calidad = ctk.CTkSegmentedButton(
            card_config, 
            values=["1080p (Full HD)", "720p (HD)", "480p (SD)", "360p (Baja)"],
            command=self.al_cambiar_calidad
        )
        self.combo_calidad.set(valor_def_calidad)
        self.combo_calidad.grid(row=1, column=0, padx=14, pady=(0, 10), sticky="w")

        lbl_dest = ctk.CTkLabel(card_config, text="💽 Destino Final / Disco:", font=ctk.CTkFont(weight="bold"))
        lbl_dest.grid(row=0, column=1, padx=14, pady=(10, 4), sticky="w")

        frame_ruta = ctk.CTkFrame(card_config, fg_color="transparent")
        frame_ruta.grid(row=1, column=1, padx=14, pady=(0, 10), sticky="ew")

        self.entry_ruta = ctk.CTkEntry(frame_ruta, width=220)
        self.entry_ruta.insert(0, self.config.get("ruta_destino", RUTA_DESTINO_DEFECTO))
        self.entry_ruta.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_examinar = ctk.CTkButton(frame_ruta, text="📁", width=40, command=self.seleccionar_ruta_destino)
        btn_examinar.pack(side="left")

        card_config.columnconfigure(1, weight=1)

        # Tarjeta 4: Acciones Principales
        frame_acciones = ctk.CTkFrame(self, fg_color="transparent")
        frame_acciones.pack(fill="x", padx=16, pady=6)

        self.btn_descargar = ctk.CTkButton(
            frame_acciones,
            text="⬇️  INICIAR DESCARGAS",
            height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.iniciar_hilo_descarga
        )
        self.btn_descargar.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_organizar = ctk.CTkButton(
            frame_acciones,
            text="📦  Mover y Organizar Videos",
            height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            command=self.iniciar_hilo_organizacion
        )
        btn_organizar.pack(side="right", fill="x", expand=True, padx=(6, 0))

        # Tarjeta 5: Log y Consola
        card_log = ctk.CTkFrame(self, corner_radius=10)
        card_log.pack(fill="both", expand=True, padx=16, pady=(6, 14))

        frame_log_head = ctk.CTkFrame(card_log, fg_color="transparent")
        frame_log_head.pack(fill="x", padx=14, pady=(8, 2))

        lbl_log = ctk.CTkLabel(frame_log_head, text="💻 Consola de Salida:", font=ctk.CTkFont(weight="bold"))
        lbl_log.pack(side="left")

        btn_abrir_descargas = ctk.CTkButton(
            frame_log_head, 
            text="📂 Abrir Descargas", 
            width=130, 
            height=26, 
            command=lambda: self.abrir_explorador(CARPETA_DESCARGAS)
        )
        btn_abrir_descargas.pack(side="right", padx=(4, 0))

        btn_abrir_disco = ctk.CTkButton(
            frame_log_head, 
            text="💽 Abrir Disco", 
            width=110, 
            height=26, 
            command=lambda: self.abrir_explorador(self.entry_ruta.get())
        )
        btn_abrir_disco.pack(side="right")

        self.txt_log = ctk.CTkTextbox(card_log, font=("Consolas", 11), state="disabled", corner_radius=8)
        self.txt_log.pack(fill="both", expand=True, padx=14, pady=(4, 12))

    def al_cambiar_calidad(self, valor):
        altura = '1080' if '1080' in valor else ('720' if '720' in valor else ('480' if '480' in valor else '360'))
        self.config["calidad_predeterminada"] = altura
        guardar_configuracion(self.config)

    def abrir_ventana_ajustes(self):
        if self.ventana_ajustes is not None and self.ventana_ajustes.winfo_exists():
            self.ventana_ajustes.lift()
            self.ventana_ajustes.focus()
            return

        self.ventana_ajustes = ctk.CTkToplevel(self)
        self.ventana_ajustes.title("Ajustes Visuales y Preferencias")
        self.ventana_ajustes.geometry("460x340")
        self.ventana_ajustes.transient(self)
        self.ventana_ajustes.after(100, lambda: self.ventana_ajustes.focus())

        lbl_tit = ctk.CTkLabel(self.ventana_ajustes, text="Personalizar Apariencia", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_tit.pack(padx=16, pady=(16, 12))

        lbl_modo = ctk.CTkLabel(self.ventana_ajustes, text="Modo de Apariencia:")
        lbl_modo.pack(padx=16, anchor="w")

        combo_modo = ctk.CTkOptionMenu(
            self.ventana_ajustes, 
            values=["Dark", "Light", "System"],
            command=self.cambiar_modo_apariencia
        )
        combo_modo.set(self.config.get("modo_apariencia", "Dark"))
        combo_modo.pack(fill="x", padx=16, pady=(4, 12))

        lbl_tema = ctk.CTkLabel(self.ventana_ajustes, text="Tema de Acento (Requiere reiniciar la app):")
        lbl_tema.pack(padx=16, anchor="w")

        combo_tema = ctk.CTkOptionMenu(
            self.ventana_ajustes, 
            values=["blue", "dark-blue", "green"],
            command=self.cambiar_tema_color
        )
        combo_tema.set(self.config.get("tema_color", "blue"))
        combo_tema.pack(fill="x", padx=16, pady=(4, 16))

        def cerrar_ventana():
            self.ventana_ajustes.destroy()
            self.ventana_ajustes = None

        self.ventana_ajustes.protocol("WM_DELETE_WINDOW", cerrar_ventana)

        btn_cerrar = ctk.CTkButton(self.ventana_ajustes, text="Cerrar", command=cerrar_ventana)
        btn_cerrar.pack(pady=10)

    def cambiar_modo_apariencia(self, nuevo_modo):
        ctk.set_appearance_mode(nuevo_modo)
        self.config["modo_apariencia"] = nuevo_modo
        guardar_configuracion(self.config)
        if self.ventana_ajustes and self.ventana_ajustes.winfo_exists():
            self.ventana_ajustes.after(100, lambda: self.ventana_ajustes.focus())

    def cambiar_tema_color(self, nuevo_tema):
        self.config["tema_color"] = nuevo_tema
        guardar_configuracion(self.config)
        messagebox.showinfo("Tema Guardado", "El tema de color se aplicará completamente al reiniciar la aplicación.", parent=self.ventana_ajustes)

    def cargar_urls_iniciales(self):
        if os.path.exists(ARCHIVO_URLS):
            try:
                with open(ARCHIVO_URLS, 'r', encoding='utf-8') as f:
                    self.txt_urls.insert("1.0", f.read())
            except Exception as e:
                self.imprimir_log(f"No se pudo leer {ARCHIVO_URLS}: {e}\n")

    def guardar_urls_archivo(self):
        contenido = self.txt_urls.get("1.0", tk.END).strip()
        try:
            with open(ARCHIVO_URLS, 'w', encoding='utf-8') as f:
                f.write(contenido + ('\n' if contenido else ''))
            messagebox.showinfo("Guardado", f"Se guardó la lista en {ARCHIVO_URLS}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar archivo: {e}")

    def seleccionar_ruta_destino(self):
        directorio = filedialog.askdirectory(initialdir=self.entry_ruta.get(), title="Seleccionar Carpeta / Disco de Destino")
        if directorio:
            self.entry_ruta.delete(0, tk.END)
            self.entry_ruta.insert(0, directorio)
            self.config["ruta_destino"] = directorio
            guardar_configuracion(self.config)

    def abrir_ventana_cookies(self):
        if self.ventana_cookies is not None and self.ventana_cookies.winfo_exists():
            self.ventana_cookies.lift()
            self.ventana_cookies.focus()
            return

        self.ventana_cookies = ctk.CTkToplevel(self)
        self.ventana_cookies.title("Actualizar cookies.txt")
        self.ventana_cookies.geometry("680x540")
        self.ventana_cookies.transient(self)
        self.ventana_cookies.after(100, lambda: self.ventana_cookies.focus())

        lbl = ctk.CTkLabel(
            self.ventana_cookies, 
            text="Pega aquí el contenido copiado desde la extensión Get cookies.txt:",
            font=ctk.CTkFont(weight="bold")
        )
        lbl.pack(padx=14, pady=(14, 6), anchor="w")

        txt_ck = ctk.CTkTextbox(self.ventana_cookies, font=("Consolas", 11))
        txt_ck.pack(fill="both", expand=True, padx=14, pady=6)

        if os.path.exists(ARCHIVO_COOKIES):
            try:
                with open(ARCHIVO_COOKIES, 'r', encoding='utf-8') as f:
                    txt_ck.insert("1.0", f.read())
            except Exception:
                pass

        def guardar_ck():
            texto = txt_ck.get("1.0", tk.END).strip()
            if not texto:
                messagebox.showwarning("Advertencia", "El contenido está vacío.", parent=self.ventana_cookies)
                return
            try:
                with open(ARCHIVO_COOKIES, 'w', encoding='utf-8') as f:
                    f.write(texto + '\n')
                messagebox.showinfo("Éxito", "¡cookies.txt actualizado correctamente!", parent=self.ventana_cookies)
                self.ventana_cookies.destroy()
                self.ventana_cookies = None
            except Exception as ex:
                messagebox.showerror("Error", f"No se pudo guardar: {ex}", parent=self.ventana_cookies)

        def cerrar_ck():
            self.ventana_cookies.destroy()
            self.ventana_cookies = None

        self.ventana_cookies.protocol("WM_DELETE_WINDOW", cerrar_ck)

        frame_ck_btns = ctk.CTkFrame(self.ventana_cookies, fg_color="transparent")
        frame_ck_btns.pack(fill="x", padx=14, pady=12)

        btn_guardar_ck = ctk.CTkButton(frame_ck_btns, text="💾 Guardar Cookies", fg_color="#2e7d32", hover_color="#1b5e20", command=guardar_ck)
        btn_guardar_ck.pack(side="right", padx=(6, 0))

        btn_cancel_ck = ctk.CTkButton(frame_ck_btns, text="Cancelar", fg_color="#555", hover_color="#666", command=cerrar_ck)
        btn_cancel_ck.pack(side="right")

    def abrir_instrucciones(self):
        if self.ventana_instrucciones is not None and self.ventana_instrucciones.winfo_exists():
            self.ventana_instrucciones.lift()
            self.ventana_instrucciones.focus()
            return

        self.ventana_instrucciones = ctk.CTkToplevel(self)
        self.ventana_instrucciones.title("Instrucciones de Instalación Multiplataforma")
        self.ventana_instrucciones.geometry("780x600")
        self.ventana_instrucciones.transient(self)
        self.ventana_instrucciones.after(100, lambda: self.ventana_instrucciones.focus())

        def cerrar_inst():
            self.ventana_instrucciones.destroy()
            self.ventana_instrucciones = None

        self.ventana_instrucciones.protocol("WM_DELETE_WINDOW", cerrar_inst)

        tabview = ctk.CTkTabview(self.ventana_instrucciones)
        tabview.pack(fill="both", expand=True, padx=14, pady=14)

        tab_win = tabview.add("🪟 Windows (Desde Cero)")
        tab_lin = tabview.add("🐧 Linux (Debian/Ubuntu)")
        tab_mac = tabview.add("🍎 macOS")

        # Texto Windows
        txt_w = ctk.CTkTextbox(tab_win, font=("Consolas", 12), wrap="word")
        txt_w.pack(fill="both", expand=True)
        txt_w.insert("1.0", """=== INSTALACIÓN EN WINDOWS (DESDE CERO) ===

1. INSTALAR PYTHON:
   Opción A (PowerShell):
   winget install Python.Python.3.12

   Opción B (python.org):
   - Descarga el instalador oficial.
   - ¡IMPORTANTE!: Marca la casilla "Add python.exe to PATH" antes de pulsar Instalar.

2. INSTALAR COMPONENTES DEL SISTEMA (FFmpeg y Deno):
   winget install Gyan.FFmpeg
   winget install --id=DenoLand.Deno

   *Nota: Cierra y vuelve a abrir PowerShell tras instalarlos.*

3. INSTALAR LIBRERÍAS DE PYTHON:
   pip install yt-dlp customtkinter Pillow

4. SESIÓN DE YOUTUBE (Evitar Error 403):
   - Instala en Chrome/Firefox la extensión "Get cookies.txt LOCALLY".
   - Abre youtube.com con tu sesión iniciada.
   - Copia las cookies desde la extensión y pulsa en "📋 Pegar Cookies" en esta app.

5. GENERAR EL EJECUTABLE .EXE:
   pip install pyinstaller
   pyinstaller --noconsole --onefile --collect-all customtkinter --icon=app_icon.ico --name="DescargadorHD" descargar.py
""")
        txt_w.configure(state="disabled")

        # Texto Linux
        txt_l = ctk.CTkTextbox(tab_lin, font=("Consolas", 12), wrap="word")
        txt_l.pack(fill="both", expand=True)
        txt_l.insert("1.0", """=== INSTALACIÓN EN LINUX (Debian/Ubuntu/Mint/antiX) ===

1. PAQUETES DEL SISTEMA:
   sudo apt update
   sudo apt install -y python3 python3-pip python3-tk ffmpeg curl

2. INSTALAR DENO:
   curl -fsSL https://deno.land/install.sh | sh
   export DENO_INSTALL="$HOME/.deno"
   export PATH="$DENO_INSTALL/bin:$PATH"

3. LIBRERÍAS DE PYTHON:
   pip install yt-dlp customtkinter Pillow --break-system-packages

4. EJECUCIÓN:
   python3 descargar.py
""")
        txt_l.configure(state="disabled")

        # Texto Mac
        txt_mac = ctk.CTkTextbox(tab_mac, font=("Consolas", 12), wrap="word")
        txt_mac.pack(fill="both", expand=True)
        txt_mac.insert("1.0", """=== INSTALACIÓN EN MACOS ===

1. HOMEBREW:
   brew install python ffmpeg deno
   pip3 install yt-dlp customtkinter Pillow

2. EJECUCIÓN:
   python3 descargar.py
""")
        txt_mac.configure(state="disabled")

    def imprimir_log(self, mensaje):
        self.txt_log.configure(state="normal")
        self.txt_log.insert(tk.END, mensaje)
        self.txt_log.see(tk.END)
        self.txt_log.configure(state="disabled")

    def abrir_explorador(self, ruta):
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

    def iniciar_hilo_descarga(self):
        urls_texto = self.txt_urls.get("1.0", tk.END).splitlines()
        urls = [u.strip() for u in urls_texto if u.strip() and not u.strip().startswith('#')]

        if not urls:
            messagebox.showwarning("Sin enlaces", "Por favor ingresa al menos una URL de YouTube.")
            return

        self.guardar_urls_archivo()
        self.btn_descargar.configure(state="disabled")

        sel = self.combo_calidad.get()
        altura = '1080' if '1080' in sel else ('720' if '720' in sel else ('480' if '480' in sel else '360'))

        self.imprimir_log(f"\n=========================================\nIniciando descarga de {len(urls)} video(s) [Máx: {altura}p]...\n=========================================\n")

        hilo = threading.Thread(target=self.proceso_descarga, args=(urls, altura), daemon=True)
        hilo.start()

    def proceso_descarga(self, urls, altura_max):
        if not os.path.exists(CARPETA_DESCARGAS):
            os.makedirs(CARPETA_DESCARGAS)

        formato = f'bestvideo[height<={altura_max}]+bestaudio/best[height<={altura_max}]/best'

        redir = RedireccionConsola(self.txt_log)
        stdout_original = sys.stdout
        stderr_original = sys.stderr
        sys.stdout = redir
        sys.stderr = redir

        opciones = {
            'outtmpl': f'{CARPETA_DESCARGAS}/%(title)s.%(ext)s',
            'format': formato,
            'merge_output_format': 'mp4',
            'ignoreerrors': True,
            'remote_components': ['ejs:github'],
        }

        if os.path.exists(ARCHIVO_COOKIES):
            opciones['cookiefile'] = ARCHIVO_COOKIES

        try:
            with yt_dlp.YoutubeDL(opciones) as ydl:
                ydl.download(urls)
            self.imprimir_log("\n✔ ¡Descargas finalizadas! Usa 'Mover y Organizar Videos' para mandarlos al disco.\n")
        except Exception as e:
            self.imprimir_log(f"\n✖ Error durante la descarga: {e}\n")
        finally:
            sys.stdout = stdout_original
            sys.stderr = stderr_original
            self.after(0, lambda: self.btn_descargar.configure(state="normal"))

    def iniciar_hilo_organizacion(self):
        destino = self.entry_ruta.get().strip()
        if not destino:
            messagebox.showwarning("Ruta no definida", "Ingresa una ruta de destino válida.")
            return

        self.config["ruta_destino"] = destino
        guardar_configuracion(self.config)

        hilo = threading.Thread(target=self.proceso_organizacion, args=(destino,), daemon=True)
        hilo.start()

    def proceso_organizacion(self, carpeta_destino):
        self.imprimir_log(f"\n=========================================\nOrganizando y moviendo archivos hacia: {carpeta_destino}\n=========================================\n")
        
        if not os.path.exists(CARPETA_DESCARGAS):
            self.imprimir_log("No existe la carpeta local de descargas.\n")
            return

        if not os.path.exists(carpeta_destino):
            try:
                os.makedirs(carpeta_destino)
            except Exception as e:
                self.imprimir_log(f"✖ Error: No se puede acceder o crear el destino '{carpeta_destino}'.\n{e}\n")
                return

        archivos = [f for f in os.listdir(CARPETA_DESCARGAS) if os.path.isfile(os.path.join(CARPETA_DESCARGAS, f))]
        extensiones_validas = ('.mp4', '.mkv', '.webm', '.avi', '.mp3', '.m4a')
        archivos_mover = [f for f in archivos if f.lower().endswith(extensiones_validas)]

        if not archivos_mover:
            self.imprimir_log("No hay archivos listos para mover en 'descargas'.\n")
            return

        movidos = 0
        for archivo in archivos_mover:
            ruta_origen = os.path.join(CARPETA_DESCARGAS, archivo)
            serie = extraer_nombre_serie(archivo)

            if serie:
                dir_final = os.path.join(carpeta_destino, serie)
                if not os.path.exists(dir_final):
                    os.makedirs(dir_final)
                ruta_final = os.path.join(dir_final, archivo)
                self.imprimir_log(f"-> Moviendo a [{serie}]: {archivo}\n")
            else:
                ruta_final = os.path.join(carpeta_destino, archivo)
                self.imprimir_log(f"-> Moviendo a [Raíz]: {archivo}\n")

            try:
                if os.path.exists(ruta_final):
                    os.remove(ruta_final)
                shutil.move(ruta_origen, ruta_final)
                movidos += 1
            except Exception as ex:
                self.imprimir_log(f"  ✖ Error al mover '{archivo}': {ex}\n")

        self.imprimir_log(f"\n✔ ¡Listo! Se movieron {movidos} de {len(archivos_mover)} archivo(s) a {carpeta_destino}\n")


if __name__ == '__main__':
    app = DescargadorModerno()
    app.mainloop()