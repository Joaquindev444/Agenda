
import tkinter as tk
from tkinter import ttk
from gestor_fechas.services.agenda_service import AgendaService
from gestor_fechas.utils.date_helpers import MESES


class VentanaResumenTurnos(tk.Toplevel):
	"""Resumen global de turnos agrupados por mes y año."""

	def __init__(self, parent, service: AgendaService):
		super().__init__(parent)

		self.service = service

		self.title("Resumen General de Turnos")
		self.geometry("650x450")
		self.minsize(600, 400)
		self.configure(bg="#f4f6f9")
		self.transient(parent)

		self.update_idletasks()

		ancho,alto = 650, 400
		x = (self.winfo_screenwidth() - ancho) // 2
		y = (self.winfo_screenheight() - alto) // 2
		self.geometry(f"{ancho}x{alto}+{x}+{y}")

		self._construir_ui()
		self._cargar_datos()

	def _construir_ui(self):
		tk.Label(
			self,
			text="Resumen General de Turnos",
			bg="#2c3e50",
			fg="white",
			font=("Segoe UI", 12, "bold"),
			pady=12,
		).pack(fill=tk.X)

		frame_tabla = tk.Frame(
			self,
			bg="#f4f6f9",
			padx=15,
			pady=15,
		)
		frame_tabla.pack(fill=tk.BOTH, expand=True)

		columnas = ("mes", "anio", "cantidad", "total")

		self.tabla = ttk.Treeview(
			frame_tabla,
			columns=columnas,
			show="headings",
		)

		self.tabla.heading("mes", text="Mes")
		self.tabla.heading("anio", text="Año")
		self.tabla.heading("cantidad", text="Cantidad")
		self.tabla.heading("total", text="Precio Total")

		self.tabla.column("mes", width=180, anchor="center")
		self.tabla.column("anio", width=100, anchor="center")
		self.tabla.column("cantidad", width=120, anchor="center")
		self.tabla.column("total", width=160, anchor="center")

		scrollbar = ttk.Scrollbar(
			frame_tabla,
			orient=tk.VERTICAL,
			command=self.tabla.yview,
		)

		self.tabla.configure(yscrollcommand=scrollbar.set)

		self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

		frame_pie = tk.Frame(
			self,
			bg="#e9ecef",
			padx=15,
			pady=10,
		)
		frame_pie.pack(fill=tk.X)

		self.lbl_resumen = tk.Label(
			frame_pie,
			text="",
			bg="#e9ecef",
			fg="#2c3e50",
			font=("Segoe UI", 10, "bold"),
		)
		self.lbl_resumen.pack(anchor="e")

	def _cargar_datos(self):
		for item in self.tabla.get_children():
			self.tabla.delete(item)

		turnos = self.service.obtener_todos_los_turnos()

		resumen = {}

		for turno in turnos:
			clave = (turno.fecha.year, turno.fecha.month)

			if clave not in resumen:
				resumen[clave] = {
					"cantidad": 0,
					"total": 0.0,
				}

			resumen[clave]["cantidad"] += 1
			resumen[clave]["total"] += turno.precio

		total_turnos = 0
		total_dinero = 0.0

		for (anio, mes), datos in sorted(resumen.items()):
			cantidad = datos["cantidad"]
			total = datos["total"]

			total_turnos += cantidad
			total_dinero += total

			self.tabla.insert(
				"",
				tk.END,
				values=(
					MESES[mes - 1],
					anio,
					cantidad,
					f"${total:,.2f}",
				),
			 )

		self.lbl_resumen.config(
			text=(
				f"Total de turnos: {total_turnos}  |  "
				f"Total acumulado: ${total_dinero:,.2f}"
			)
		)