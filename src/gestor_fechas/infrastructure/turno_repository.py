from datetime import date
from gestor_fechas.core.models import Turno
from gestor_fechas.infrastructure.database import Database
from gestor_fechas.infrastructure.backup import BackupManager

class TurnoRepository:
	"""Gestiona las operaciones CRUD de los turnos en SQLite."""

	def __init__(self, database=None):
		self.database = database or Database()
		self.backup_manager = BackupManager(self.database)

	def guardar(self, turno: Turno):
		conexion = self.database.conectar()

		try:
			conexion.execute("""
				INSERT INTO turnos (
					id, nombre, numero, tipo_trenzas,
					precio, hora, fecha
				)
				VALUES (?, ?, ?, ?, ?, ?, ?)
			""", (
				turno.id,
				turno.nombre,
				turno.numero,
				turno.tipo_trenzas,
				turno.precio,
				turno.hora,
				turno.fecha.isoformat()
			))

			conexion.commit()
			self.backup_manager.crear_backup()

		finally:
			conexion.close()

	def obtener_por_fecha(self, fecha: date) -> list[Turno]:
		conexion = self.database.conectar()

		try:
			filas = conexion.execute("""
				SELECT id, nombre, numero, tipo_trenzas,
					precio, hora, fecha
				FROM turnos
				WHERE fecha = ?
				ORDER BY hora
			""", (fecha.isoformat(),)).fetchall()

			return [self._convertir_turno(fila) for fila in filas]

		finally:
			conexion.close()

	def obtener_todos(self) -> list[Turno]:
		conexion = self.database.conectar()

		try:
			filas = conexion.execute("""
				SELECT id, nombre, numero, tipo_trenzas,
					precio, hora, fecha
				FROM turnos
				ORDER BY fecha, hora
			""").fetchall()

			return [self._convertir_turno(fila) for fila in filas]

		finally:
			conexion.close()

	def editar(self, turno: Turno) -> bool:
		conexion = self.database.conectar()

		try:
			cursor = conexion.execute("""
				UPDATE turnos
				SET nombre = ?,
					numero = ?,
					tipo_trenzas = ?,
					precio = ?,
					hora = ?,
					fecha = ?
				WHERE id = ?
			""", (
				turno.nombre,
				turno.numero,
				turno.tipo_trenzas,
				turno.precio,
				turno.hora,
				turno.fecha.isoformat(),
				turno.id
			))

			conexion.commit()

			if cursor.rowcount > 0:
				self.backup_manager.crear_backup()

			return cursor.rowcount > 0

		finally:
			conexion.close()

	def eliminar(self, turno_id: str) -> bool:
		conexion = self.database.conectar()

		try:
			cursor = conexion.execute("""
				DELETE FROM turnos
				WHERE id = ?
			""", (turno_id,))

			conexion.commit()

			if cursor.rowcount > 0:
				self.backup_manager.crear_backup()

			return cursor.rowcount > 0

		finally:
			conexion.close()

	def dias_programados_en_mes(self, anio: int, mes: int) -> set[int]:
		conexion = self.database.conectar()

		try:
			filas = conexion.execute("""
				SELECT fecha
				FROM turnos
				WHERE strftime('%Y', fecha) = ?
				AND strftime('%m', fecha) = ?
			""", (
				str(anio),
				f"{mes:02d}"
			)).fetchall()

			return {
				date.fromisoformat(fila[0]).day
				for fila in filas
			}

		finally:
			conexion.close()

	@staticmethod
	def _convertir_turno(fila) -> Turno:
		turno = Turno(
			nombre=fila[1],
			numero=fila[2],
			tipo_trenzas=fila[3],
			precio=fila[4],
			hora=fila[5],
			fecha=date.fromisoformat(fila[6])
		)

		turno.id = fila[0]
		return turno