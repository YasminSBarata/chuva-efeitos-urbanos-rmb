## Context

Motivação em `proposal.md`. Entradas já prontas na silver (8 municípios, 2008–2024):

| Tabela silver | Linhas | Colunas usadas |
|---|---|---|
| `chirps_mensal.parquet` | 1.632 | `cod_ibge`, `municipio`, `ano_mes`, `ano`, `mes`, `chuva_mm`, `chuva_atipica`, `pixels_validos` |
| `inmet_mensal.parquet` | 408 | `estacao`, `cod_ibge`, `municipio`, `ano_mes`, `ano`, `mes`, `chuva_mm`, `mes_valido`, `horas_validas`, `horas_esperadas`, `chuva_atipica` |

Decisões já tomadas: nº 13 (faixas P25/P75/P90 pelo mesmo mês do calendário), nº 15/18 (mês INMET válido com ≥ 90% das horas), nº 22 (atípicos marcados, não removidos), nº 23 (Barcarena, 8 municípios). Padrão do código: o da silver (`src/pipeline/silver/__main__.py` com `FONTES` e `importlib`; cada módulo com `main()`).

## Goals / Non-Goals

**Goals:**
- Três tabelas pequenas e legíveis, cada uma com um grão declarado.
- Faixas do CHIRPS reaproveitáveis pela gold da H1 e da H2.

**Non-Goals:**
- Teste de tendência ou de proporções (Mann-Kendall, qui-quadrado): só apontado no mapa.
- Tabela principal município × mês com saúde e desastres (H1/H2): outro change.
- Notebook da gold e apresentação.

## Decisions

### D1. Estrutura
```
src/pipeline/gold/
  __main__.py   # python -m src.pipeline.gold [h3]; mesmo padrão da silver
  faixas.py     # função classificar(df, chave_unidade, valido=None) -> df com p25,p75,p90,chuva_faixa
  h3.py         # main(): lê silver, gera chuva_faixas, inmet_faixas, h3_resumo
tests/test_gold_faixas.py
```
A função de faixas é única e serve às duas fontes. A diferença do INMET é só o filtro `mes_valido`.

### D2. Percentil
`pandas.Series.quantile` com o método padrão (`linear`) sobre os 17 valores do mesmo mês do calendário. Com 17 valores, o P90 cai entre o 15º e o 16º valor ordenado, o que deixa 1 ou 2 meses "extremo" por mês do calendário (≈ 10%), como prevê o nº 13. Limite estrito (`> P90`): um valor igual ao limite não é extremo.
*Alternativa descartada:* `nearest`/`higher`: o número de extremos varia mais com empates e fica menos previsível.
*Registro:* hipótese operacional antes ("acreditamos que cada município terá entre 8% e 12% dos meses como extremo") e contagem depois.

### D3. INMET: percentis só com meses válidos
Um mês inválido pode parecer seco (nº 15), então não entra no cálculo nem recebe faixa. Com 14 meses inválidos na A201 e 77 na A202, alguns meses do calendário da A202 terão menos de 17 valores. O relatório mostra quantos valores sustentaram cada percentil (`n_base`).
🗳️ **Pendência da equipe:** exigir um mínimo de valores por mês do calendário para a A202 (por exemplo, 10), ou tirar a A202 da H3. O código aceita um mínimo vindo de `config.py`, sem decidir o valor.

### D4. Período
`H3_ANO_CORTE = 2017` em `config.py` (primeiro ano do segundo período), marcado com comentário de pendência. `periodo` = `f"{ANO_INICIO}-{corte-1}"` ou `f"{corte}-{ANO_FIM}"`.
🗳️ **Pendência da equipe:** justificar o corte, que hoje é só a metade do período, e registrar.

### D5. Resumo
`groupby(fonte, unidade, periodo)` com `meses_avaliados`, `meses_extremo`, `prop_extremo` e, no INMET, `meses_invalidos`. A linha `RMB` soma os 8 municípios do CHIRPS (8 × 108 e 8 × 96 meses). Proporção, não contagem, porque os períodos têm tamanhos diferentes (versão revisada da H3).

### D6. Dicionário e mapa
`docs/dicionario_gold.md`, com uma seção por tabela (coluna, tipo, unidade, descrição, origem) e uma seção "Mapa hipótese → tabela". O notebook da gold (outro change) lê ou transcreve esse arquivo. Formato Markdown para versionar e revisar no git.
**Análise seguinte**, só descrita: comparar `prop_extremo` entre os períodos (teste de duas proporções, por fonte) e checar tendência ano a ano (Mann-Kendall na contagem anual de extremos da RMB).

### D7. Windows
Os prints usam só ASCII ou texto em português simples, sem "→". A silver falhou no Windows sem `PYTHONUTF8=1` por causa desse caractere.

## Risks / Trade-offs

- [Percentis calculados no mesmo período que se compara: um aumento no fim do período "puxa" o P90] → limitação declarada no mapa; a alternativa (percentis só de 2008–2016) é uma decisão da equipe, registrada como alternativa.
- [A202 com 38% de meses inválidos] → `meses_invalidos` e `n_base` deixam isso visível; a decisão de manter ou tirar fica com a equipe (D3).
- [17 anos é pouco para tendência climática] → declarado como limitação no mapa.
- [Versão revisada da H3 ainda não aprovada] → a diferença para a versão inicial é só contagem × proporção; as duas colunas existem no resumo.

## Open Questions

- Valor mínimo de `n_base` para a A202 (D3) e justificativa do corte (D4): decisões da equipe. O código já os lê de `config.py`, então a resposta não muda a estrutura.

## Revisão (adaptação à gold da H1)

As tabelas `chuva_faixas` e `inmet_faixas` viraram uma só, `h3_chuva_extrema` (fonte × unidade × mês), com `h3_resumo` auxiliar. Faixas e rótulos vêm de `gold/faixas.py`; dicionário e mapa são os CSVs gerados pelo comando comum, no lugar de `docs/dicionario_gold.md` (registro nº 33). Os períodos vêm do texto da hipótese.
Corte confirmado em 2026-12-04: metade do período, 9 + 8 anos (nº 31).
