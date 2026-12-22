from datetime import date

from gestor_fechas.core.models import Turno


class SupabaseTurnoRepository:
	"""Gestiona turnos y resuelve sus relaciones en Supabase."""

	_SELECT_TURNO = (
		"id, user_id, "
		"cliente:clientes!turnos_user_cliente_fkey(nombre,numero), "
		"tipo:tipos_trenzas!turnos_user_tipo_fkey(nombre), "
		"precio, hora, fecha"
	)

	def __init__(self, supabase_client):
		self.client = supabase_client

	def _obtener_usuario_id(self):
		session = self.client.auth.get_session()

		if session is None or session.user is None:
			raise PermissionError("No hay un usuario autenticado.")

		return session.user.id

	def _obtener_cliente_id(
		self, user_id: str, nombre: str, numero: str
	) -> str:
		respuesta = (
			self.client.table("clientes")
			.upsert(
				{
					"user_id": user_id,
					"nombre": nombre,
					"numero": numero,
				},
				on_conflict="user_id,nombre,numero",
			)
			.select("id")
			.single()
			.execute()
		)
		return respuesta.data["id"]

	def _obtener_tipo_trenzas_id(
		self, user_id: str, nombre: str
	) -> str:
		respuesta = (
			self.client.table("tipos_trenzas")
			.upsert(
				{
					"user_id": user_id,
					"nombre": nombre,
				},
				on_conflict="user_id,nombre",
			)
			.select("id")
			.single()
			.execute()
		)
		return respuesta.data["id"]

	def guardar(self, turno: Turno):
		user_id = self._obtener_usuario_id()
		cliente_id = self._obtener_cliente_id(
			user_id, turno.nombre, turno.numero
		)
		tipo_trenzas_id = self._obtener_tipo_trenzas_id(
			user_id, turno.tipo_trenzas
		)

		datos = {
			"id": turno.id,
			"user_id": user_id,
			"cliente_id": cliente_id,
			"tipo_trenzas_id": tipo_trenzas_id,
			"precio": turno.precio,
			"hora": turno.hora,
			"fecha": turno.fecha.isoformat(),
		}

		return self.client.table("turnos").insert(datos).execute()

	def obtener_por_fecha(self, fecha: date) -> list[Turno]:
		user_id = self._obtener_usuario_id()

		respuesta = (
			self.client.table("turnos")
			.select(self._SELECT_TURNO)
			.eq("user_id", user_id)
			.eq("fecha", fecha.isoformat())
			.order("hora")
			.execute()
		)

		return [
			self._convertir_turno(fila)
			for fila in respuesta.data
		]

	def obtener_todos(self) -> list[Turno]:
		user_id = self._obtener_usuario_id()

		respuesta = (
			self.client.table("turnos")
			.select(self._SELECT_TURNO)
			.eq("user_id", user_id)
			.order("fecha")
			.order("hora")
			.execute()
		)

		return [
			self._convertir_turno(fila)
			for fila in respuesta.data
		]

	def editar(self, turno: Turno) -> bool:
		user_id = self._obtener_usuario_id()
		cliente_id = self._obtener_cliente_id(
			user_id, turno.nombre, turno.numero
		)
		tipo_trenzas_id = self._obtener_tipo_trenzas_id(
			user_id, turno.tipo_trenzas
		)

		datos = {
			"cliente_id": cliente_id,
			"tipo_trenzas_id": tipo_trenzas_id,
			"precio": turno.precio,
			"hora": turno.hora,
			"fecha": turno.fecha.isoformat(),
		}

		respuesta = (
			self.client.table("turnos")
			.update(datos)
			.eq("id", turno.id)
			.eq("user_id", user_id)
			.execute()
		)

		return bool(respuesta.data)

	def eliminar(self, turno_id: str) -> bool:
		user_id = self._obtener_usuario_id()

		respuesta = (
			self.client.table("turnos")
			.delete()
			.eq("id", turno_id)
			.eq("user_id", user_id)
			.execute()
		)

		return bool(respuesta.data)

	def dias_programados_en_mes(
		self, anio: int, mes: int
	) -> set[int]:
		user_id = self._obtener_usuario_id()

		primer_dia = date(anio, mes, 1)

		if mes == 12:
			primer_dia_siguiente = date(anio + 1, 1, 1)
		else:
			primer_dia_siguiente = date(anio, mes + 1, 1)

		respuesta = (
			self.client.table("turnos")
			.select("fecha")
			.eq("user_id", user_id)
			.gte("fecha", primer_dia.isoformat())
			.lt("fecha", primer_dia_siguiente.isoformat())
			.execute()
		)

		return {
			date.fromisoformat(fila["fecha"]).day
			for fila in respuesta.data
		}

	@staticmethod
	def _convertir_turno(fila: dict) -> Turno:
		turno = Turno(
			nombre=fila["cliente"]["nombre"],
			numero=fila["cliente"]["numero"],
			tipo_trenzas=fila["tipo"]["nombre"],
			precio=float(fila["precio"]),
			hora=fila["hora"],
			fecha=date.fromisoformat(fila["fecha"]),
		)

		turno.id = fila["id"]
		return turno
