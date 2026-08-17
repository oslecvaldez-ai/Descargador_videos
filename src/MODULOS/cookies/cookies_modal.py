import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from src.SHARED_CORE.config.config_manager import ARCHIVO_COOKIES


class CookiesModal(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent

        self.title("Actualizar cookies.txt")
        self.geometry("680x540")
        self.transient(parent)
        self.after(100, lambda: self.focus())

        lbl = ctk.CTkLabel(
            self, 
            text="Pega aquí el contenido copiado desde la extensión Get cookies.txt:",
            font=ctk.CTkFont(weight="bold")
        )
        lbl.pack(padx=14, pady=(14, 6), anchor="w")

        self.txt_ck = ctk.CTkTextbox(self, font=("Consolas", 11))
        self.txt_ck.pack(fill="both", expand=True, padx=14, pady=6)

        if os.path.exists(ARCHIVO_COOKIES):
            try:
                with open(ARCHIVO_COOKIES, 'r', encoding='utf-8') as f:
                    self.txt_ck.insert("1.0", f.read())
            except Exception:
                pass

        frame_btns = ctk.CTkFrame(self, fg_color="transparent")
        frame_btns.pack(fill="x", padx=14, pady=12)

        btn_guardar = ctk.CTkButton(
            frame_btns, 
            text="💾 Guardar Cookies", 
            fg_color="#2e7d32", 
            hover_color="#1b5e20", 
            command=self.guardar_cookies
        )
        btn_guardar.pack(side="right", padx=(6, 0))

        btn_cancel = ctk.CTkButton(
            frame_btns, 
            text="Cancelar", 
            fg_color="#555", 
            hover_color="#666", 
            command=self.cerrar
        )
        btn_cancel.pack(side="right")

        self.protocol("WM_DELETE_WINDOW", self.cerrar)

    def guardar_cookies(self):
        texto = self.txt_ck.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "El contenido está vacío.", parent=self)
            return
        try:
            with open(ARCHIVO_COOKIES, 'w', encoding='utf-8') as f:
                f.write(texto + '\n')
            messagebox.showinfo("Éxito", "¡cookies.txt actualizado correctamente!", parent=self)
            self.cerrar()
        except Exception as ex:
            messagebox.showerror("Error", f"No se pudo guardar: {ex}", parent=self)

    def cerrar(self):
        self.parent.ventana_cookies = None
        self.destroy()