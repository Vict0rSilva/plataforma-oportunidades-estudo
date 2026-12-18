from datetime import date

from status import (
    ABERTO,
    EM_ANDAMENTO,
    FINALIZADO,
    INDEFINIDO,
    PROXIMO,
    Oportunidade,
    calcular_status,
)


def op(**kw):
    base = dict(
        inscricao_inicio=date(2027, 1, 10),
        inscricao_fim=date(2027, 1, 20),
        atividade_fim=date(2027, 6, 30),
        trecho_comprovante="Inscrições de 10 a 20/01/2027.",
        data_verificacao=date(2026, 12, 18),
    )
    base.update(kw)
    return Oportunidade(**base)


def test_proximo():
    assert calcular_status(op(), date(2027, 1, 9)) == PROXIMO


def test_aberto_nos_limites():
    assert calcular_status(op(), date(2027, 1, 10)) == ABERTO
    assert calcular_status(op(), date(2027, 1, 20)) == ABERTO


def test_em_andamento():
    assert calcular_status(op(), date(2027, 1, 21)) == EM_ANDAMENTO
    assert calcular_status(op(), date(2027, 6, 30)) == EM_ANDAMENTO


def test_finalizado():
    assert calcular_status(op(), date(2027, 7, 1)) == FINALIZADO


def test_finalizado_sem_data_de_fim():
    o = op(atividade_fim=None)
    assert calcular_status(o, date(2027, 1, 21)) == FINALIZADO


def test_sem_comprovante_nunca_aberto():
    o = op(trecho_comprovante=None)
    assert calcular_status(o, date(2027, 1, 15)) == INDEFINIDO


def test_sem_verificacao_nunca_aberto():
    o = op(data_verificacao=None)
    assert calcular_status(o, date(2027, 1, 15)) == INDEFINIDO


def test_sem_datas():
    o = op(inscricao_inicio=None, inscricao_fim=None)
    assert calcular_status(o, date(2027, 1, 15)) == INDEFINIDO


def test_datas_invertidas():
    o = op(inscricao_inicio=date(2027, 1, 20), inscricao_fim=date(2027, 1, 10))
    assert calcular_status(o, date(2027, 1, 15)) == INDEFINIDO
