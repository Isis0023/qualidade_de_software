from datetime import datetime, timezone

import pytest
from unittest.mock import Mock

from src.domain.models import Consulta
from src.use_cases.booking import BookingUseCase


class TestBookingUseCase:
    def setup_method(self):
        self.mock_repo = Mock()
        self.booking_use_case = BookingUseCase(self.mock_repo)
        self.utc = timezone.utc

    def test_agendar_consulta_sucesso(self):
        data_hora = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)

        self.mock_repo.listar_consultas_medico.return_value = []
        self.mock_repo.salvar.return_value = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        resultado = self.booking_use_case.agendar_consulta(
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30
        )

        assert resultado.id == 1
        assert resultado.paciente_id == 1
        assert resultado.medico_id == 1
        assert resultado.status == "agendada"
        self.mock_repo.salvar.assert_called_once()

    def test_agendar_consulta_falha_choque_horario_medico(self):
        data_consulta_existente = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)
        data_nova_consulta = datetime(2026, 6, 20, 10, 15, 0, tzinfo=self.utc)

        consulta_existente = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_consulta_existente,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.listar_consultas_medico.return_value = [consulta_existente]

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.agendar_consulta(
                paciente_id=2,
                medico_id=1,
                data_hora=data_nova_consulta,
                duracao_minutos=30
            )

        assert "Conflito de horário" in str(exc_info.value)
        self.mock_repo.salvar.assert_not_called()

    def test_agendar_consulta_choque_exato_mesmo_horario(self):
        data_hora = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)

        consulta_existente = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.listar_consultas_medico.return_value = [consulta_existente]

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.agendar_consulta(
                paciente_id=2,
                medico_id=1,
                data_hora=data_hora,
                duracao_minutos=30
            )

        assert "Conflito de horário" in str(exc_info.value)

    def test_cancelar_consulta_sucesso(self):
        data_hora = datetime(2026, 6, 22, 10, 0, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta
        self.mock_repo.salvar.return_value = consulta

        momento_atual = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)
        resultado = self.booking_use_case.cancelar_consulta(
            consulta_id=1,
            momento_atual=momento_atual
        )

        assert resultado.status == "cancelada"
        self.mock_repo.salvar.assert_called_once()

    def test_cancelar_consulta_falha_menos_24_horas(self):
        data_hora = datetime(2026, 6, 21, 12, 0, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta

        momento_atual = datetime(2026, 6, 21, 10, 0, 0, tzinfo=self.utc)

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.cancelar_consulta(
                consulta_id=1,
                momento_atual=momento_atual
            )

        assert "Cancelamento não permitido" in str(exc_info.value)
        assert "antecedência" in str(exc_info.value)
        self.mock_repo.salvar.assert_not_called()

    def test_cancelar_consulta_permitido_mais_de_24_horas(self):
        data_hora = datetime(2026, 6, 21, 10, 1, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta
        self.mock_repo.salvar.return_value = consulta

        momento_atual = datetime(2026, 6, 19, 10, 0, 0, tzinfo=self.utc)

        resultado = self.booking_use_case.cancelar_consulta(
            consulta_id=1,
            momento_atual=momento_atual
        )

        assert resultado.status == "cancelada"
        self.mock_repo.salvar.assert_called_once()

    def test_cancelar_consulta_falha_exatamente_24_horas(self):
        data_hora = datetime(2026, 6, 21, 10, 0, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta

        momento_atual = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.cancelar_consulta(
                consulta_id=1,
                momento_atual=momento_atual
            )

        assert "Cancelamento não permitido" in str(exc_info.value)
        assert "horas" in str(exc_info.value)

    def test_cancelar_consulta_consulta_nao_encontrada(self):
        self.mock_repo.buscar_por_id.return_value = None

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.cancelar_consulta(
                consulta_id=999,
                momento_atual=datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)
            )

        assert "não encontrada" in str(exc_info.value)

    def test_cancelar_consulta_ja_cancelada(self):
        data_hora = datetime(2026, 6, 22, 10, 0, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="cancelada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta

        momento_atual = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.cancelar_consulta(
                consulta_id=1,
                momento_atual=momento_atual
            )

        assert "já está cancelada" in str(exc_info.value)

    def test_cancelar_consulta_usa_momento_atual_default(self):
        data_hora = datetime(2026, 6, 21, 10, 0, 0, tzinfo=self.utc)

        consulta = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        self.mock_repo.buscar_por_id.return_value = consulta
        self.mock_repo.salvar.return_value = consulta

        resultado = self.booking_use_case.cancelar_consulta(
            consulta_id=1,
            momento_atual=None
        )

        assert resultado.status == "cancelada"
        self.mock_repo.salvar.assert_called_once()

    def test_agendar_consulta_falha_timezone_aware(self):
        data_hora_sem_timezone = datetime(2026, 6, 20, 10, 0, 0)

        self.mock_repo.listar_consultas_medico.return_value = []

        with pytest.raises(ValueError) as exc_info:
            self.booking_use_case.agendar_consulta(
                paciente_id=1,
                medico_id=1,
                data_hora=data_hora_sem_timezone,
                duracao_minutos=30
            )

        assert "timezone-aware" in str(exc_info.value)

    def test_agendar_consulta_ignora_canceladas_no_choque(self):
        data_hora = datetime(2026, 6, 20, 10, 0, 0, tzinfo=self.utc)

        consulta_cancelada = Consulta(
            id=1,
            paciente_id=1,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="cancelada"
        )

        self.mock_repo.listar_consultas_medico.return_value = [consulta_cancelada]
        self.mock_repo.salvar.return_value = Consulta(
            id=2,
            paciente_id=2,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30,
            status="agendada"
        )

        resultado = self.booking_use_case.agendar_consulta(
            paciente_id=2,
            medico_id=1,
            data_hora=data_hora,
            duracao_minutos=30
        )

        assert resultado.id == 2
        self.mock_repo.salvar.assert_called_once()