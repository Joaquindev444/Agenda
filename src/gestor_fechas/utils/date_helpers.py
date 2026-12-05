import calendar
from datetime import datetime

MESES = [
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
]

DIAS_SEMANA = [
    "Lunes",
    "Martes",
    "Miércoles",
    "Jueves",
    "Viernes",
    "Sábado",
    "Domingo",
]


def obtener_anios_dinamicos(cantidad: int = 10) -> list[int]:
  """Genera una lista de años desde el año actual hasta 'cantidad' años adelante."""
  anio_actual = datetime.now().year
  return list(range(anio_actual, anio_actual + cantidad))


def obtener_matriz_mes(anio: int, mes: int) -> list[list[int]]:
  """Devuelve una matriz de semanas (Lunes a Domingo).
  Los días que no pertenecen al mes vienen como 0.
  """
  
  cal = calendar.Calendar(firstweekday=0)  # 0 = Lunes
  return cal.monthdayscalendar(anio, mes)
