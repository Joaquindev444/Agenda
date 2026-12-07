import sys
from pathlib import Path

# Permitir importar el paquete desde src.
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from gestor_fechas.infrastructure.supabase_client import SupabaseClient

def main():
	try:
		print("Conectando con Supabase...")

		supabase = SupabaseClient().obtener_cliente()

		# Consultar la tabla turnos.
		respuesta = (
			supabase
			.table("turnos")
			.select("id")
			.limit(1)
			.execute()
		)

		print("¡Conexión correcta con Supabase!")
		print("Consulta ejecutada correctamente.")
		print(f"Registros recibidos: {len(respuesta.data)}")

	except Exception as error:
		print("Error al conectar con Supabase:")
		print(error)
  
if __name__ == "__main__":
	main()