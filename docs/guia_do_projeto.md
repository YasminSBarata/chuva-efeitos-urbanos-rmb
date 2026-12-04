# Guia do projeto: o que precisa ser feito

Roteiro de tudo o que o [enunciado](enunciado.md) pede, na ordem em que faz sentido fazer. Cada item indica o trecho do enunciado que o exige.

**Legenda:**
- 🟢 feito
- 🟡 em andamento ou feito em parte
- ⚪ não iniciado
- 🗳️ decisão da equipe: precisa ser discutida antes de executar

> **Lembrete do enunciado:** "O que será avaliado é a qualidade dessas escolhas e a forma como cada uma foi justificada." Todo item abaixo só fica pronto quando a justificativa estiver escrita.

---

## Visão geral

| Fase | O que entrega | Entregável do enunciado | Status |
|---|---|---|---|
| 0. Base | Tema, recorte, datasets escolhidos, estrutura do repositório | — | 🟢 |
| 1. Pesquisa | Pergunta, hipóteses, bibliografia | 1. Documento de pesquisa | ⚪ |
| 2. Datasets | Ficha completa de cada fonte | 1. Documento de pesquisa | 🟡 |
| 3. Bronze | Coleta reexecutável + manifesto | 2. Pipeline | ⚪ |
| 4. Silver | Dados limpos, chaves harmonizadas, validações | 2. Pipeline | ⚪ |
| 5. Gold | Tabelas analíticas + dicionário + mapa hipótese → tabela | 2. Pipeline e 3. Notebook da gold | ⚪ |
| 6. Apresentação | Gráficos ou painel com os dados da gold | Requisito "Notebook ou App ou Streamlit ou Dashboard" | ⚪ |
| 7. Fechamento | Registro de decisões completo, README, teste de reexecução | 4. Registro de decisões | ⚪ |

O registro de decisões não é uma fase separada: ele é preenchido **durante** as fases 3 a 5, uma linha por decisão.

---

## Fase 0: base 🟢

Já feito:
- 🟢 Tema 2 (Clima e águas): chuva e efeitos urbanos na RMB.
- 🟢 Recorte: 8 municípios da RMB, 2008 a 2024, grão município × mês.
- 🟢 Escolha dos 5 datasets e guia de referência no Google Docs.
- 🟢 Estrutura do repositório, ambiente Python e `config.py`.

---

## Fase 1: pesquisa ⚪

> **Enunciado:** "A pesquisa parte de uma única pergunta, com recorte espacial e temporal explícitos, e de pelo menos três hipóteses formuladas antes de a equipe explorar os dados."

⚠️ **Fazer antes de baixar e olhar os dados.** Se as hipóteses forem escritas depois da exploração, deixa de ser possível afirmar que vieram antes.

### 1.1 Pergunta de pesquisa 🗳️
- [ ] Uma única pergunta, dentro do Tema 2.
- [ ] Recorte espacial explícito (RMB, 8 municípios) e temporal explícito (2008–2024) **na própria pergunta**.
- [ ] Justificativa do tema: por que isso importa para a RMB.

### 1.2 Hipóteses de pesquisa 🗳️
- [ ] Pelo menos 3, no formato: Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria.
- [ ] Cada hipótese precisa:
  - afirmar algo que pode se mostrar falso;
  - nomear as variáveis e a relação esperada entre elas (por exemplo, a direção e a defasagem em meses);
  - poder ser examinada com os datasets escolhidos.
- [ ] Toda hipótese deve usar pelo menos um dos datasets, e todo dataset deve ser usado por pelo menos uma hipótese. Um dataset que nenhuma hipótese usa não se justifica.
- [ ] Guardar a versão inicial. Se uma hipótese mudar, manter a original e explicar a revisão.

### 1.3 Base bibliográfica mínima ⚪
- [ ] Referências que sustentem as hipóteses, por exemplo, estudos sobre chuva e leptospirose, chuva e diarreia, e alagamentos em Belém.
- [ ] Cada hipótese deveria ter pelo menos uma referência que explique por que se espera aquela relação.

> **Enunciado:** "Pede o começo bem feito: uma pergunta relevante, hipóteses que possam ser testadas, uma base bibliográfica mínima…"

---

## Fase 2: datasets 🟡

> **Enunciado:** "Para cada dataset, documentem: fonte e órgão responsável, link, data de acesso, licença ou termos de uso, período coberto, granularidade, volume (linhas e colunas) e limitações conhecidas."

### 2.1 Ficha de cada dataset
O guia no Google Docs já cobre boa parte. O que ainda falta:

| Dataset | Fonte/órgão | Link | Data de acesso | Licença | Período | Granularidade | Volume (linhas × colunas) | Limitações |
|---|---|---|---|---|---|---|---|---|
| CHIRPS v3 | 🟢 | 🟢 | 🟢 2026-12-03 | 🟢 | 🟢 | 🟢 | 🟢 204 GeoTIFFs de 1.900 × 1.720 pixels | 🟢 |
| INMET A201/A202 | 🟢 | 🟢 | 🟢 2026-12-03 | 🟢 | 🟢 | 🟢 | 🟢 34 CSVs, 298.080 linhas horárias × 19 colunas | 🟢 |
| SINAN Leptospirose | 🟢 | 🟢 | 🟢 2026-12-03 | 🟢 | 🟢 | 🟢 | 🟢 17 arquivos, 296.492 notificações (Brasil) × 120 colunas | 🟢 |
| SIH AIH Reduzida | 🟢 | 🟢 | 🟢 2026-12-03 | 🟢 | 🟢 | 🟢 | 🟢 210 arquivos, 8.717.017 AIHs (Pará) × 86 a 114 colunas | 🟢 |
| Atlas de Desastres | 🟢 | 🟢 | 🟢 2026-12-03 | 🟢 | 🟢 | 🟢 | 🟢 76.190 registros (Brasil) × 70 colunas | 🟢 |
| **População (IBGE)** | 🟢 IBGE/SIDRA | 🟢 tabelas 6579, 202, 4709 | 🟢 2026-12-03 | ⚪ | 🟢 2008–2024 (sem 2023) | 🟢 município × ano | 🟢 112 valores (98 + 7 + 7) | 🟢 registro nº 11 |

*(Conferir a tabela com o Google Doc. Ela foi preenchida a partir do README e do CLAUDE.md.)*

- [x] **Incluir a população municipal (IBGE/SIDRA)** como fonte (coletada na bronze, registro nº 11; decisão de 2026-12-03: estimativas como publicadas, Censos em 2010 e 2022, 2023 interpolado). Falta descrevê-la no Google Doc (licença, limitações). Ela é necessária para as taxas por 100 mil habitantes e ainda não está na lista de datasets. 🗳️ Decidir quais anos usar e como tratar os anos sem estimativa (por exemplo, 2010 e 2022, que são anos de Censo).
- [x] A data de acesso e o volume saem da coleta (fase 3) e devem ser copiados do `manifest.csv` (feito nesta tabela; falta copiar para o Google Doc).

### 2.2 As três perguntas do enunciado
Responder por escrito no documento de pesquisa:
- [ ] Por que estes dados servem para a pergunta, e **o que eles não conseguem mostrar**? (Por exemplo: o SIH só cobre o SUS, o SINAN tem subnotificação, o CHIRPS é uma estimativa.)
- [ ] Em que os datasets se encontram? (Código IBGE de 7 dígitos + `ano_mes`.)
- [ ] A granularidade e o período de cada um são compatíveis com as hipóteses?

### 2.3 Justificar cada dataset além do mínimo
> **Enunciado:** "Os mínimos são pisos, não metas. Um terceiro dataset ou uma quarta hipótese só valem se a equipe souber dizer por que entraram."

- [ ] Usamos 5 datasets mais a população, quando o mínimo é 2. Escrever uma frase por dataset dizendo **qual hipótese depende dele**. O INMET se justifica pela validação do CHIRPS (e pela H3 inicial, substituída no nº 41; a H3 atual usa só CHIRPS + SINAN + população).

---

## Fase 3: bronze 🟢

> **Enunciado:** "Arquivos brutos sem alteração, com fonte, data de coleta e formato registrados." Decisões da equipe: "Como coletar de forma reexecutável; como organizar e versionar os arquivos."

- [x] Conferir os 7 códigos IBGE na API de localidades do IBGE (há um `TODO` em `src/pipeline/config.py`).
- [x] Um script de coleta por fonte em `src/pipeline/bronze/`:
  - [x] CHIRPS: GeoTIFFs mensais de 2008 a 2024.
  - [x] INMET: só os CSVs de A201 e A202, lidos do ZIP anual por HTTP Range (registro nº 9 e 12).
  - [x] SINAN: `LEPTBR{ano}.dbc` direto do FTP do DATASUS (registro nº 7).
  - [x] SIH: `RDPA{aamm}.dbc` direto do FTP do DATASUS, com margem de 6 meses (registro nº 8, aprovada pela equipe em 2026-12-04).
  - [x] Atlas: CSV completo por URL direta, sem passo manual (registro nº 10). 🗳️ Se o site não permitir download automático, decidir como deixar isso reexecutável (por exemplo, instrução manual documentada e conferência do hash do arquivo).
  - [x] População: IBGE/SIDRA via API (registro nº 11).
  - [x] Malha municipal: polígonos via geobr, necessários para o CHIRPS.
- [x] Cada download gera uma linha no `data/bronze/manifest.csv` (dataset, arquivo, url, data_coleta, formato, sha256, linhas, colunas).
- [x] O arquivo baixado nunca é alterado.
- [x] Um único comando que roda toda a bronze (`python -m src.pipeline.bronze`; instruções no README).

---

## Fase 4: silver 🟢

> **Enunciado:** "Dados limpos, tipados e padronizados, com chaves harmonizadas entre os dois datasets e validações de qualidade." Decisões da equipe: "O que conta como duplicata, erro ou valor atípico; o que fazer com valores ausentes; quais colunas manter."

Cada item abaixo que envolver uma decisão vira **uma linha no registro de decisões, com a hipótese escrita antes de executar**.

- [x] **CHIRPS:** estatística zonal por município (média ponderada pela fração de cada pixel dentro do município) e chuva mensal em mm.
- [x] **INMET:** converter horário de UTC para UTC−3, tratar ausentes (-9999 ou vazio), somar a chuva mensal. Mês válido com ≥ 90% das horas (registro nº 15 e 18).
- [x] **SINAN:** filtrar casos confirmados (`CLASSI_FIN`), município de residência (`ID_MN_RESI`) e mês dos primeiros sintomas (`DT_SIN_PRI`) (registro nº 19).
- [x] **SIH:** filtrar CID A00–A09 e A27, município de residência (`MUNIC_RES`), agregar pela data de internação (`DT_INTER`) e não pelo mês do arquivo. Só AIH principal, sem `N_AIH` repetido (registro nº 20, decidido em 2026-12-04).
- [x] **Atlas:** filtrar os COBRADE de alagamento, inundação e enxurrada (registro nº 21, decidido em 2026-12-04). Pré-2013: a marca `pre_2013` existe, mas nenhum dos 18 eventos da RMB é anterior a 2013.
- [x] **Todos:** código IBGE de 7 dígitos (o DATASUS usa 6), coluna `ano_mes`, nomes em snake_case e em português, arquivos em Parquet.
- [x] **Valores atípicos:** marcados, sem remover (registro nº 22).
- [x] **Validações de qualidade** (cada silver para com erro se falhar), por exemplo:
  - só os 8 municípios e só o período de 2008 a 2024;
  - nenhuma chuva negativa;
  - nenhuma data fora do período;
  - nenhuma chave `cod_ibge` + `ano_mes` duplicada depois da agregação;
  - [ ] conferência das contagens contra o TabNet do DATASUS (ainda não feita).

---

## Fase 5: gold ⚪

> **Enunciado:** "Tabelas analíticas que integram os dois datasets, com dicionário de dados, e a indicação de qual tabela atende a cada hipótese." E também: "A gold deve deixar claro qual análise viria em seguida para cada hipótese, sem executá-la."

- **Uma tabela gold por hipótese** (decisão da equipe em 2026-12-04), em vez de uma tabela principal com tudo junto: cada tabela tem só as colunas e o grão de que a sua hipótese precisa (H2, por exemplo, tem grão de evento). O código comum (faixas de chuva, dicionário, mapa) fica compartilhado em `src/pipeline/gold/`.
  - [x] **H1:** `h1_alagamento_leptospirose`, município × mês, 8 × 204 = 1.632 linhas (registro nº 25–28).
  - [ ] **H2:** tabela de eventos de desastre com `desastre_grave`, `desastre_recorrente` e `meses_elevados` de leptospirose e diarreia (nº 16).
  - [x] **H3:** `h3_estacao_chuvosa_leptospirose`, município × ano, 8 × 17 = 136 linhas: chuva de jan–mai e leptospirose do ano (registro nº 37–41).
  - [x] **H3 inicial (substituída, nº 41):** `h3_chuva_extrema` e `h3_resumo`, faixa de chuva do CHIRPS e do INMET por período (registro nº 29–31 e 33), mantidas como registro.
- [x] **Faixas de chuva** (abaixo do normal, normal, acima, extremo) calculadas em relação ao mesmo mês dos outros anos: percentis P25/P75/P90 (registro nº 13), em `src/pipeline/gold/faixas.py`.
- [ ] **Defasagens** (chuva do mês anterior etc.), se as hipóteses pedirem.
- [x] **Tabela de validação** CHIRPS × INMET (`validacao_chirps_inmet`, registro nº 35 e 36).
- [x] **Notebook da H3 inicial:** [gold_h3.ipynb](../notebooks/gold_h3.ipynb).
- [ ] **Notebook da nova H3** (estação chuvosa × leptospirose).
- [ ] **Dicionário de dados:** para cada coluna, nome, tipo, unidade, descrição e origem. Gerado em `data/gold/dicionario_dados.csv` (H1 pronta; a unidade hoje vai dentro da descrição).
- [ ] **Mapa hipótese → tabela:** qual tabela e quais colunas atendem a cada hipótese, e **qual análise viria em seguida** (sem executar). Gerado em `data/gold/mapa_hipoteses.csv` e no README (H1 pronta).
- [ ] **Notebook da gold** (entregável 3) com as tabelas, o dicionário e o mapa.

> Testes estatísticos e modelos estão **fora do escopo**. A gold só aponta qual análise viria depois.

---

## Fase 6: apresentação ⚪

> **Enunciado (tabela de requisitos):** "Notebook ou App ou Streamlit ou Dashboard | Dados da Camada gold | Apresentação de resultados (Ex: gráficos ou Dashboard)"

- [ ] 🗳️ **Definir o formato** (notebook, Streamlit, dashboard…). Ainda não foi decidido.
- [ ] Gráficos a partir dos dados da gold.

⚠️ **Contradição no enunciado:** a tabela de requisitos pede um notebook, app ou dashboard com gráficos, mas a seção do pipeline diz que "Testes estatísticos, modelos e dashboards estão fora do escopo". Vale perguntar ao professor se a apresentação deve ser só descritiva (gráficos da gold, sem testar hipóteses), que parece ser a leitura mais segura.

---

## Fase 7: fechamento ⚪

- [ ] **Registro de decisões** ([registro_decisoes.md](registro_decisoes.md)) completo, **incluindo as hipóteses operacionais que se mostraram erradas**.
- [ ] **README** com:
  - pergunta e hipóteses;
  - instruções "Como reexecutar";
  - fluxogramas;
  - status atualizado.
- [ ] **Teste de reexecução:** alguém clona o repositório numa pasta limpa, segue só o README e confere se chega à mesma gold (comparando os hashes ou as contagens das tabelas).
- [ ] **Documento de pesquisa** (entregável 1) montado com:
  - tema e justificativa;
  - pergunta;
  - quadro de hipóteses;
  - descrição dos datasets;
  - bibliografia.
- [ ] Conferir os 4 entregáveis com o enunciado.

---

## Checklist final dos 4 entregáveis

| # | Entregável | Conteúdo exigido | Onde vai ficar |
|---|---|---|---|
| 1 | Documento de pesquisa | Tema e justificativa, pergunta, quadro de hipóteses, descrição dos datasets | 🗳️ A definir (Google Doc? `docs/`?) |
| 2 | Pipeline | Código das três camadas + instruções para reexecutar do zero | `src/pipeline/` + README |
| 3 | Notebook da gold | Tabelas finais, dicionário de dados, mapa tabela → hipótese | `notebooks/` |
| 4 | Registro de decisões | Hipóteses operacionais, inclusive as erradas | `docs/registro_decisoes.md` |

---

## Próximo passo recomendado

**Fase 1: pergunta e hipóteses**, em uma reunião da equipe, antes de qualquer coleta. A única coisa que pode ser feita em paralelo sem comprometer a regra "hipóteses antes dos dados" é conferir os códigos IBGE, que não envolve olhar os dados de chuva nem de saúde.
