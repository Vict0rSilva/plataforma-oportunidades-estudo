# Plataforma de oportunidades de estudo

Site que reúne cursos gratuitos, graduações (incluindo EAD gratuito), concursos, Enem e bolsas, mostrando se cada oportunidade está **aberta, próxima, em andamento ou finalizada**, sempre com link da fonte oficial.

## Princípios

- Status calculado por regra (`status.py`), nunca pela IA.
- Cada item guarda a fonte oficial, o trecho que comprova as datas e a data da última verificação.
- Sem data comprovada, o item fica `indefinido` e nunca aparece como aberto.
- Revisão humana de tudo antes de publicar.
- Só links de domínios oficiais; agregadores são apenas radar.
- Sem contas de usuário: o site só mostra informação.

## Escopo inicial

Pernambuco + EAD nacional. 5 abas: Superior, Superior gratuito EAD, Concursos, Cursos gratuitos, Enem e bolsas.

## Estrutura

| Arquivo | Função |
|---|---|
| `schema.sql` | Banco SQLite (fontes, oportunidades, verificações) |
| `init_db.py` | Cria o banco a partir do `schema.sql` |
| `status.py` | Regra de cálculo do status |
| `test_status.py` | Testes da regra |

## Como rodar

```bash
python init_db.py
pip install pytest
python -m pytest
```

## Regra de status

| Situação | Status |
|---|---|
| Sem comprovante, sem verificação ou sem datas | `indefinido` |
| Antes do início das inscrições | `proximo` |
| Dentro do período de inscrição | `aberto` |
| Inscrições encerradas e processo/curso em curso | `em_andamento` |
| Tudo encerrado | `finalizado` |

## Restrições

Custo R$ 0, 2 a 3 horas por semana, respeitando termos de uso dos sites, direitos autorais e LGPD.
