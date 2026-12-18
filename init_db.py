"""Cria o banco oportunidades.db a partir do schema.sql.

Uso: python init_db.py
"""

import sqlite3
from pathlib import Path

PASTA = Path(__file__).parent
BANCO = PASTA / "oportunidades.db"
SCHEMA = PASTA / "schema.sql"


def main():
    with sqlite3.connect(BANCO) as con:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
    print(f"Banco criado em: {BANCO}")


if __name__ == "__main__":
    main()
