from getpass import getpass
from gestor_fechas.infrastructure.supabase_client import SupabaseClient
from gestor_fechas.services.auth_service import AuthService


def main():
	supabase = SupabaseClient().obtener_cliente()
	auth = AuthService(supabase)

	email = input("Email: ")
	password = getpass("Contraseña: ")

	try:
		respuesta = auth.iniciar_sesion(email, password)

		if respuesta.user:
			print("\n¡Inicio de sesión exitoso!")
			print("Usuario:", respuesta.user.email)
			print("ID:", respuesta.user.id)

	except Exception as error:
		print("\nError al iniciar sesión:", error)


if __name__ == "__main__":
	main()