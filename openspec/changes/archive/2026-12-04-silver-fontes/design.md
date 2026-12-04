## Context

- Bronze completa e reexecutável: CHIRPS (204 GeoTIFF), malha, INMET (34 CSVs de A201/A202), SINAN (17 `.dbc` anuais, nacionais), SIH (210 `.dbc` mensais do Pará, 2008-01 a 2025-06), Atlas (1 CSV nacional, `;`, latin-1, 70 colunas) e população (3 JSONs do SIDRA).
- Silver existente: só `src/pipeline/silver/chirps.py` → `data/silver/chirps_mensal.parquet` (1.428 linhas), que serve de padrão: docstring com uso, `validar()` que levanta erro, tipos explícitos, saída ordenada pela chave.
- Colunas que existem nas fontes (conferidas só pelo cabeçalho):
  - SINAN: `ID_MN_RESI`, `DT_SIN_PRI`, `CLASSI_FIN`, `NDUPLIC_N`, `NU_ANO`.
  - SIH: `N_AIH`, `IDENT`, `MUNIC_RES`, `DT_INTER`, `DIAG_PRINC`, `ANO_CMPT`, `MES_CMPT`; o número de colunas muda entre anos (86 em 2008, 113 em 2024), então a leitura seleciona colunas pelo nome.
  - Atlas: `Protocolo_S2iD`, `Cod_IBGE_Mun`, `Data_Evento`, `Data_Registro`, `Cod_Cobrade`, `descricao_tipologia`, `Status`, `DH_DESABRIGADOS`, `DH_DESALOJADOS`.
  - INMET: 8 linhas de metadados; o cabeçalho de dados muda de `DATA (YYYY-MM-DD)`/`HORA (UTC)` (2008) para `Data`/`Hora UTC` (2024).
- A gold virá em outro change; as silvers precisam deixar prontas as contagens e chaves que ela vai juntar (município × mês, ou município × ano na população).

## Goals / Non-Goals

**Goals:**
- Silver de INMET, SINAN, SIH, Atlas e população, cada uma com validações que param o pipeline.
- Comando único da silver.
- Reexecução determinística: rodar duas vezes gera Parquets com o mesmo conteúdo.

**Non-Goals:**
- Gold (vem num change seguinte).
- Testes estatísticos, modelos ou qualquer veredito de hipótese.
- Mudar a bronze ou o manifesto.

## Decisions

### D1. Estrutura e comandos
```
src/pipeline/silver/{inmet,sinan,sih,atlas,populacao}.py   # um módulo por fonte, como chirps.py
src/pipeline/silver/__main__.py                             # python -m src.pipeline.silver [fontes...]
```
Cada módulo expõe `main()` e `validar(df)`; o comando único segue o padrão de `src/pipeline/bronze/__main__.py` (uma fonte com falha não esconde as outras; código de saída ≠ 0). Constantes novas (COBRADE, limiar do INMET, critério do SIH) ficam em `config.py`.

### D2. Leitura dos `.dbc` com `pyreaddbc`, filtrando cedo
`pyreaddbc` já vem com o `pysus`. Cada arquivo é lido, reduzido às colunas usadas e filtrado para os 7 municípios (6 dígitos, `MUNICIPIOS_RMB_6`) antes de concatenar, para não manter o Brasil inteiro (SINAN) nem o Pará inteiro (SIH) em memória. Alternativa descartada: converter os `.dbc` para Parquet intermediário (mais disco, sem ganho para 17 + 210 arquivos).

### D3. SINAN: confirmados, residência e mês dos sintomas
Filtros nesta ordem, com contagem relatada em cada um: residência na RMB → `CLASSI_FIN == 1` → `DT_SIN_PRI` válida e em 2008–2024. Duplicidades: `NDUPLIC_N` é examinado antes de decidir (hipótese escrita no registro); a proposta é excluir as notificações marcadas como duplicadas. Limitação conhecida: casos com sintomas no fim de 2024 notificados em 2025 não estão em `LEPTBR24`; a silver mede quantos casos de cada arquivo têm sintomas no ano anterior para estimar o tamanho dessa perda.

### D4. SIH: diagnóstico principal, AIH única, mês de internação
- `DIAG_PRINC` começando por `A00`…`A09` → diarreia; `A27` → leptospirose (`CID_DIARREIA`, `CID_LEPTOSPIROSE` já estão em `config.py`).
- Decidido pela equipe (2026-12-04): contar só `IDENT == 1` (AIH principal; `5` é continuação de longa permanência) e deduplicar por `N_AIH`. Fica em `config.py` para a equipe trocar.
- Mês por `DT_INTER`; arquivos de 2025 entram só para completar 2024; a silver relata quantas AIHs de 2024 vieram de arquivos de 2025 (resultado da decisão nº 8).
- Limitação: só arquivos do Pará; residentes da RMB internados em outro estado ficam de fora.

### D5. Atlas: COBRADE hidrológico, data e danos
- COBRADE do grupo hidrológico: inundação `12100`, enxurrada `12200`, alagamento `12300` (o formato exato do código no CSV é conferido antes de fixar). "Chuvas intensas" (`13214`) não entra, porque H1 e H2 falam de alagamento, inundação e enxurrada. Na implementação se viu que o Atlas classifica 13214 no grupo hidrológico e que incluí-lo levaria a RMB de 16 para 21 eventos; a equipe decidiu manter só os 3 tipos (2026-12-04, registro nº 21).
- Todos os `Status` entram (registro, não reconhecimento federal); a coluna `status` é mantida para filtrar depois se a equipe quiser.
- Data: `Data_Evento`, ou `Data_Registro` se faltar, com `origem_data`.
- `pre_2013` marca eventos anteriores a 2013 (heterogeneidade da fonte), sem excluí-los.
- A silver fica no grão de evento (uma linha por protocolo); a agregação por município × mês é da gold.

### D6. INMET: UTC → UTC−3 e mês válido
Leitura com `skiprows=8`, `sep=";"`, `decimal=","`, latin-1; normalização dos dois cabeçalhos para `data`, `hora_utc`, `precipitacao_mm`; hora `1200 UTC` ou `12:00` vira inteiro; datetime UTC − 3 h define o mês. `horas_esperadas` = horas do mês local; `mes_valido = horas_validas / horas_esperadas >= INMET_FRACAO_MINIMA (0,9)`. Consequência conhecida: as 3 primeiras horas locais de 2008-01 vêm do arquivo de 2007 (não coletado) e as 3 últimas de 2024-12 do de 2025; esses dois meses perdem 3 de ~744 horas, o que não muda a validade.

### D7. População: série 2008–2024 com origem
Estimativas (tabela 6579) para 2008, 2009, 2011–2021 e 2024; Censo 2010 (202) e Censo 2022 (4709); 2023 = (2022 + 2024) / 2, arredondado. Coluna `origem_populacao` ∈ {`estimativa`, `censo`, `interpolacao`}. A quebra entre 2021 e 2022 (estimativas acima do Censo) fica registrada como limitação para as taxas da gold.

### D8b. Valores atípicos: marcar, não remover
Regra de Tukey extrema (fora de Q1 − 3·IQR … Q3 + 3·IQR), em `silver/qualidade.py`. Chuva comparada com o mesmo mês do calendário no mesmo município/estação; contagens de saúde, com os 12 meses do mesmo ano no mesmo município; grupos com IQR = 0 não marcam. Colunas booleanas `*_atipic*`; nada é removido, porque um extremo pode ser o próprio evento que as hipóteses estudam (registro nº 22).

### D8. Determinismo e testes
Saídas ordenadas pela chave, tipos explícitos e `to_parquet(index=False)`; a verificação de reexecução compara o conteúdo (`DataFrame.equals`) de duas execuções. Testes `pytest` sem rede para as funções puras: conversão UTC → UTC−3 e virada de mês, mês válido do INMET, interpolação de 2023, classificação de CID do SIH.

## Risks / Trade-offs

- [Formato de código/datas diferente do esperado em algum ano (SINAN, SIH, Atlas)] → cada silver relata linhas descartadas por motivo; um descarte grande inesperado vira linha no registro antes de seguir.
- [Poucos eventos no Atlas para a RMB] → a silver não resolve isso; a contagem por tipo e período fica no registro de decisões.
- [`IDENT`/deduplicação do SIH ainda não confirmados pela equipe] → critério em `config.py`, silver regenerável.
- [Leitura de 210 `.dbc` lenta] → filtro cedo (D2); tempo medido e anotado no README.

## Migration Plan

Nada a migrar: só arquivos novos. Rollback = remover os novos `data/silver/*.parquet` e reverter o código.

## Open Questions

- ~~SIH: `IDENT == 1` + deduplicação por `N_AIH`~~ — aprovado pela equipe em 2026-12-04 (registro nº 20).
- ~~SIH: margem de 6 meses~~ — aprovada em 2026-12-04 (registro nº 8).
- Formato do `Cod_Cobrade` no CSV e significado dos valores de `NDUPLIC_N` e `Status`: conferidos na implementação, com hipótese registrada antes (registro nº 19 e 21).
- ~~Atlas: incluir "chuvas intensas" (13214)~~ — não entra, decisão da equipe em 2026-12-04 (registro nº 21).
