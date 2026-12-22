from datetime import datetime
from queue import Queue, Empty
from threading import Thread
from tkinter import messagebox

from gestor_fechas.app_factory import AppFactory
from gestor_fechas.ui.ventana_login import VentanaLogin
from gestor_fechas.ui.ventana_carga import VentanaCarga
from gestor_fechas.ui.menu import CalendarioApp

def cargar_datos_iniciales(agenda_service, resultado):
    """Carga los días programados del mes actual."""
    try:
        hoy = datetime.now()

        dias = agenda_service.dias_programados_en_mes(
            hoy.year,
            hoy.month
        )

        resultado.put((True, dias))

    except Exception as error:
        resultado.put((False, error))

def iniciar_aplicacion():
    app = AppFactory()

    while True:

        # 1. Login
        login = VentanaLogin(app.auth_service)
        login.mainloop()

        if login.usuario is None:
            break

        # 2. Ventana de carga
        carga = VentanaCarga()
        resultado = Queue()

        Thread(
            target=cargar_datos_iniciales,
            args=(app.agenda_service, resultado),
            daemon=True
        ).start()

        datos_iniciales = {"dias": None}

        def revisar_resultado():
            try:
                correcto, datos = resultado.get_nowait()

                if correcto:
                    datos_iniciales["dias"] = datos
                else:
                    messagebox.showerror(
                        "Error de conexión",
                        f"No se pudieron cargar los datos:\n{datos}",
                        parent=carga
                    )

                carga.progreso.stop()
                carga.destroy()

            except Empty:
                carga.after(100, revisar_resultado)

        carga.after(100, revisar_resultado)
        carga.mainloop()

        if datos_iniciales["dias"] is None:
            try:
                app.auth_service.cerrar_sesion()
            except Exception:
                pass

            continue

        # 3. Calendario
        sesion = {"cerrada": False}

        def al_cerrar_sesion():
            sesion["cerrada"] = True

        calendario = CalendarioApp(
            agenda_service=app.agenda_service,
            auth_service=app.auth_service,
            on_logout=al_cerrar_sesion,
            dias_iniciales=datos_iniciales["dias"]
        )

        calendario.mainloop()

        if sesion["cerrada"]:
            continue

        # Se cerró la ventana con la X.
        break

if __name__ == "__main__":
    iniciar_aplicacion()