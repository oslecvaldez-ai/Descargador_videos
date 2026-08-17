import customtkinter as ctk


class HelpModal(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.title("Instrucciones de Instalación Multiplataforma")
        self.geometry("780x600")
        self.transient(parent)
        self.after(100, lambda: self.focus())

        tabview = ctk.CTkTabview(self)
        tabview.pack(fill="both", expand=True, padx=14, pady=14)

        tab_win = tabview.add("🪟 Windows (Desde Cero)")
        tab_lin = tabview.add("🐧 Linux (Debian/Ubuntu)")
        tab_mac = tabview.add("🍎 macOS")

        txt_w = ctk.CTkTextbox(tab_win, font=("Consolas", 12), wrap="word")
        txt_w.pack(fill="both", expand=True)
        txt_w.insert("1.0", """=== INSTALACIÓN EN WINDOWS (DESDE CERO) ===

1. INSTALAR COMPONENTES DEL SISTEMA:
   winget install Python.Python.3.12
   winget install Gyan.FFmpeg
   winget install --id=DenoLand.Deno

2. LIBRERÍAS DE PYTHON:
   pip install yt-dlp customtkinter Pillow

3. COMPILACIÓN .EXE:
   pyinstaller --noconsole --onefile --collect-all customtkinter --icon=app_icon.ico --name="DescargadorHD" main.py
""")
        txt_w.configure(state="disabled")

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

3. LIBRERÍAS:
   pip install yt-dlp customtkinter Pillow --break-system-packages
""")
        txt_l.configure(state="disabled")

        txt_mac = ctk.CTkTextbox(tab_mac, font=("Consolas", 12), wrap="word")
        txt_mac.pack(fill="both", expand=True)
        txt_mac.insert("1.0", """=== INSTALACIÓN EN MACOS ===

1. HOMEBREW:
   brew install python ffmpeg deno
   pip3 install yt-dlp customtkinter Pillow
""")
        txt_mac.configure(state="disabled")

        self.protocol("WM_DELETE_WINDOW", self.cerrar)

    def cerrar(self):
        self.parent.ventana_instrucciones = None
        self.destroy()