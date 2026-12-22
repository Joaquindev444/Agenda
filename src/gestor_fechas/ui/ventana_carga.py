import tkinter as tk
from tkinter import ttk

class VentanaCarga(tk.Tk):
	def __init__(self):
		super().__init__()

		self.title("Agenda 2.0")
		self.geometry("350x160")
		self.resizable(False, False)
		self.configure(bg="#f4f6f9")

		self.update_idletasks()

		ancho,alto = 350, 160
		x = (self.winfo_screenwidth() - ancho) // 2
		y = (self.winfo_screenheight() - alto) // 2
		self.geometry(f"{ancho}x{alto}+{x}+{y}")

		self.protocol("WM_DELETE_WINDOW", self.destroy)

		contenedor = tk.Frame(
			self,
			bg="#f4f6f9",
			padx=25,
			pady=25
		)
  
		contenedor.pack(expand=True, fill="both")

		tk.Label(
			contenedor,
			text="Conectando con Agenda 2.0",
			font=("Segoe UI", 13, "bold"),
			bg="#f4f6f9",
			fg="#2c3e50"
		).pack(pady=(5, 15))

		self.mensaje = tk.StringVar(
			value="Cargando tus datos..."
		)

		tk.Label(
			contenedor,
			textvariable=self.mensaje,
			font=("Segoe UI", 10),
			bg="#f4f6f9",
			fg="#7f8c8d"
		).pack(pady=5)

		self.progreso = ttk.Progressbar(
			contenedor,
			mode="indeterminate",
			length=250
		)
		self.progreso.pack(pady=10)

		self.progreso.start(10)

	def actualizar_mensaje(self, mensaje):
		self.mensaje.set(mensaje)

if __name__ == "__main__":
    ventana = VentanaCarga()
    ventana.mainloop()