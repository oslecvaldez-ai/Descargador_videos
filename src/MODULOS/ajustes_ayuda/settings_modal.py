import customtkinter as ctk
from tkinter import messagebox
from src.SHARED_CORE.config.config_manager import guardar_configuracion


class SettingsModal(ctk.CTkToplevel):
    def __init__(self, parent, config):
        super().__init__(parent)
        self.parent = parent
        self.config = config

        self.title("Ajustes Visuales y Preferencias")
        self.geometry("460x340")
        self.transient(parent)
        self.after(100, lambda: self.focus())

        lbl_tit = ctk.CTkLabel(self, text="Personalizar Apariencia", font=ctk.CTkFont(size=16, weight="bold"))
        lbl_tit.pack(padx=16, pady=(16, 12))

        lbl_modo = ctk.CTkLabel(self, text="Modo de Apariencia:")
        lbl_modo.pack(padx=16, anchor="w")

        combo_modo = ctk.CTkOptionMenu(
            self, 
            values=["Dark", "Light", "System"],
            command=self.cambiar_modo
        )
        combo_modo.set(self.config.get("modo_apariencia", "Dark"))
        combo_modo.pack(fill="x", padx=16, pady=(4, 12))

        lbl_tema = ctk.CTkLabel(self, text="Tema de Acento (Requiere reiniciar la app):")
        lbl_tema.pack(padx=16, anchor="w")

        combo_tema = ctk.CTkOptionMenu(
            self, 
            values=["blue", "dark-blue", "green"],
            command=self.cambiar_tema
        )
        combo_tema.set(self.config.get("tema_color", "blue"))
        combo_tema.pack(fill="x", padx=16, pady=(4, 16))

        btn_cerrar = ctk.CTkButton(self, text="Cerrar", command=self.cerrar)
        btn_cerrar.pack(pady=10)

        self.protocol("WM_DELETE_WINDOW", self.cerrar)

    def cambiar_modo(self, nuevo_modo):
        ctk.set_appearance_mode(nuevo_modo)
        self.config["modo_apariencia"] = nuevo_modo
        guardar_configuracion(self.config)
        self.after(100, lambda: self.focus())

    def cambiar_tema(self, nuevo_tema):
        self.config["tema_color"] = nuevo_tema
        guardar_configuracion(self.config)
        messagebox.showinfo("Tema Guardado", "El tema de color se aplicará completamente al reiniciar la aplicación.", parent=self)

    def cerrar(self):
        self.parent.ventana_ajustes = None
        self.destroy()