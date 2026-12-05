from datetime import date, datetime
from gestor_fechas.core.models import Turno
from gestor_fechas.infrastructure.database import Database
from gestor_fechas.infrastructure.turno_repository import TurnoRepository

HORARIOS_DISPONIBLES = [
	f"{hora:02d}:00" for hora in range(8, 21)
]

class AgendaService:
	"""Gestiona las reglas y operaciones de la agenda."""

	def __init__(self):
		database = Database()
		database.inicializar()

		self.repository = TurnoRepository(database)

	def validar_hora(self, hora_texto: str) -> str:
		try:
			hora_obj = datetime.strptime(
				hora_texto.strip(), "%H:%M"
			)
			return hora_obj.strftime("%H:%M")

		except ValueError as exc:
			raise ValueError(
				"Formato de hora inválido. Usá HH:MM "
				"(ej: 08:30 o 15:00)."
			) from exc

	def agregar_turno(self, turno: Turno) -> None:
		self.repository.guardar(turno)

	def obtener_turnos_dia(self, fecha: date) -> list[Turno]:
		return self.repository.obtener_por_fecha(fecha)

	def obtener_todos_los_turnos(self) -> list[Turno]:
		return self.repository.obtener_todos()

	def editar_turno(self, turno: Turno) -> bool:
		return self.repository.editar(turno)

	def eliminar_turno(self, turno_id: str) -> bool:
		return self.repository.eliminar(turno_id)

	def dias_programados_en_mes(self, anio: int, mes: int) -> set[int]:
		return self.repository.dias_programados_en_mes(anio, mes)