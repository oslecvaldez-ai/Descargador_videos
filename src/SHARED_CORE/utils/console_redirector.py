import tkinter as tk


class RedireccionConsola:
    """Redirige las salidas estándar de consola a un widget CTkTextbox."""
    def __init__(self, textbox):
        self.textbox = textbox

    def write(self, string):
        self.textbox.configure(state='normal')
        self.textbox.insert(tk.END, string)
        self.textbox.see(tk.END)
        self.textbox.configure(state='disabled')

    def flush(self):
        pass