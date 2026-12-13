from gestor_fechas.infrastructure.supabase_client import SupabaseClient
from gestor_fechas.services.auth_service import AuthService

def main():
	supabase = SupabaseClient().obtener_cliente()

	auth = AuthService(supabase)

	print("Servicio de autenticación inicializado.")

	usuario = auth.obtener_usuario_actual()

	if usuario:
		print("Usuario autenticado:", usuario.email)
	else:
		print("No hay ninguna sesión iniciada.")


if __name__ == "__main__":
	main()