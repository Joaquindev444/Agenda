import os
import sys
import sqlite3
import shutil
from pathlib import Path


class Database:
	"""Gestiona la conexión, inicialización y recuperación de SQLite."""

	def __init__(self):
		# Carpeta permanente de datos del usuario en Windows.
		local_app_data = Path(
			os.environ.get(
				"LOCALAPPDATA",
				Path.home() / "AppData" / "Local"
			)
		)

		self.data_dir = local_app_data / "Agenda"
		self.db_path = self.data_dir / "agenda.db"

		self.backup_dir = self.data_dir / "backups"
		self.backup_path = self.backup_dir / "agenda_backup.db"

		self._migrar_datos_anteriores()

	def _migrar_datos_anteriores(self):
		"""Copia la base de datos anterior a la nueva ubicación."""

		# Solo buscar la ubicación anterior cuando se ejecuta
		# directamente desde el código fuente.
		if getattr(sys, "frozen", False):
			return

		ruta_anterior = Path(__file__).resolve().parents[2]
		db_anterior = ruta_anterior / "agenda.db"
		backup_anterior = (
			ruta_anterior / "backups" / "agenda_backup.db"
		)

		self.data_dir.mkdir(parents=True, exist_ok=True)
		self.backup_dir.mkdir(parents=True, exist_ok=True)

		if not self.db_path.exists() and db_anterior.exists():
			shutil.copy2(db_anterior, self.db_path)

		if not self.backup_path.exists() and backup_anterior.exists():
			shutil.copy2(backup_anterior, self.backup_path)

	def conectar(self):
		self.data_dir.mkdir(parents=True, exist_ok=True)
		return sqlite3.connect(self.db_path)

	def restaurar_backup(self) -> bool:
		"""Restaura el backup si la base de datos principal no existe."""

		if self.db_path.exists():
			return False

		if not self.backup_path.exists():
			return False

		self.data_dir.mkdir(parents=True, exist_ok=True)
		shutil.copy2(self.backup_path, self.db_path)

		return True

	def inicializar(self):
		"""Inicializa la base de datos y recupera el backup si es necesario."""

		self.data_dir.mkdir(parents=True, exist_ok=True)
		self.backup_dir.mkdir(parents=True, exist_ok=True)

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
