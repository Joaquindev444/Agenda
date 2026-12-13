from gestor_fechas.infrastructure.supabase_client import SupabaseClient
from gestor_fechas.infrastructure.supabase_turno_repository import SupabaseTurnoRepository
from gestor_fechas.services.auth_service import AuthService
from gestor_fechas.services.agenda_service import AgendaService

class AppFactory:
	def __init__(self):
		self.supabase = SupabaseClient().obtener_cliente()
		self.auth_service = AuthService(self.supabase)
		self.turno_repository = SupabaseTurnoRepository(self.supabase)
		self.agenda_service = AgendaService(self.turno_repository)