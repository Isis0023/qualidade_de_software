from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class Paciente(BaseModel):
    id: Optional[int] = None
    nome: str
    email: str
    telefone: str


class Medico(BaseModel):
    id: Optional[int] = None
    nome: str
    crm: str
    especialidade: str


class Consulta(BaseModel):
    id: Optional[int] = None
    paciente_id: int
    medico_id: int
    data_hora: datetime
    duracao_minutos: int = Field(default=30, gt=0)
    status: str = Field(default="agendada")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "paciente_id": 1,
                "medico_id": 1,
                "data_hora": "2024-01-15T10:00:00Z",
                "duracao_minutos": 30,
                "status": "agendada"
            }
        }
    )