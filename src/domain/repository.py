from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from .models import Consulta


class ConsultaRepository(ABC):
    @abstractmethod
    def salvar(self, consulta: Consulta) -> Consulta:
        pass

    @abstractmethod
    def buscar_por_id(
        self, consulta_id: int
    ) -> Optional[Consulta]:
        pass

    @abstractmethod
    def listar_consultas_medico(
        self, medico_id: int, data_inicio: datetime, data_fim: datetime
    ) -> List[Consulta]:
        pass

    @abstractmethod
    def remover(self, consulta_id: int) -> bool:
        pass