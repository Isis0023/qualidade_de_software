# Qualidade de Software - MedAgenda

Sistema de gerenciamento de consultas clínicas desenvolvido seguindo os princípios de **Clean Architecture** e foco em **alta testabilidade**.

## Arquitetura

O projeto é estruturado em camadas desacopladas:

- **Domain** (`src/domain/`): Entidades e interfaces de repositório
- **Use Cases** (`src/use_cases/`): Regras de negócio e aplicação

## Regras de Negócio Críticas

### Bloqueio de Choque de Horários
Um médico não pode ter dois agendamentos no mesmo horário. A validação verifica sobreposição de intervalos de tempo.

### Janela de Cancelamento
O cancelamento só é permitido se faltar **mais de 24 horas** para o horário agendado. Utilizamos fusos horários UTC para evitar bugs de timezone.

## Instalação

```bash
pip install -r requirements.txt
```

## Testes

```bash
pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

## CI/CD

Pipeline configurada em `.github/workflows/ci.yml` com:
- Python 3.11
- Executão de testes com pytest-cov (95% cobertura)
- Linter flake8 para validação de sintaxe PEP 8