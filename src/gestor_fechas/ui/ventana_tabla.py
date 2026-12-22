from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk
from gestor_fechas.core.models import Turno
from gestor_fechas.services.agenda_service import AgendaService
from gestor_fechas.ui.ventana_editar import VentanaEditarTurno

class VentanaTablaTurnos(tk.Toplevel):
    """Ventana amplia con tabla tipo SQL y acciones de Editar / Eliminar."""

    def __init__(
        self,
		parent,
		service: AgendaService,
		fecha_filtro: date | None = None,
		titulo_ventana: str = "Listado de Turnos",
		on_cambio=None,
	):
        super().__init__(parent)
        self.service = service
        self.fecha_filtro = fecha_filtro
        self.on_cambio = on_cambio
        self._mapa_turnos: dict[str, Turno] = {}

        self.title(titulo_ventana)
        self.geometry("820x460")
        self.configure(bg="#f4f6f9")
        self.transient(parent)
    
        ancho,alto = 820, 460
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self._construir_ui(titulo_ventana)
        self.refrescar_tabla()

    def _construir_ui(self, titulo_ventana: str):
        tk.Label(
            self,
            text=titulo_ventana,
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            pady=10,
        ).pack(fill=tk.X)

        frame_acciones = tk.Frame(self, bg="#f4f6f9", padx=15)
        frame_acciones.pack(fill=tk.X, pady=(10, 0))

        tk.Button(
            frame_acciones,
            text="Editar seleccionado",
            bg="#2980b9",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._editar_seleccionado,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            frame_acciones,
            text="Eliminar seleccionado",
            bg="#c0392b",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._eliminar_seleccionado,
        ).pack(side=tk.LEFT)

        frame_tabla = tk.Frame(self, bg="#f4f6f9", padx=15, pady=12)
        frame_tabla.pack(fill=tk.BOTH, expand=True)

        columnas = ("hora", "nombre", "numero", "trenzas", "precio")
        self.tabla = ttk.Treeview(
            frame_tabla, columns=columnas, show="headings", height=12
        )

        self.tabla.heading("hora", text="Hora")
        self.tabla.heading("nombre", text="Cliente")
        self.tabla.heading("numero", text="Teléfono")
        self.tabla.heading("trenzas", text="Tipo de Trenzas")
        self.tabla.heading("precio", text="Precio")

        self.tabla.column("hora", width=70, anchor="center")
        self.tabla.column("nombre", width=155, anchor="center")
        self.tabla.column("numero", width=120, anchor="center")
        self.tabla.column("trenzas", width=190, anchor="center")
        self.tabla.column("precio", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            frame_tabla, orient=tk.VERTICAL, command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        frame_pie = tk.Frame(self, bg="#e9ecef", padx=15, pady=8)
        frame_pie.pack(fill=tk.X)

        self.lbl_resumen = tk.Label(
            frame_pie,
            text="",
            bg="#e9ecef",
            fg="#2c3e50",
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_resumen.pack(side=tk.RIGHT)

    def _obtener_turnos_actuales(self) -> list[Turno]:
        if self.fecha_filtro is not None:
            return self.service.obtener_turnos_dia(self.fecha_filtro)
        return self.service.obtener_todos_los_turnos()

    def refrescar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        self._mapa_turnos.clear()

        turnos = self._obtener_turnos_actuales()
        total_precio = 0.0

        for t in turnos:
            total_precio += t.precio
            iid = self.tabla.insert(
                "",
                tk.END,
                values=(
                    t.hora,
                    t.nombre,
                    t.numero,
                    t.tipo_trenzas,
                    f"${t.precio:,.2f}",
                ),
            )
            self._mapa_turnos[iid] = t

        self.lbl_resumen.config(
            text=(
                f"Total de turnos: {len(turnos)}   |   Total estimado:"
                f" ${total_precio:,.2f}"
            )
        )

    def _obtener_turno_seleccionado(self) -> Turno | None:
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Sin selección",
                "Seleccioná un turno de la tabla.",
                parent=self,
            )
            return None

        iid = seleccion[0]
        return self._mapa_turnos.get(iid)

    def _editar_seleccionado(self):
        turno = self._obtener_turno_seleccionado()
        if turno is None:
            return

        def _al_editar():
            self.refrescar_tabla()
            if self.on_cambio:
                self.on_cambio()

        VentanaEditarTurno(self, turno, self.service, _al_editar)

    def _eliminar_seleccionado(self):
        turno = self._obtener_turno_seleccionado()
        if turno is None or turno.id is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar el turno de {turno.nombre} a las {turno.hora}?",
            parent=self,
        )
        if not confirmar:
            return

        try:
            eliminado = self.service.eliminar_turno(turno.id)
        except Exception as error:
            messagebox.showerror(
                "Error al eliminar",
                f"No se pudo eliminar el turno:\n{error}",
                parent=self,
            )
            return

        if not eliminado:
            messagebox.showerror(
                "Turno no eliminado",
                "No se encontró el turno o no tenés permisos para eliminarlo.",
                parent=self,
            )
            return

        self.refrescar_tabla()
        if self.on_cambio:
            self.on_cambio()