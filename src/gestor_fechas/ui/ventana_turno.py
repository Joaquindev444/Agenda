from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk
from gestor_fechas.core.models import Turno
from gestor_fechas.services.agenda_service import AgendaService, HORARIOS_DISPONIBLES
from gestor_fechas.ui.ventana_tabla import VentanaTablaTurnos


class VentanaTurno(tk.Toplevel):
    """Ventana compacta enfocada en cargar un nuevo turno y acceder a la tabla."""

    def __init__(
        self, parent, fecha_sel: date, service: AgendaService, on_guardar
    ):
        super().__init__(parent)
        self.fecha_sel = fecha_sel
        self.service = service
        self.on_guardar = on_guardar

        self.title(f"Nuevo Turno — {fecha_sel.strftime('%d/%m/%Y')}")
        self.geometry("420x340")
        self.resizable(False, False)
        self.configure(bg="#f4f6f9")
        self.transient(parent)
        self.grab_set()

        self.update_idletasks()

        ancho,alto = 420, 340
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self._construir_ui()

    def _construir_ui(self):
        tk.Label(
            self,
            text=f"Programar Turno — {self.fecha_sel.strftime('%d/%m/%Y')}",
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            pady=10,
        ).pack(fill=tk.X)

        frame_form = tk.Frame(self, bg="#f4f6f9", padx=20, pady=15)
        frame_form.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            frame_form, text="Nombre:", bg="#f4f6f9", font=("Segoe UI", 10)
        ).grid(row=0, column=0, sticky="w", pady=6)
        self.entry_nombre = ttk.Entry(frame_form, width=28)
        self.entry_nombre.grid(row=0, column=1, sticky="ew", pady=6, padx=(10, 0))

        tk.Label(
            frame_form, text="Número:", bg="#f4f6f9", font=("Segoe UI", 10)
        ).grid(row=1, column=0, sticky="w", pady=6)
        self.entry_numero = ttk.Entry(frame_form, width=28)
        self.entry_numero.grid(row=1, column=1, sticky="ew", pady=6, padx=(10, 0))

        tk.Label(
            frame_form, text="Tipo de trenzas:", bg="#f4f6f9", font=("Segoe UI", 10)
        ).grid(row=2, column=0, sticky="w", pady=6)
        self.entry_trenzas = ttk.Entry(frame_form, width=28)
        self.entry_trenzas.grid(row=2, column=1, sticky="ew", pady=6, padx=(10, 0))

        tk.Label(
            frame_form, text="Precio:", bg="#f4f6f9", font=("Segoe UI", 10)
        ).grid(row=3, column=0, sticky="w", pady=6)
        self.entry_precio = ttk.Entry(frame_form, width=28)
        self.entry_precio.grid(row=3, column=1, sticky="ew", pady=6, padx=(10, 0))

        tk.Label(
            frame_form, text="Hora (HH:MM):", bg="#f4f6f9", font=("Segoe UI", 10)
        ).grid(row=4, column=0, sticky="w", pady=6)
        self.combo_hora = ttk.Combobox(
            frame_form,
            values=HORARIOS_DISPONIBLES,
            state="normal",
            width=14,
        )
        self.combo_hora.set("08:00")
        self.combo_hora.grid(row=4, column=1, sticky="w", pady=6, padx=(10, 0))

        frame_form.columnconfigure(1, weight=1)

        frame_botones = tk.Frame(self, bg="#f4f6f9", padx=20, pady=12)
        frame_botones.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Button(
            frame_botones,
            text="Guardar turno",
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._guardar_turno,
        ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))

        cant_turnos = len(self.service.obtener_turnos_dia(self.fecha_sel))
        self.btn_ver = tk.Button(
            frame_botones,
            text=f"Ver turnos ({cant_turnos})",
            bg="#2980b9",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._abrir_tabla_dia,
        )
        self.btn_ver.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=(6, 0))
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
            lambda event: self._guardar_turno()
        )

    def _actualizar_contador_boton(self):
        cant_turnos = len(self.service.obtener_turnos_dia(self.fecha_sel))
        self.btn_ver.config(text=f"Ver turnos ({cant_turnos})")

    def _guardar_turno(self):
        nombre = self.entry_nombre.get().strip().capitalize()
        numero = self.entry_numero.get().strip()
        tipo_trenzas = self.entry_trenzas.get().strip().capitalize()
        precio_texto = self.entry_precio.get().strip().replace(",", ".")
        hora_raw = self.combo_hora.get()

        if not nombre or not numero or not tipo_trenzas or not precio_texto:
            messagebox.showwarning(
                "Campos incompletos",
                "Completá nombre, número, tipo de trenzas y precio.",
                parent=self,
            )
            return

        try:
            precio = float(precio_texto)
            if precio < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Precio inválido",
                "Ingresá un precio numérico válido (ej: 15000).",
                parent=self,
            )
            return

        try:
            hora_validada = self.service.validar_hora(hora_raw)
        except ValueError as err:
            messagebox.showerror("Hora inválida", str(err), parent=self)
            return

        turno = Turno(
            nombre=nombre,
            numero=numero,
            tipo_trenzas=tipo_trenzas,
            precio=precio,
            hora=hora_validada,
            fecha=self.fecha_sel,
        )

        try:
            self.service.agregar_turno(turno)
        except Exception as error:
            messagebox.showerror(
                "Error al guardar",
                f"No se pudo guardar el turno:\n{error}",
                parent=self,
            )
            return

        self.entry_nombre.delete(0, tk.END)
        self.entry_numero.delete(0, tk.END)
        self.entry_trenzas.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)

        self._actualizar_contador_boton()
        messagebox.showinfo(
            "Guardado", "Turno agendado correctamente.", parent=self
        )
        self.on_guardar()

    
    def _abrir_tabla_dia(self):
        def _al_cambiar_en_tabla():
            self._actualizar_contador_boton()
            self.on_guardar()

        VentanaTablaTurnos(
            parent=self,
            service=self.service,
            fecha_filtro=self.fecha_sel,
            titulo_ventana=f"Turnos del {self.fecha_sel.strftime('%d/%m/%Y')}",
            on_cambio=_al_cambiar_en_tabla,
        )