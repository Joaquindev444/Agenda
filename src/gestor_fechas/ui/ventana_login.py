import tkinter as tk
from tkinter import ttk, messagebox

class VentanaLogin(tk.Tk):
    def __init__(self, auth_service):
        super().__init__()
        
        self.protocol(
            "WM_DELETE_WINDOW",
            self._cerrar_ventana
        )

        self.auth_service = auth_service
        self.usuario = None

        self.title("Agenda 2.0 — Acceso")
        self.geometry("400x450")
        self.resizable(False, False)
        self.configure(bg="#f4f6f9")

        self.update_idletasks()

        ancho,alto = 400, 450
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

        self._construir_ui()

    def _construir_ui(self):
        contenedor = ttk.Frame(self, padding=30)
        contenedor.pack(expand=True, fill="both")

        ttk.Label(
            contenedor,
            text="AGENDA 2.0",
            font=("Arial", 22, "bold")
        ).pack(pady=(10, 5))

        ttk.Label(
            contenedor,
            text="Ingresá a tu cuenta",
            font=("Arial", 11)
        ).pack(pady=(0, 25))

        ttk.Label(
            contenedor,
            text="Correo electrónico"
        ).pack(anchor="w")

        self.email_var = tk.StringVar()

        ttk.Entry(
            contenedor,
            textvariable=self.email_var,
            width=35
        ).pack(fill="x", pady=(5, 15))

        ttk.Label(
            contenedor,
            text="Contraseña"
        ).pack(anchor="w")

        self.password_var = tk.StringVar()

        ttk.Entry(
            contenedor,
            textvariable=self.password_var,
            show="*",
            width=35
        ).pack(fill="x", pady=(5, 20))

        ttk.Button(
            contenedor,
            text="Iniciar sesión",
            command=self._iniciar_sesion
        ).pack(fill="x", pady=5)

        ttk.Button(
            contenedor,
            text="Crear cuenta",
            command=self._registrar_usuario
        ).pack(fill="x", pady=5)

    def _iniciar_sesion(self):
        email = self.email_var.get().strip()
        password = self.password_var.get()

        try:
            respuesta = self.auth_service.iniciar_sesion(
                email, password
            )

            self.usuario = respuesta.user
            self.destroy()

        except Exception as exc:
            print("ERROR AL INICIAR SESIÓN:", repr(exc))
            messagebox.showerror(
                "Error de inicio de sesión",
                "No se pudo iniciar sesión. Verificá tus datos "
                "o la conexión e intentá nuevamente."
            )

    def _registrar_usuario(self):
        email = self.email_var.get().strip()
        password = self.password_var.get()

        try:
            respuesta = self.auth_service.registrar_usuario(
                email, password
            )

            if respuesta.session is None:
                messagebox.showinfo(
                    "Registro exitoso",
                    "Cuenta creada. Revisá tu correo para "
                    "confirmar la dirección antes de iniciar sesión."
                )
            else:
                messagebox.showinfo(
                    "Registro exitoso",
                    "Tu cuenta fue creada correctamente."
                )

        except Exception as exc:
            print("ERROR AL REGISTRAR USUARIO:", repr(exc))
            messagebox.showerror(
                "Error de registro",
                "No se pudo crear la cuenta. Verificá el correo, "
                "la contraseña y la conexión."
            )

    def _cerrar_ventana(self):
        self.usuario = None
        self.destroy()