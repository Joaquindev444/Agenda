from datetime import date, datetime
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from gestor_fechas.ui.ventana_resumen import VentanaResumenTurnos
from gestor_fechas.ui.ventana_turno import VentanaTurno

from gestor_fechas.utils.date_helpers import (
	DIAS_SEMANA,
	MESES,
	obtener_anios_dinamicos,
	obtener_matriz_mes,
)

class CalendarioApp(tk.Tk):
    def __init__(self, agenda_service,auth_service,on_logout,dias_iniciales=None):
        super().__init__()
        
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.title("Sistema de Gestión de Fechas — Turnos de Trenzas")
        self.geometry("850x600")
        self.configure(bg="#f4f6f9")

        self.update_idletasks()

        ancho,alto = 850, 600
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        style = ttk.Style(self)
        style.theme_use("clam")
        
        self.agenda_service = agenda_service
        self.auth_service = auth_service
        self.on_logout = on_logout

        hoy = datetime.now()
        self.mes_var = tk.StringVar(value=MESES[hoy.month - 1])
        self.anio_var = tk.IntVar(value=hoy.year)
        
        self.dias_iniciales = dias_iniciales

        self._construir_barra_superior()
        self._construir_contenedor_calendario()
        self.actualizar_calendario()

    def _construir_barra_superior(self):
        frame_top = tk.Frame(self, bg="#2c3e50", pady=12, padx=20)
        frame_top.pack(fill=tk.X)

        tk.Label(
            frame_top,
            text="Mes:",
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        combo_mes = ttk.Combobox(
            frame_top,
            textvariable=self.mes_var,
            values=MESES,
            state="readonly",
            width=15,
            font=("Segoe UI", 10),
        )
        combo_mes.pack(side=tk.LEFT)

        tk.Button(
            frame_top,
            text="Ver todos los turnos",
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._abrir_resumen_turnos,
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            frame_top,
            text="Cerrar sesión",
            bg="#c0392b",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self._cerrar_sesion,
        ).pack(side=tk.LEFT, padx=5)
        
        combo_mes.bind(
            "<<ComboboxSelected>>",
            lambda e: self.actualizar_calendario()
        )

        anios = obtener_anios_dinamicos(5)
        combo_anio = ttk.Combobox(
            frame_top,
            textvariable=self.anio_var,
            values=anios,
            state="readonly",
            width=10,
            font=("Segoe UI", 10),
        )
        combo_anio.pack(side=tk.RIGHT)
        
        combo_anio.bind(
            "<<ComboboxSelected>>",
            lambda e: self.actualizar_calendario()
        )

        tk.Label(
            frame_top,
            text="Año:",
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.RIGHT, padx=(0, 8))

    def _construir_contenedor_calendario(self):
        self.frame_cal = tk.Frame(self, bg="#f4f6f9", padx=20, pady=20)
        self.frame_cal.pack(fill=tk.BOTH, expand=True)

    def actualizar_calendario(self):
        for widget in self.frame_cal.winfo_children():
            widget.destroy()

        for col in range(7):
            self.frame_cal.columnconfigure(col, weight=1, uniform="dias")

        for col, nombre_dia in enumerate(DIAS_SEMANA):
            tk.Label(
                self.frame_cal,
                text=nombre_dia,
                bg="#34495e",
                fg="white",
                font=("Segoe UI", 10, "bold"),
                pady=8,
            ).grid(row=0, column=col, sticky="nsew", padx=2, pady=2)

        mes_num = MESES.index(self.mes_var.get()) + 1
        anio_num = int(self.anio_var.get())

        semanas = obtener_matriz_mes(anio_num, mes_num)
        if self.dias_iniciales is not None:
            dias_con_turno = self.dias_iniciales
            self.dias_iniciales = None
        else:
            dias_con_turno = self.agenda_service.dias_programados_en_mes(
                anio_num,
                mes_num
            )

        for fila_idx, semana in enumerate(semanas, start=1):
            self.frame_cal.rowconfigure(fila_idx, weight=1, uniform="semanas")

            for col_idx, dia in enumerate(semana):
                if dia == 0:
                    celda = tk.Frame(self.frame_cal, bg="#e9ecef")
                    celda.grid(
                        row=fila_idx,
                        column=col_idx,
                        sticky="nsew",
                        padx=2,
                        pady=2
                    )
                else:
                    programado = dia in dias_con_turno
                    color_fondo = "#27ae60" if programado else "white"
                    color_texto = "white" if programado else "#2c3e50"

                    btn_dia = tk.Button(
                        self.frame_cal,
                        text=str(dia),
                        bg=color_fondo,
                        fg=color_texto,
                        font=("Segoe UI", 12, "bold"),
                        relief="flat",
                        activebackground="#d6eaf8",
                        cursor="hand2",
                        command=lambda d=dia: self._abrir_ventana_dia(
                            d, mes_num, anio_num
                        ),
                    )
                    btn_dia.grid(
                        row=fila_idx,
                        column=col_idx,
                        sticky="nsew",
                        padx=2,
                        pady=2
                    )

    def _abrir_ventana_dia(self, dia: int, mes: int, anio: int):
        fecha_sel = date(anio, mes, dia)

        VentanaTurno(
            parent=self,
            fecha_sel=fecha_sel,
            service=self.agenda_service,
            on_guardar=self.actualizar_calendario,
        )
        
    def _abrir_resumen_turnos(self):
        VentanaResumenTurnos(
            parent=self,
            service=self.agenda_service,
        )
        
    def _cerrar_sesion(self):
        confirmar = messagebox.askyesno(
            "Cerrar sesión",
            "¿Estás seguro de que querés cerrar sesión?"
        )

        if not confirmar:
            return

        try:
            self.auth_service.cerrar_sesion()
            self.destroy()
            self.on_logout()

        except Exception:
            messagebox.showerror(
                "Error",
                "No se pudo cerrar la sesión. "
                "Intentá nuevamente."
            )