import sqlite3
import shutil
from pathlib import Path

class Database:
	"""Gestiona la conexión, inicialización y recuperación de SQLite."""

	def __init__(self):
		self.db_path = Path(__file__).resolve().parents[2] / "agenda.db"
		self.backup_path = self.db_path.parent / "backups" / "agenda_backup.db"

	def conectar(self):
		return sqlite3.connect(self.db_path)

	def restaurar_backup(self) -> bool:
		"""Restaura el backup si la base de datos principal no existe."""

		if self.db_path.exists():
			return False

		if not self.backup_path.exists():
			return False

		shutil.copy2(self.backup_path, self.db_path)
		return True

	def inicializar(self):
		# Intentar recuperar la base de datos antes de inicializar.
		if not self.db_path.exists():
			self.restaurar_backup()

		conexion = self.conectar()

		try:
			cursor = conexion.cursor()

			cursor.execute("""
				CREATE TABLE IF NOT EXISTS turnos (
					id TEXT PRIMARY KEY,
					nombre TEXT NOT NULL,
					numero TEXT NOT NULL,
					tipo_trenzas TEXT NOT NULL,
					precio REAL NOT NULL,
					hora TEXT NOT NULL,
					fecha TEXT NOT NULL
				)
			""")

			conexion.commit()

		finally:
			conexion.close()