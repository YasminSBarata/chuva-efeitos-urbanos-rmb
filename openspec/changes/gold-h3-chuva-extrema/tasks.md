> Tasks com 🗳️ dependem de decisão da equipe: o agente escreve a proposta no registro de decisões, marca como "aguardando equipe" e segue com o valor provisório de `config.py`. Hipótese operacional sempre **antes** de executar e resultado **depois**. No Windows, rodar com `PYTHONUTF8=1`.

## 1. Preparação

- [ ] 1.1 Adicionar a `config.py`: `FAIXAS_PERCENTIS = (25, 75, 90)`, `H3_ANO_CORTE = 2017` (com comentário 🗳️ pendente) e `INMET_MIN_BASE = None` (sem mínimo até a equipe decidir). Verificação: `python -c "from src.pipeline import config; print(config.H3_ANO_CORTE)"`.
- [ ] 1.2 🗳️ Escrever no registro de decisões as linhas com Resultado em branco: método do percentil e limite estrito (D2), percentis do INMET só com meses válidos (D3), corte 2016/2017 (D4, aguardando equipe). Verificação: as três linhas estão no registro.

## 2. Faixas

- [ ] 2.1 Criar `src/pipeline/gold/faixas.py` com uma função que recebe chuva por unidade × mês e devolve `p25`, `p75`, `p90`, `n_base` e `chuva_faixa`, aceitando filtro de validade (D1, D2, D3). Verificação: task 2.2.
- [ ] 2.2 Criar `tests/test_gold_faixas.py` (dados sintéticos, sem ler `data/`): 17 valores conhecidos dão as faixas esperadas, valor igual ao P90 não é extremo, mês inválido fica com faixa nula e fora do cálculo, `n_base` correto. Verificação: `python -m pytest tests/` passa.

## 3. Tabelas da H3

- [ ] 3.1 Criar `src/pipeline/gold/h3.py` com `main()`: lê `chirps_mensal` e `inmet_mensal` (erro claro se faltar), gera `data/gold/chuva_faixas.parquet` e `data/gold/inmet_faixas.parquet` com `periodo`. Verificação: 1.632 e 408 linhas, chaves únicas, nenhuma faixa nula no CHIRPS, faixa nula só onde `mes_valido = False` no INMET.
- [ ] 3.2 Validação da distribuição (spec `gold-chuva-faixas`): relatório de meses por faixa por unidade e erro se algum mês do calendário com 17 valores não tiver extremo. Verificação: o relatório impresso mostra ≈ 10% de extremos por município.
- [ ] 3.3 Gerar `data/gold/h3_resumo.parquet` (D5): fonte × unidade × período com `meses_avaliados`, `meses_extremo`, `prop_extremo` e `meses_invalidos` (INMET), mais a linha `RMB`. Verificação: na A202, válidos + inválidos = meses do período; na RMB, a soma bate com os 8 municípios.
- [ ] 3.4 Criar `src/pipeline/gold/__main__.py` no padrão da silver (`python -m src.pipeline.gold [h3]`). Verificação: rodar duas vezes e conferir que os três Parquet têm o mesmo hash.
- [ ] 3.5 Preencher Resultado e Decisão das linhas da task 1.2 e do nº 13 (contagem real de extremos), sem comentar o resultado da H3 em si. Verificação: linhas completas no registro.

## 4. Documentação

- [ ] 4.1 Criar `docs/dicionario_gold.md` com as três tabelas (coluna, tipo, unidade, descrição, origem, grão) e o mapa H3 → tabela, com a análise seguinte e as limitações (D6). Verificação: toda coluna dos três Parquet aparece no dicionário (comparar com `df.columns`).
- [ ] 4.2 Atualizar o README (status da gold e como rodar `python -m src.pipeline.gold`) e `docs/guia_do_projeto.md` (fase 5: faixas e H3 feitas; H1, H2, notebook e apresentação pendentes). Verificação: seguir só o README leva ao comando certo.

## 5. Verificação final

- [ ] 5.1 `python -m pytest tests/` e `openspec validate gold-h3-chuva-extrema --strict` passam.
- [ ] 5.2 Conferir com `docs/enunciado.md` (seção Pipeline, linha Gold, e "sem executá-la") e relatar: o que está de acordo, citando o trecho; o que falta (pendências 🗳️: corte, mínimo da A202, aprovação da versão revisada; notebook; apresentação).
