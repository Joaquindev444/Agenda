import tkinter as tk
from tkinter import messagebox, ttk
from gestor_fechas.core.models import Turno
from gestor_fechas.services.agenda_service import AgendaService, HORARIOS_DISPONIBLES

class VentanaEditarTurno(tk.Toplevel):
	"""Ventana para modificar parcialmente un turno existente."""

	def __init__(self, parent, turno: Turno, service: AgendaService, on_guardado):
		super().__init__(parent)
		self.turno = turno
		self.service = service
		self.on_guardado = on_guardado

		self.title(f"Editar Turno #{turno.id}")
		self.geometry("460x390")
		self.resizable(False, False)
		self.configure(bg="#f4f6f9")
		self.transient(parent)
		self.grab_set()

		self.update_idletasks()

		ancho,alto = 460, 390
		x = (self.winfo_screenwidth() - ancho) // 2
		y = (self.winfo_screenheight() - alto) // 2
		self.geometry(f"{ancho}x{alto}+{x}+{y}")

		self._construir_ui()

	def _construir_ui(self):
		tk.Label(
			self,
			text=f"Editar Turno — {self.turno.fecha.strftime('%d/%m/%Y')}",
			bg="#2c3e50",
			fg="white",
			font=("Segoe UI", 11, "bold"),
			pady=10,
		).pack(fill=tk.X)

		tk.Label(
			self,
			text="Dejá vacío lo que no quieras modificar.",
			bg="#f4f6f9",
			fg="#7f8c8d",
			font=("Segoe UI", 9, "italic"),
		).pack(pady=(8, 0))

		frame_form = tk.Frame(self, bg="#f4f6f9", padx=20, pady=10)
		frame_form.pack(fill=tk.BOTH, expand=True)

		# Nombre
		tk.Label(
			frame_form, text="Nombre:", bg="#f4f6f9",
			font=("Segoe UI", 10)
		).grid(row=0, column=0, sticky="w", pady=4)

		self.entry_nombre = ttk.Entry(frame_form, width=28)
		self.entry_nombre.grid(row=0, column=1, sticky="ew", pady=4, padx=(10, 0))

		tk.Label(
			frame_form,
			text=f"Actual: {self.turno.nombre}",
			bg="#f4f6f9", fg="#7f8c8d",
			font=("Segoe UI", 8),
		).grid(row=1, column=1, sticky="w", padx=(10, 0))

		# Número
		tk.Label(
			frame_form, text="Número:", bg="#f4f6f9",
			font=("Segoe UI", 10)
		).grid(row=2, column=0, sticky="w", pady=4)

		self.entry_numero = ttk.Entry(frame_form, width=28)
		self.entry_numero.grid(row=2, column=1, sticky="ew", pady=4, padx=(10, 0))

		tk.Label(
			frame_form,
			text=f"Actual: {self.turno.numero}",
			bg="#f4f6f9", fg="#7f8c8d",
			font=("Segoe UI", 8),
		).grid(row=3, column=1, sticky="w", padx=(10, 0))

		# Tipo de trenzas
		tk.Label(
			frame_form, text="Tipo de trenzas:", bg="#f4f6f9",
			font=("Segoe UI", 10)
		).grid(row=4, column=0, sticky="w", pady=4)

		self.entry_trenzas = ttk.Entry(frame_form, width=28)
		self.entry_trenzas.grid(row=4, column=1, sticky="ew", pady=4, padx=(10, 0))

		tk.Label(
			frame_form,
			text=f"Actual: {self.turno.tipo_trenzas}",
			bg="#f4f6f9", fg="#7f8c8d",
			font=("Segoe UI", 8),
		).grid(row=5, column=1, sticky="w", padx=(10, 0))

		# Precio
		tk.Label(
			frame_form, text="Precio:", bg="#f4f6f9",
			font=("Segoe UI", 10)
		).grid(row=6, column=0, sticky="w", pady=4)

		self.entry_precio = ttk.Entry(frame_form, width=28)
		self.entry_precio.grid(row=6, column=1, sticky="ew", pady=4, padx=(10, 0))

		tk.Label(
			frame_form,
			text=f"Actual: ${self.turno.precio:g}",
			bg="#f4f6f9", fg="#7f8c8d",
			font=("Segoe UI", 8),
		).grid(row=7, column=1, sticky="w", padx=(10, 0))

		# Hora
		tk.Label(
			frame_form, text="Hora (HH:MM):", bg="#f4f6f9",
			font=("Segoe UI", 10)
		).grid(row=8, column=0, sticky="w", pady=4)

		self.combo_hora = ttk.Combobox(
			frame_form,
			values=HORARIOS_DISPONIBLES,
			state="normal",
			width=14
		)
		self.combo_hora.grid(row=8, column=1, sticky="w", pady=4, padx=(10, 0))

		tk.Label(
			frame_form,
			text=f"Actual: {self.turno.hora}",
			bg="#f4f6f9", fg="#7f8c8d",
			font=("Segoe UI", 8),
		).grid(row=9, column=1, sticky="w", padx=(10, 0))

		frame_form.columnconfigure(1, weight=1)

		tk.Button(
			self,
			text="Guardar cambios",
			bg="#27ae60",
			fg="white",
			font=("Segoe UI", 10, "bold"),
			relief="flat",
			pady=8,
			cursor="hand2",
			command=self._guardar_cambios,
		).pack(fill=tk.X, padx=20, pady=(0, 14))

		self._configurar_navegacion_enter()

	def _configurar_navegacion_enter(self):
		campos = [
			self.entry_nombre,
			self.entry_numero,
			self.entry_trenzas,
			self.entry_precio,
			self.combo_hora,
		]

		for actual, siguiente in zip(campos, campos[1:]):
			actual.bind(
				"<Return>",
				lambda event, widget=siguiente: widget.focus_set()
			)

		self.combo_hora.bind(
			"<Return>",
			lambda event: self._guardar_cambios()
		)

	def _guardar_cambios(self):
		nombre = self.entry_nombre.get().strip().capitalize()
		numero = self.entry_numero.get().strip()
		tipo_trenzas = self.entry_trenzas.get().strip().capitalize()
		precio_texto = self.entry_precio.get().strip().replace(",", ".")
		hora_raw = self.combo_hora.get().strip()

		# Verificar que exista al menos un cambio
		if not any([nombre, numero, tipo_trenzas, precio_texto, hora_raw]):
			messagebox.showinfo(
				"Sin cambios",
				"No ingresaste ningún dato para modificar.",
				parent=self
			)
			return

		# Validar precio solamente si fue ingresado
		precio = None

		if precio_texto:
			try:
				precio = float(precio_texto)

				if precio < 0:
					raise ValueError

			except ValueError:
				messagebox.showerror(
					"Precio inválido",
					"Ingresá un precio válido.",
					parent=self
				)
				return

		# Validar hora solamente si fue ingresada
		hora_validada = None

		if hora_raw:
			try:
				hora_validada = self.service.validar_hora(hora_raw)

			except ValueError as err:
				messagebox.showerror(
					"Hora inválida",
					str(err),
					parent=self
				)
				return

		# Aplicar únicamente los campos que no estén vacíos
		if nombre:
			self.turno.nombre = nombre

		if numero:
			self.turno.numero = numero

		if tipo_trenzas:
			self.turno.tipo_trenzas = tipo_trenzas

		if precio is not None:
			self.turno.precio = precio

		if hora_validada is not None:
			self.turno.hora = hora_validada

		# Actualizar servicio y tabla
		try:
			actualizado = self.service.editar_turno(self.turno)
		except Exception as error:
			messagebox.showerror(
				"Error al actualizar",
				f"No se pudo actualizar el turno:\n{error}",
				parent=self
			)
			return

		if not actualizado:
			messagebox.showerror(
				"Turno no actualizado",
				"No se encontró el turno o no tenés permisos para modificarlo.",
				parent=self
			)
			return

		self.on_guardado()

		messagebox.showinfo(
			"Turno actualizado",
			"Los cambios se guardaron correctamente.",
			parent=self
		)

		self.destroy()