import sqlite3
import os
from pathlib import Path
from gestor_fechas.infrastructure.database import Database

class BackupManager:
	"""Mantiene una única copia de seguridad actualizada."""

	def __init__(self, database=None):
		self.database = database or Database()
		self.backup_dir = self.database.db_path.parent / "backups"
		self.ruta_backup = self.backup_dir / "agenda_backup.db"
		self.ruta_temporal = self.backup_dir / "agenda_backup.tmp"

	def crear_backup(self) -> Path:
		self.backup_dir.mkdir(parents=True, exist_ok=True)

		origen = self.database.conectar()
		destino = sqlite3.connect(self.ruta_temporal)

		try:
			origen.backup(destino)

		finally:
			destino.close()
			origen.close()

		os.replace(self.ruta_temporal, self.ruta_backup)

		return self.ruta_backup