from gestor_fechas.app_factory import AppFactory

def main():
	app = AppFactory()

	print("Servicios inicializados correctamente.")

	usuario = app.auth_service.obtener_usuario_actual()

	if usuario is None:
		print("No hay una sesión autenticada.")
		return

	print("Usuario autenticado:", usuario.email)

	turnos = app.agenda_service.obtener_todos_los_turnos()

	print("Cantidad de turnos:", len(turnos))

	for turno in turnos:
		print(turno.nombre, turno.fecha, turno.hora)

if __name__ == "__main__":
	main()