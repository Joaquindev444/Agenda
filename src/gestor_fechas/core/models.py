from dataclasses import dataclass, field
from datetime import date
from uuid import uuid4

@dataclass
class Turno:
  nombre: str
  numero: str
  tipo_trenzas: str
  precio: float
  hora: str
  fecha: date
  id: str = field(default_factory=lambda: str(uuid4()))