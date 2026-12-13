class AuthService:
	"""Gestiona la autenticación de usuarios mediante Supabase."""

	def __init__(self, supabase_client):
		self.client = supabase_client

	def registrar_usuario(self, email, password):
		email = email.strip().lower()

		if not email or not password:
			raise ValueError("El email y la contraseña son obligatorios.")

		return self.client.auth.sign_up({
			"email": email,
			"password": password
		})

	def iniciar_sesion(self, email, password):
		email = email.strip().lower()

		if not email or not password:
			raise ValueError("El email y la contraseña son obligatorios.")

		return self.client.auth.sign_in_with_password({
			"email": email,
			"password": password
		})

	def cerrar_sesion(self):
		return self.client.auth.sign_out()

	def obtener_usuario_actual(self):
		session = self.client.auth.get_session()

		if session is None:
			return None

		return session.user