from .models import Paciente, Medico, Consulta
from .repository import ConsultaRepository
from . import models
from . import repository

__all__ = [
    "Paciente", "Medico", "Consulta", "ConsultaRepository", "models", "repository"
]