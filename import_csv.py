"""Importa oportunidades de um CSV para o banco SQLite.

Uso: python import_csv.py oportunidades_modelo.csv
     python import_csv.py meu_arquivo.csv outro_banco.db

Linhas com erro são puladas e mostradas; as válidas são gravadas.
Aceita CSV separado por vírgula ou ponto e vírgula (padrão do Excel no Brasil).
"""

import csv
import sqlite3
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

PASTA = Path(__file__).parent
SCHEMA = PASTA / "schema.sql"
BANCO_PADRAO = PASTA / "oportunidades.db"

ABAS = {"superior", "superior_gratuito_ead", "concursos", "cursos_gratuitos", "enem_bolsas"}
MODALIDADES = {"presencial", "ead", "hibrido"}
TIPOS_FONTE = {"oficial", "radar"}
CAMPOS_DATA = ["inscricao_inicio", "inscricao_fim", "atividade_fim", "data_verificacao"]
OBRIGATORIOS = ["titulo", "aba", "link_oficial", "fonte_nome", "fonte_dominio", "fonte_tipo"]


def ler_linhas(caminho):
    texto = Path(caminho).read_text(encoding="utf-8-sig")
    primeira = texto.splitlines()[0] if texto.strip() else ""
    delimitador = ";" if primeira.count(";") > primeira.count(",") else ","
    leitor = csv.DictReader(texto.splitlines(), delimiter=delimitador)
    return [{(k or "").strip(): (v or "").strip() for k, v in linha.items()} for linha in leitor]


def sim_nao(valor, padrao):
    v = valor.lower()
    if v in ("1", "sim", "s", "true"):
        return 1
    if v in ("0", "nao", "não", "n", "false"):
        return 0
    return padrao


def validar(l):
    erros = []
    for campo in OBRIGATORIOS:
        if not l.get(campo):
            erros.append(f"falta '{campo}'")
    if erros:
        return erros

    if l["aba"] not in ABAS:
        erros.append(f"aba inválida: {l['aba']}")
    if l.get("modalidade") and l["modalidade"] not in MODALIDADES:
        erros.append(f"modalidade inválida: {l['modalidade']}")
    if l["fonte_tipo"] not in TIPOS_FONTE:
        erros.append(f"fonte_tipo inválido: {l['fonte_tipo']}")

    for campo in CAMPOS_DATA:
        if l.get(campo):
            try:
                date.fromisoformat(l[campo])
            except ValueError:
                erros.append(f"{campo} deve ser AAAA-MM-DD: {l[campo]}")

    url = urlparse(l["link_oficial"])
    host = url.hostname or ""
    dominio = l["fonte_dominio"].lower()
    if url.scheme != "https":
        erros.append("link_oficial deve começar com https://")
    if not (host == dominio or host.endswith("." + dominio)):
        erros.append(f"link não pertence ao domínio da fonte ({dominio})")

    if sim_nao(l.get("publicado", ""), 0) == 1:
        if l["fonte_tipo"] != "oficial":
            erros.append("publicado exige fonte oficial (agregador é só radar)")
        if not l.get("trecho_comprovante"):
            erros.append("publicado exige trecho_comprovante")
        if not l.get("data_verificacao"):
            erros.append("publicado exige data_verificacao")
    return erros


def main():
    if len(sys.argv) < 2:
        print("Uso: python import_csv.py arquivo.csv [banco.db]")
        sys.exit(1)

    banco = Path(sys.argv[2]) if len(sys.argv) > 2 else BANCO_PADRAO
    linhas = ler_linhas(sys.argv[1])
    inseridas = puladas = 0

    with sqlite3.connect(banco) as con:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        for n, l in enumerate(linhas, start=2):  # linha 1 é o cabeçalho
            erros = validar(l)
            if erros:
                print(f"Linha {n} pulada: " + "; ".join(erros))
                puladas += 1
                continue

            con.execute(
                "INSERT OR IGNORE INTO fontes (nome, dominio, tipo) VALUES (?, ?, ?)",
                (l["fonte_nome"], l["fonte_dominio"].lower(), l["fonte_tipo"]),
            )
            fonte_id = con.execute(
                "SELECT id FROM fontes WHERE dominio = ?", (l["fonte_dominio"].lower(),)
            ).fetchone()[0]

            ja_existe = con.execute(
                "SELECT 1 FROM oportunidades WHERE titulo = ? AND link_oficial = ?",
                (l["titulo"], l["link_oficial"]),
            ).fetchone()
            if ja_existe:
                print(f"Linha {n} pulada: já cadastrada ({l['titulo']})")
                puladas += 1
                continue

            con.execute(
                """INSERT INTO oportunidades
                (titulo, aba, instituicao, estado, modalidade, gratuito,
                 inscricao_inicio, inscricao_fim, atividade_fim, link_oficial,
                 fonte_id, trecho_comprovante, data_verificacao, publicado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    l["titulo"], l["aba"], l.get("instituicao") or None,
                    (l.get("estado") or "").upper() or None,
                    l.get("modalidade") or None, sim_nao(l.get("gratuito", ""), 1),
                    l.get("inscricao_inicio") or None, l.get("inscricao_fim") or None,
                    l.get("atividade_fim") or None, l["link_oficial"], fonte_id,
                    l.get("trecho_comprovante") or None,
                    l.get("data_verificacao") or None,
                    sim_nao(l.get("publicado", ""), 0),
                ),
            )
            inseridas += 1

    print(f"Concluído: {inseridas} inseridas, {puladas} puladas. Banco: {banco}")


if __name__ == "__main__":
    main()
