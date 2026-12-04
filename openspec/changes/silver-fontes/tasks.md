> Ordem pensada para executar de cima para baixo. Tasks com 🗳️ dependem de decisão da equipe: o agente aplica a proposta do `design.md` como valor em `config.py`, registra no registro de decisões como "aguardando equipe" e segue.
> Regra do registro de decisões: a linha com a **hipótese operacional** é escrita **antes** de executar a ação; resultado e decisão, **depois**. Hipóteses erradas ficam.
> Ao fim de cada grupo, conferir com `docs/enunciado.md` e relatar o que está de acordo e o que falta.

## 1. Preparação

- [x] 1.1 Acrescentar a `src/pipeline/config.py` as constantes do change: `INMET_FRACAO_MINIMA = 0.9`, `COBRADE_HIDRO`, `SIH_IDENT_CONTAR`. Verificação: `python -c "from src.pipeline import config"` funciona.
- [x] 1.2 Escrever no registro de decisões as linhas das decisões da equipe de 2026-12-03 (população como publicada + 2023 interpolado, 90% no INMET), com justificativa e alternativas descartadas. Verificação: linhas presentes, com decisão e alternativas preenchidas.
- [x] 1.3 Criar `tests/test_silver.py` (sem rede) com os casos da D8: UTC → UTC−3 na virada de mês, mês válido do INMET, interpolação de 2023, classificação de CID do SIH. Verificação: os testes existem e falham por falta de implementação.

## 2. Silver da população

- [x] 2.1 Hipótese no registro antes de executar (ex.: "as três respostas do SIDRA trazem todos os municípios × anos e só 2023 precisa ser interpolado"). Verificação: linha com Resultado em branco.
- [x] 2.2 Implementar `src/pipeline/silver/populacao.py` (D7) com `validar()`. Verificação: `python -m src.pipeline.silver.populacao` gera 119 linhas e o teste de interpolação passa.
- [x] 2.3 Preencher o Resultado da 2.1. Verificação: linha completa.

## 3. Silver do INMET

- [x] 3.1 Hipótese no registro (formatos de cabeçalho/data por ano, fração de meses inválidos esperada). Verificação: linha com Resultado em branco.
- [x] 3.2 Implementar `src/pipeline/silver/inmet.py` (D6) com `validar()`. Verificação: 408 linhas em `data/silver/inmet_mensal.parquet` e os testes de UTC e mês válido passam.
- [x] 3.3 Preencher o Resultado da 3.1 (quantos meses inválidos por estação, nenhuma linha perdida por formato). Verificação: linha completa.

## 4. Silver do SINAN

- [x] 4.1 Conferir os códigos de `CLASSI_FIN` e `NDUPLIC_N` no dicionário do SINAN e escrever a hipótese no registro (filtros e proporção de casos com sintomas no ano anterior ao do arquivo). Verificação: linha com Resultado em branco.
- [x] 4.2 Implementar `src/pipeline/silver/sinan.py` (D3) com relatório de descartes por filtro e `validar()`. Verificação: 1.428 linhas em `data/silver/sinan_mensal.parquet`, nenhuma chave duplicada.
- [x] 4.3 Preencher o Resultado da 4.1 com as contagens de descarte. Verificação: linha completa.

## 5. Silver do SIH

- [x] 5.1 🗳️ Hipótese e proposta no registro: contar `IDENT == 1`, deduplicar por `N_AIH`, mês por `DT_INTER`; marcar "aguardando equipe". Verificação: linha presente.
- [x] 5.2 Implementar `src/pipeline/silver/sih.py` (D2, D4) com relatório (descartes, duplicatas, AIHs de 2024 vindas de arquivos de 2025) e `validar()`. Verificação: 1.428 linhas em `data/silver/sih_mensal.parquet`; teste de CID passa; tempo de execução anotado.
- [x] 5.3 Preencher o Resultado da 5.1 e da decisão nº 8 (uso da margem de 2025). Verificação: linhas completas.

## 6. Silver do Atlas

- [x] 6.1 Conferir o formato de `Cod_Cobrade`, `Status` e das datas no CSV (só valores distintos dessas colunas) e escrever a hipótese no registro (COBRADE hidrológico, todos os status, data do evento com fallback). Verificação: linha com Resultado em branco.
- [x] 6.2 Implementar `src/pipeline/silver/atlas.py` (D5) com `validar()`. Verificação: `data/silver/atlas_eventos.parquet` sem protocolo duplicado e só com os 7 municípios.
- [x] 6.3 Preencher o Resultado da 6.1 (eventos por tipo, quantos pré-2013, quantos com data de registro). Verificação: linha completa.

## 7. Comando único, documentação e verificação

- [x] 7.1 Criar `src/pipeline/silver/__main__.py` (chirps, inmet, sinan, sih, atlas, populacao). Verificação: `python -m src.pipeline.silver` termina com código 0 e gera os 6 Parquets; rodar duas vezes gera tabelas iguais (`DataFrame.equals`).
- [x] 7.2 README: "Como reexecutar → Silver" (comando, tempo, saídas) e status. Verificação: seguir só o README leva da bronze à silver.
- [x] 7.2b Valores atípicos (D8b): hipótese no registro (nº 22), `silver/qualidade.py`, colunas de marca em CHIRPS, INMET, SINAN e SIH, testes, resultado no registro. Verificação: nenhum valor muda, só colunas novas; testes passam.
- [x] 7.3 `python -m pytest tests/` e `openspec validate silver-fontes --strict` passam. Verificação: saída sem falhas.
- [x] 7.4 Conferir com `docs/enunciado.md` (Silver: "limpos, tipados, padronizados, chaves harmonizadas, validações de qualidade") e relatar o que está de acordo e o que falta (decisões 🗳️ abertas). Verificação: relatório entregue.
