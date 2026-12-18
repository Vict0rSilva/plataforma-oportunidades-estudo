"""Lista as oportunidades do banco com o status calculado pela regra.

Uso: python listar.py
     python listar.py outro_banco.db
"""

import sqlite3
import sys
from datetime import date
from pathlib import Path

from status import Oportunidade, calcular_status

BANCO_PADRAO = Path(__file__).parent / "oportunidades.db"


def data(valor):
    return date.fromisoformat(valor) if valor else None


def main():
    banco = Path(sys.argv[1]) if len(sys.argv) > 1 else BANCO_PADRAO
    con = sqlite3.connect(banco)
    linhas = con.execute(
        """SELECT titulo, aba, inscricao_inicio, inscricao_fim, atividade_fim,
                  trecho_comprovante, data_verificacao, publicado
           FROM oportunidades ORDER BY inscricao_inicio"""
    ).fetchall()

    print(f"{'STATUS':<13}{'PUB':<5}{'ABA':<24}TITULO")
    for t, aba, ii, fi, af, trecho, ver, pub in linhas:
        op = Oportunidade(data(ii), data(fi), data(af), trecho, data(ver))
        print(f"{calcular_status(op):<13}{'sim' if pub else 'não':<5}{aba:<24}{t}")
    print(f"\nTotal: {len(linhas)}")


if __name__ == "__main__":
    main()
