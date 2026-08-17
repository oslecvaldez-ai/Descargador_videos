import os
import threading
import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk

from src.SHARED_CORE.config.config_manager import (
    cargar_configuracion,
    guardar_configuracion,
    ARCHIVO_URLS,
    ARCHIVO_ICONO,
    CARPETA_DESCARGAS,
    RUTA_DESTINO_DEFECTO
)
from src.SHARED_CORE.utils.file_utils import abrir_explorador_ruta
from src.MODULOS.cookies.cookies_modal import CookiesModal
from src.MODULOS.ajustes_ayuda.settings_modal import SettingsModal
from src.MODULOS.ajustes_ayuda.help_modal import HelpModal
from src.MODULOS.descargas.downloader_engine import ejecutar_descarga
from src.MODULOS.organizador.organizer_engine import ejecutar_organizacion

# Configuración inicial previa a la UI
config_activa = cargar_configuracion()
ctk.set_appearance_mode(config_activa.get("modo_apariencia", "Dark"))
ctk.set_default_color_theme(config_activa.get("tema_color", "blue"))


class AplicacionPrincipal(ctk.CTk):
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
        # Header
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
            command=self.abrir_ajustes
        )
        btn_ajustes.pack(side="right", padx=(4, 12), pady=12)

        btn_ayuda = ctk.CTkButton(
            frame_header, 
            text="📖 Guía Instalación", 
            width=140, 
            command=self.abrir_ayuda
        )
        btn_ayuda.pack(side="right", padx=4, pady=12)

        # Cookies Card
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
            command=self.abrir_cookies
        )
        btn_cookies.pack(side="right", padx=12, pady=10)

        # URLs Card
        card_urls = ctk.CTkFrame(self, corner_radius=10)
        card_urls.pack(fill="both", expand=True, padx=16, pady=6)

        lbl_urls = ctk.CTkLabel(card_urls, text="🔗 Lista de Enlaces (uno por línea):", font=ctk.CTkFont(weight="bold"))
        lbl_urls.pack(anchor="w", padx=14, pady=(10, 4))

        self.txt_urls = ctk.CTkTextbox(card_urls, font=("Consolas", 12), corner_radius=8)
        self.txt_urls.pack(fill="both", expand=True, padx=14, pady=4)

        frame_url_btns = ctk.CTkFrame(card_urls, fg_color="transparent")
        frame_url_btns.pack(fill="x", padx=14, pady=(4, 10))

        btn_guardar = ctk.CTkButton(frame_url_btns, text="💾 Guardar en urls.txt", width=140, command=self.guardar_urls)
        btn_guardar.pack(side="left", padx=(0, 8))

        btn_limpiar = ctk.CTkButton(frame_url_btns, text="🗑️ Limpiar", width=90, fg_color="#555", hover_color="#666", command=lambda: self.txt_urls.delete("1.0", tk.END))
        btn_limpiar.pack(side="left")

        # Config Card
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

        btn_examinar = ctk.CTkButton(frame_ruta, text="📁", width=40, command=self.seleccionar_destino)
        btn_examinar.pack(side="left")

        card_config.columnconfigure(1, weight=1)

        # Action Buttons
        frame_acciones = ctk.CTkFrame(self, fg_color="transparent")
        frame_acciones.pack(fill="x", padx=16, pady=6)

        self.btn_descargar = ctk.CTkButton(
            frame_acciones, 
            text="⬇️  INICIAR DESCARGAS", 
            height=42, 
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.iniciar_descargas
        )
        self.btn_descargar.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_organizar = ctk.CTkButton(
            frame_acciones, 
            text="📦  Mover y Organizar Videos", 
            height=42, 
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2e7d32", 
            hover_color="#1b5e20", 
            command=self.iniciar_organizacion
        )
        btn_organizar.pack(side="right", fill="x", expand=True, padx=(6, 0))

        # Logs Card
        card_log = ctk.CTkFrame(self, corner_radius=10)
        card_log.pack(fill="both", expand=True, padx=16, pady=(6, 14))

        frame_log_head = ctk.CTkFrame(card_log, fg_color="transparent")
        frame_log_head.pack(fill="x", padx=14, pady=(8, 2))

        lbl_log = ctk.CTkLabel(frame_log_head, text="💻 Consola de Salida:", font=ctk.CTkFont(weight="bold"))
        lbl_log.pack(side="left")

        btn_descargas = ctk.CTkButton(
            frame_log_head, 
            text="📂 Abrir Descargas", 
            width=130, 
            height=26, 
            command=lambda: abrir_explorador_ruta(CARPETA_DESCARGAS)
        )
        btn_descargas.pack(side="right", padx=(4, 0))

        btn_disco = ctk.CTkButton(
            frame_log_head, 
            text="💽 Abrir Disco", 
            width=110, 
            height=26, 
            command=lambda: abrir_explorador_ruta(self.entry_ruta.get())
        )
        btn_disco.pack(side="right")

        self.txt_log = ctk.CTkTextbox(card_log, font=("Consolas", 11), state="disabled", corner_radius=8)
        self.txt_log.pack(fill="both", expand=True, padx=14, pady=(4, 12))

    def log(self, mensaje):
        self.txt_log.configure(state="normal")
        self.txt_log.insert(tk.END, mensaje)
        self.txt_log.see(tk.END)
        self.txt_log.configure(state="disabled")

    def al_cambiar_calidad(self, valor):
        altura = '1080' if '1080' in valor else ('720' if '720' in valor else ('480' if '480' in valor else '360'))
        self.config["calidad_predeterminada"] = altura
        guardar_configuracion(self.config)

    def abrir_ajustes(self):
        if self.ventana_ajustes is not None and self.ventana_ajustes.winfo_exists():
            self.ventana_ajustes.lift()
            self.ventana_ajustes.focus()
            return
        self.ventana_ajustes = SettingsModal(self, self.config)

    def abrir_ayuda(self):
        if self.ventana_instrucciones is not None and self.ventana_instrucciones.winfo_exists():
            self.ventana_instrucciones.lift()
            self.ventana_instrucciones.focus()
            return
        self.ventana_instrucciones = HelpModal(self)

    def abrir_cookies(self):
        if self.ventana_cookies is not None and self.ventana_cookies.winfo_exists():
            self.ventana_cookies.lift()
            self.ventana_cookies.focus()
            return
        self.ventana_cookies = CookiesModal(self)

    def cargar_urls_iniciales(self):
        if os.path.exists(ARCHIVO_URLS):
            try:
                with open(ARCHIVO_URLS, 'r', encoding='utf-8') as f:
                    self.txt_urls.insert("1.0", f.read())
            except Exception as e:
                self.log(f"No se pudo leer {ARCHIVO_URLS}: {e}\n")

    def guardar_urls(self):
        contenido = self.txt_urls.get("1.0", tk.END).strip()
        try:
            with open(ARCHIVO_URLS, 'w', encoding='utf-8') as f:
                f.write(contenido + ('\n' if contenido else ''))
            messagebox.showinfo("Guardado", f"Se guardó la lista en {ARCHIVO_URLS}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")

    def seleccionar_destino(self):
        directorio = filedialog.askdirectory(initialdir=self.entry_ruta.get(), title="Seleccionar Carpeta / Disco de Destino")
        if directorio:
            self.entry_ruta.delete(0, tk.END)
            self.entry_ruta.insert(0, directorio)
            self.config["ruta_destino"] = directorio
            guardar_configuracion(self.config)

    def iniciar_descargas(self):
        urls_texto = self.txt_urls.get("1.0", tk.END).splitlines()
        urls = [u.strip() for u in urls_texto if u.strip() and not u.strip().startswith('#')]

        if not urls:
            messagebox.showwarning("Sin enlaces", "Por favor ingresa al menos una URL de YouTube.")
            return

        self.guardar_urls()
        self.btn_descargar.configure(state="disabled")

        sel = self.combo_calidad.get()
        altura = '1080' if '1080' in sel else ('720' if '720' in sel else ('480' if '480' in sel else '360'))

        self.log(f"\n=========================================\nIniciando descarga de {len(urls)} video(s) [Máx: {altura}p]...\n=========================================\n")

        def al_terminar():
            self.after(0, lambda: self.btn_descargar.configure(state="normal"))

        hilo = threading.Thread(
            target=ejecutar_descarga, 
            args=(urls, altura, self.txt_log, al_terminar), 
            daemon=True
        )
        hilo.start()

    def iniciar_organizacion(self):
        destino = self.entry_ruta.get().strip()
        if not destino:
            messagebox.showwarning("Ruta no definida", "Ingresa una ruta de destino válida.")
            return

        self.config["ruta_destino"] = destino
        guardar_configuracion(self.config)

        hilo = threading.Thread(
            target=ejecutar_organizacion, 
            args=(destino, self.log), 
            daemon=True
        )
        hilo.start()


if __name__ == '__main__':
    app = AplicacionPrincipal()
    app.mainloop()