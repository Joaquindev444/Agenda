import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

# Buscar el archivo .env en la raíz del proyecto.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

class SupabaseClient:
	"""Gestiona la conexión con Supabase."""

	def __init__(self):
		url = os.getenv("SUPABASE_URL")
		key = os.getenv("SUPABASE_KEY")

		if not url or not key:
			raise ValueError(
				"No se encontraron las credenciales de Supabase."
			)

		self.client: Client = create_client(url, key)

	def obtener_cliente(self) -> Client:
		return self.client