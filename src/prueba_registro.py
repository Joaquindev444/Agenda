from getpass import getpass
from gestor_fechas.infrastructure.supabase_client import SupabaseClient
from gestor_fechas.services.auth_service import AuthService

def main():
	supabase = SupabaseClient().obtener_cliente()
	auth = AuthService(supabase)

	email = input("Email: ")
	password = getpass("Contraseña: ")

	try:
		respuesta = auth.registrar_usuario(email, password)

		if respuesta.user:
			print("\n¡Cuenta creada correctamente!")

			if respuesta.session:
				print("Sesión iniciada.")
			else:
				print("Revisá tu correo para confirmar la cuenta.")

	except Exception as error:
		print("\nError al registrar:", error)

if __name__ == "__main__":
	main()