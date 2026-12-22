import unittest
from datetime import date
from types import SimpleNamespace

from gestor_fechas.core.models import Turno
from gestor_fechas.infrastructure.supabase_turno_repository import (
	SupabaseTurnoRepository,
)


class FakeResponse:
	def __init__(self, data):
		self.data = data


class FakeQuery:
	def __init__(self, client, table):
		self.client = client
		self.table = table
		self.action = None
		self.payload = None

	def upsert(self, payload, on_conflict):
		self.action = "upsert"
		self.payload = payload
		self.client.upserts.append((self.table, payload, on_conflict))
		return self

	def insert(self, payload):
		self.action = "insert"
		self.payload = payload
		return self

	def select(self, fields):
		self.action = self.action or "select"
		self.fields = fields
		return self

	def single(self):
		return self

	def eq(self, column, value):
		return self

	def order(self, column):
		return self

	def execute(self):
		if self.action == "upsert":
			return FakeResponse({"id": self.client.ids[self.table]})
		if self.action == "insert":
			self.client.inserted_turnos.append(self.payload)
			return FakeResponse([self.payload])
		if self.table == "turnos":
			return FakeResponse(self.client.turnos)
		return FakeResponse([])


class FakeSupabase:
	def __init__(self):
		self.auth = SimpleNamespace(
			get_session=lambda: SimpleNamespace(
				user=SimpleNamespace(id="user-1")
			)
		)
		self.ids = {
			"clientes": "client-1",
			"tipos_trenzas": "type-1",
		}
		self.upserts = []
		self.inserted_turnos = []
		self.turnos = []

	def table(self, table):
		return FakeQuery(self, table)


class SupabaseTurnoRepositoryTests(unittest.TestCase):
	def setUp(self):
		self.client = FakeSupabase()
		self.repository = SupabaseTurnoRepository(self.client)

	def test_guardar_references_user_owned_client_and_braid_type(self):
		turno = Turno(
			nombre="Ana",
			numero="555123",
			tipo_trenzas="Box braids",
			precio=15000,
			hora="08:00",
			fecha=date(2026, 12, 22),
		)

		self.repository.guardar(turno)

		self.assertEqual(
			self.client.upserts,
			[
				(
					"clientes",
					{
						"user_id": "user-1",
						"nombre": "Ana",
						"numero": "555123",
					},
					"user_id,nombre,numero",
				),
				(
					"tipos_trenzas",
					{"user_id": "user-1", "nombre": "Box braids"},
					"user_id,nombre",
				),
			],
		)
		self.assertEqual(
			self.client.inserted_turnos[0],
			{
				"id": turno.id,
				"user_id": "user-1",
				"cliente_id": "client-1",
				"tipo_trenzas_id": "type-1",
				"precio": 15000,
				"hora": "08:00",
				"fecha": "2026-12-22",
			},
		)

	def test_read_turno_maps_joined_rows_to_existing_domain_model(self):
		self.client.turnos = [
			{
				"id": "turno-1",
				"cliente": {"nombre": "Ana", "numero": "555123"},
				"tipo": {"nombre": "Box braids"},
				"precio": "15000.00",
				"hora": "08:00",
				"fecha": "2026-12-22",
			}
		]

		turno = self.repository.obtener_todos()[0]

		self.assertEqual(turno.id, "turno-1")
		self.assertEqual(turno.nombre, "Ana")
		self.assertEqual(turno.numero, "555123")
		self.assertEqual(turno.tipo_trenzas, "Box braids")
		self.assertEqual(turno.fecha, date(2026, 12, 22))
		self.assertEqual(turno.precio, 15000)


if __name__ == "__main__":
	unittest.main()
