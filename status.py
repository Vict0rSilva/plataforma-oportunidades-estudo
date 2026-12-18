"""Regra de status das oportunidades.

O status é calculado só por datas e por comprovação, nunca pela IA.

Status possíveis:
- proximo: inscrições ainda não começaram
- aberto: dentro do período de inscrição
- em_andamento: inscrições encerradas, mas o processo/curso ainda não terminou
- finalizado: tudo encerrado
- indefinido: sem data comprovada (nunca aparece como aberto)
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

PROXIMO = "proximo"
ABERTO = "aberto"
EM_ANDAMENTO = "em_andamento"
FINALIZADO = "finalizado"
INDEFINIDO = "indefinido"


@dataclass
class Oportunidade:
    inscricao_inicio: Optional[date] = None
    inscricao_fim: Optional[date] = None
    atividade_fim: Optional[date] = None  # fim do curso/processo, se houver
    trecho_comprovante: Optional[str] = None  # trecho do edital com as datas
    data_verificacao: Optional[date] = None  # última checagem humana


def calcular_status(op: Oportunidade, hoje: Optional[date] = None) -> str:
    hoje = hoje or date.today()

    # Sem comprovação ou sem datas de inscrição: nunca marcar como aberto.
    if not (op.trecho_comprovante and op.data_verificacao):
        return INDEFINIDO
    if not (op.inscricao_inicio and op.inscricao_fim):
        return INDEFINIDO
    if op.inscricao_fim < op.inscricao_inicio:
        return INDEFINIDO

    if hoje < op.inscricao_inicio:
        return PROXIMO
    if hoje <= op.inscricao_fim:
        return ABERTO
    if op.atividade_fim and hoje <= op.atividade_fim:
        return EM_ANDAMENTO
    return FINALIZADO
