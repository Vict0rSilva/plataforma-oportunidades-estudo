-- Banco SQLite da plataforma de oportunidades de estudo.
-- Datas em texto ISO (AAAA-MM-DD). O status NÃO é gravado: é calculado por regra.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS fontes (
    id          INTEGER PRIMARY KEY,
    nome        TEXT NOT NULL,              -- ex.: Inep, UFPE, IFPE
    dominio     TEXT NOT NULL UNIQUE,       -- ex.: gov.br (só domínios oficiais)
    tipo        TEXT NOT NULL CHECK (tipo IN ('oficial', 'radar'))
);

CREATE TABLE IF NOT EXISTS oportunidades (
    id                 INTEGER PRIMARY KEY,
    titulo             TEXT NOT NULL,
    aba                TEXT NOT NULL CHECK (aba IN (
                           'superior', 'superior_gratuito_ead', 'concursos',
                           'cursos_gratuitos', 'enem_bolsas')),
    instituicao        TEXT,
    estado             TEXT,                -- UF, ex.: PE
    modalidade         TEXT CHECK (modalidade IN ('presencial', 'ead', 'hibrido')),
    gratuito           INTEGER NOT NULL DEFAULT 1 CHECK (gratuito IN (0, 1)),
    inscricao_inicio   TEXT,
    inscricao_fim      TEXT,
    atividade_fim      TEXT,
    link_oficial       TEXT NOT NULL,
    fonte_id           INTEGER NOT NULL REFERENCES fontes(id),
    trecho_comprovante TEXT,                -- trecho do edital que prova as datas
    data_verificacao   TEXT,                -- última checagem humana
    publicado          INTEGER NOT NULL DEFAULT 0 CHECK (publicado IN (0, 1)),
    -- Só pode ser publicado com link, comprovante e verificação.
    CHECK (publicado = 0 OR (
        link_oficial <> '' AND trecho_comprovante IS NOT NULL
        AND data_verificacao IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS verificacoes (
    id              INTEGER PRIMARY KEY,
    oportunidade_id INTEGER NOT NULL REFERENCES oportunidades(id) ON DELETE CASCADE,
    data            TEXT NOT NULL,
    revisor         TEXT NOT NULL,
    resultado       TEXT NOT NULL CHECK (resultado IN ('ok', 'corrigido', 'link_quebrado')),
    observacao      TEXT
);

CREATE INDEX IF NOT EXISTS idx_oport_aba ON oportunidades(aba);
CREATE INDEX IF NOT EXISTS idx_oport_estado ON oportunidades(estado);
