from datetime import datetime, timedelta
from typing import Optional

from ..domain.models import Consulta
from ..domain.repository import ConsultaRepository


class BookingUseCase:
    def __init__(self, consulta_repo: ConsultaRepository):
        self._consulta_repo = consulta_repo

    def agendar_consulta(
        self,
        paciente_id: int,
        medico_id: int,
        data_hora: datetime,
        duracao_minutos: int = 30
    ) -> Consulta:
        if data_hora.tzinfo is None:
            raise ValueError(
                "data_hora must be timezone-aware (UTC recommended)"
            )

        data_fim = data_hora + timedelta(minutes=duracao_minutos)

        consultas_existentes = self._consulta_repo.listar_consultas_medico(
            medico_id,
            data_inicio=data_hora - timedelta(minutes=duracao_minutos),
            data_fim=data_fim + timedelta(minutes=duracao_minutos)
        )

        for consulta in consultas_existentes:
            if consulta.status == "cancelada":
                continue

            consulta_inicio = consulta.data_hora
            consulta_fim = (
                consulta.data_hora + timedelta(minutes=consulta.duracao_minutos)
            )

            if data_hora < consulta_fim and data_fim > consulta_inicio:
                raise ValueError(
                    f"Conflito de horário: médico já possui consulta agendada "
                    f"de {consulta_inicio.isoformat()} a {consulta_fim.isoformat()}"
                )

        nova_consulta = Consulta(
            paciente_id=paciente_id,
            medico_id=medico_id,
            data_hora=data_hora,
            duracao_minutos=duracao_minutos,
            status="agendada"
        )

        return self._consulta_repo.salvar(nova_consulta)

    def cancelar_consulta(
        self,
        consulta_id: int,
        momento_atual: Optional[datetime] = None
    ) -> Consulta:
        consulta = self._consulta_repo.buscar_por_id(consulta_id)

        if consulta is None:
            raise ValueError(f"Consulta com id {consulta_id} não encontrada")

        if consulta.status == "cancelada":
            raise ValueError("Consulta já está cancelada")

        if momento_atual is None:
            momento_atual = datetime.now(tz=consulta.data_hora.tzinfo)

        diferenca = consulta.data_hora - momento_atual

        if diferenca <= timedelta(hours=24):
            raise ValueError(
                f"Cancelamento não permitido: restam apenas "
                f"{diferenca.total_seconds() / 3600:.2f} horas "
                f"(é necessário ter mais de 24 horas de antecedência)"
            )

        consulta.status = "cancelada"

        consulta_atualizada = Consulta(
            id=consulta.id,
            paciente_id=consulta.paciente_id,
            medico_id=consulta.medico_id,
            data_hora=consulta.data_hora,
            duracao_minutos=consulta.duracao_minutos,
            status=consulta.status
        )

        return self._consulta_repo.salvar(consulta_atualizada)