"""Compatibilidad para imports antiguos.

La implementación vigente de la agenda recibe el repositorio desde AppFactory.
"""

from gestor_fechas.services.agenda_service import AgendaService, HORARIOS_DISPONIBLES

__all__ = ["AgendaService", "HORARIOS_DISPONIBLES"]