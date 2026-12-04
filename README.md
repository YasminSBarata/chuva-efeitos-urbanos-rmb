# Chuva e efeitos urbanos na Região Metropolitana de Belém

> **Projeto em construção.** Seções marcadas com *(a definir)* ou *(em andamento)* ainda estão sendo desenvolvidas.

Projeto de Ciência de Dados: pesquisa orientada a dados paraenses, **Tema 2: Clima e águas**.

O objetivo é estudar a relação entre a **chuva** e seus **efeitos sobre as cidades** da Região Metropolitana de Belém (RMB), na saúde da população (leptospirose, doenças diarreicas) e na ocorrência de desastres (alagamentos, inundações). O projeto vai da pergunta de pesquisa até uma **camada gold** pronta para análise, com um pipeline reexecutável do zero (bronze → silver → gold).

**Guia de referência da base de dados:** [Datasets – Chuva e efeitos urbanos na RMB](https://docs.google.com/document/d/1p4yyvHJ40BFNUMaAcRBqtXAfHNvRq3aH3amrBmDGPcY/edit?tab=t.0)
O documento traz a descrição completa de cada dataset: fonte, link, licença, período, granularidade, colunas usadas e limitações. Consulte-o para os detalhes, porque este README traz só o resumo.

---

## Recorte

| | |
|---|---|
| **Espacial** | Região Metropolitana de Belém (8 municípios): Belém, Ananindeua, Marituba, Benevides, Santa Bárbara do Pará, Santa Izabel do Pará, Castanhal e Barcarena |
| **Temporal** | 2008–2024 |
| **Grão da gold** | município × mês |

## Pergunta de pesquisa

> **Na Região Metropolitana de Belém, entre 2008 e 2024, como a ocorrência de chuvas extremas e de desastres hidrológicos (alagamentos, inundações e enxurradas) se relaciona com a leptospirose e as internações por doenças diarreicas?**

Definida em 2026-12-03, depois da versão inicial das hipóteses e antes da exploração dos dados de saúde e de desastres.

- **Recorte espacial:** os 8 municípios da RMB (ver [Recorte](#recorte)).
- **Recorte temporal:** 2008–2024, o período em que todas as fontes têm dados.
- **Tema:** Clima e águas. A pergunta trata de chuvas e cheias e dos efeitos delas sobre as cidades, duas partes do que o enunciado diz caber no tema.

**Como cada hipótese responde à pergunta:**

| Parte da pergunta | Hipótese |
|---|---|
| Chuvas acima do normal × leptospirose | **H3**: anos com estação chuvosa acima do normal têm mais leptospirose? (substituiu a H3 inicial em 2026-12-04; ver [Substituição da H3](#substituição-da-h3-2026-12-04)) |
| Desastres hidrológicos × leptospirose | **H1**: meses com alagamento registrado têm mais leptospirose no mesmo mês e no seguinte? |
| Desastres hidrológicos × leptospirose e diarreia | **H2**: desastres graves ou recorrentes mantêm as doenças elevadas por mais tempo? |

*Justificativa do tema (por que a pergunta importa para a RMB): a escrever, junto com a base bibliográfica.*

## Hipóteses

### Versão inicial (2026-12-03)

Formuladas antes da exploração dos dados de saúde e de desastres, transcritas sem alteração do [guia de referência](https://docs.google.com/document/d/1p4yyvHJ40BFNUMaAcRBqtXAfHNvRq3aH3amrBmDGPcY/edit?tab=t.0). Se forem revisadas, esta versão fica registrada aqui e a revisão entra em uma seção própria, com o motivo.

| Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria | Resultado |
|---|---|---|---|---|---|
| **H1** | Quanto maior o nível de alagamento, maior o número de leptospirose no mesmo mês e no próximo | CHIRPS + Atlas + SINAN | taxa maior nos meses com registro | taxas iguais, o que indicaria que a chuva sozinha explica tudo, ou que o Atlas não capta bem os alagamentos | |
| **H2** | quando um desastre tem mais desalojados/desabrigados ou se repete em meses próximos, os casos de doenças demoram mais para cair do que em episódios isolados ou leves | CHIRPS + Atlas + SINAN + SIH | taxas maiores e persistentes por mais defasagens em eventos com mais afetados ou recorrência mensal do que em eventos pontuais/leves | duração e intensidade parecidas entre eventos pontuais/leves e recorrentes/graves, ou poucos eventos no Atlas impedindo ver diferença clara | |
| **H3** | na RMB, os meses de chuva extrema foram mais frequentes entre 2017 e 2024 do que entre 2008 e 2016 (chuva mensal por município no CHIRPS, chuva medida em Belém e Castanhal no INMET, número de meses na faixa "extremo" em cada período) | CHIRPS + INMET | mais meses de chuva extrema em 2017–2024 do que em 2008–2016, nas duas fontes | número de meses de chuva extrema igual ou menor em 2017–2024 do que em 2008–2016 | |

### Versão revisada (2026-12-03) — *proposta, em discussão na equipe*

O texto de cada hipótese continua o da versão inicial. A revisão mexe só nas outras colunas, para que cada hipótese nomeie variáveis medíveis, tenha um critério de refutação claro e use o que os datasets de fato registram. Ela foi feita antes de explorar os dados de saúde e de desastres: nenhuma mudança vem de um resultado.

| Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria | Resultado |
|---|---|---|---|---|---|
| **H1.** Quanto maior o nível de alagamento, maior o número de leptospirose no mesmo mês e no próximo | `tem_desastre_hidro` (registro de alagamento, inundação ou enxurrada no Atlas, sim/não, por município × mês); `chuva_faixa`; `lepto_taxa_100mil` no mês t e no mês t+1 | Atlas + CHIRPS + SINAN + população | Dentro das faixas "acima do normal" e "extremo", taxa de leptospirose em t ou t+1 maior nos meses com registro do que nos meses sem registro | Dentro da mesma faixa de chuva, taxa igual ou menor nos meses com registro: o alagamento registrado não acrescentaria nada à chuva |  |
| **H2.** quando um desastre tem mais desalojados/desabrigados ou se repete em meses próximos, os casos de doenças demoram mais para cair do que em episódios isolados ou leves | `desastre_grave` (desalojados + desabrigados acima da mediana dos eventos da RMB no período); `desastre_recorrente` (outro registro no mesmo município em um dos 2 meses anteriores); `meses_elevados` (quantos dos meses t a t+3 têm taxa acima da mediana do mesmo mês do ano no município), para leptospirose (SINAN) e internação por diarreia (SIH); `chuva_faixa` de t a t+3 | Atlas + SINAN + SIH + CHIRPS + população | `meses_elevados` maior, em média, depois de eventos graves ou recorrentes do que depois de eventos leves e isolados, nas duas doenças | `meses_elevados` igual ou menor depois de eventos graves ou recorrentes |  |
| **H3.** na RMB, os meses de chuva extrema foram mais frequentes entre 2017 e 2024 do que entre 2008 e 2016 (chuva mensal por município no CHIRPS, chuva medida em Belém e Castanhal no INMET, número de meses na faixa "extremo" em cada período) | `chuva_faixa` (CHIRPS, por município × mês); `chuva_faixa` da estação (INMET, Belém e Castanhal, só meses com dados suficientes); periodo (2008–2016 / 2017–2024); proporção de meses "extremo" em cada período | CHIRPS + INMET | Proporção de meses "extremo" maior em 2017–2024 nas duas fontes | Proporção igual ou menor em 2017–2024 em pelo menos uma das fontes |  |

**O que mudou e por quê:**

- **Todas, coluna "Variáveis envolvidas".** Na versão inicial, a coluna trazia o texto da hipótese. O enunciado pede que a hipótese "nomeie as variáveis envolvidas e a relação esperada entre elas". O texto passou, sem mudança, para a coluna "Hipótese", e a coluna de variáveis agora lista as variáveis que a gold vai ter.
- **Todas, "inconclusivo" separado de "refutada".** "O Atlas não capta bem os alagamentos" e "poucos eventos no Atlas" não mostram que a hipótese é falsa. Mostram que os dados não bastam para decidir. Esses casos passam a ser tratados como inconclusivos. Regra proposta: se algum grupo comparado tiver menos de 5 eventos, a hipótese fica inconclusiva.
- **H1.** "Nível de alagamento" não existe no Atlas, que registra se houve desastre e quantas pessoas foram afetadas. Por isso, nas variáveis e nos critérios, o alagamento é medido pelo registro no mês, como a versão inicial já fazia em "meses com registro". A comparação dentro da mesma faixa de chuva deixa explícito o papel do CHIRPS: separar o efeito do alagamento do efeito da chuva, que era o que a refutação inicial queria dizer com "a chuva sozinha explica tudo". O número de casos é medido como taxa por 100 mil habitantes, como está nas decisões do projeto.
- **H2.** "Demoram mais para cair" ganhou uma medida, `meses_elevados`, com janela fixa de até 3 meses. "Mais desalojados/desabrigados" e "se repete em meses próximos" ganharam um critério definido antes de olhar os dados. "Casos de doenças" passou a nomear as duas medidas: leptospirose (SINAN) e internação por diarreia (SIH). O CHIRPS fica para mostrar se a chuva continuou alta nos meses seguintes. Sem isso, uma persistência das doenças poderia ser só efeito da chuva que não parou.
- **H3.** "Mais frequentes" passou a ser medido pela proporção de meses "extremo", não pelo número, porque os períodos têm tamanhos diferentes: 9 anos (108 meses por município) em 2008–2016 e 8 anos (96) em 2017–2024. No INMET, um mês com falhas da estação pode parecer seco. Por isso só entram meses com dados suficientes (critério a definir na silver; proposta: pelo menos 90% das horas com medição). A refutação passou a valer quando uma das fontes não mostrar aumento, coerente com a sustentação, que exige as duas.

### Substituição da H3 (2026-12-04)

A H3 inicial ("os meses de chuva extrema foram mais frequentes em 2017–2024 do que em 2008–2016") **saiu do quadro principal**. No lugar dela entrou a hipótese da estação chuvosa, criada no mesmo dia como hipótese reserva (H4, registro nº 37–40), que passa a ser a **H3**. As versões inicial e revisada acima continuam como estavam, com a H3 antiga, e a gold da H3 inicial (`h3_chuva_extrema`, `h3_resumo`) continua sendo gerada como registro. Registro nº 41.

**Por que trocamos.** A H3 inicial só olhava a chuva: não ligava a chuva à saúde, que é o que a pergunta pergunta. A nova H3 cobre a ligação chuva → leptospirose sem passar pelo desastre registrado, que nenhuma outra hipótese testava (a H1 usa a chuva só como controle).

**O que fica declarado.** A nova H3 foi formulada **depois** da versão inicial e das golds de H1 e H2, que já mostravam a leptospirose mês a mês, e a troca foi decidida depois de as golds das duas H3 estarem prontas. Por isso ela não conta como hipótese formulada antes da exploração. As regras dela (estação = jan–mai, faixa entre os 17 anos do município, casos do ano civil) foram fixadas antes de comparar a leptospirose com a chuva (nº 37–40).

| Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria | Resultado |
|---|---|---|---|---|---|
| **H3** (antes H4 reserva). Ano mais chuvoso, ano com mais leptospirose: anos em que a estação chuvosa foi acima do normal têm mais casos no total | `chuva_estacao_mm` (soma de jan a mai, CHIRPS); `estacao_acima_normal` (faixa "acima do normal" ou "extremo" entre os 17 anos do mesmo município); `lepto_taxa_100mil_ano` (casos do ano civil por 100 mil hab.) | CHIRPS + SINAN + população | Taxa anual maior nos anos com estação acima do normal do que nos demais, e correlação positiva entre a chuva da estação e a taxa | Taxa igual ou menor nos anos com estação acima do normal, ou correlação nula ou negativa |  |

**Pendências da equipe ligadas a esta revisão:**

- Aprovar ou ajustar os critérios propostos: mediana para "grave", 2 meses para "recorrente", janela de 3 meses, mínimo de 5 eventos e 90% de horas no INMET.
- Definir os limites das faixas de chuva, em especial do "extremo". Hoje só está decidido que as faixas são relativas ao mesmo mês dos outros anos.
- Com a troca da H3 (nº 41), o INMET volta a servir só para validar o CHIRPS (e para a H3 inicial, que fica como registro). É preciso atualizar o papel dele na seção 2 do guia dos datasets.
- ~~Definir a pergunta de pesquisa~~: definida em 2026-12-03 (ver [Pergunta de pesquisa](#pergunta-de-pesquisa)). A nova H3 responde à parte "chuvas extremas" da pergunta ligando-a à leptospirose; a H3 inicial respondia só à "ocorrência" das chuvas extremas.

---

## Datasets

| # | Dataset | Órgão | Papel no projeto |
|---|---|---|---|
| 1 | **CHIRPS v3** | Climate Hazards Center (UCSB) | Fonte principal de chuva: chuva mensal estimada para cada município |
| 2 | **INMET** (estações A201 Belém e A202 Castanhal) | INMET | Validação do CHIRPS com chuva medida em estação; também usado na H3 inicial (substituída, nº 41) |
| 3 | **SINAN – Leptospirose** | Ministério da Saúde / DATASUS | Efeito na saúde: casos notificados |
| 4 | **SIH – Internações** | Ministério da Saúde / DATASUS | Efeito na saúde: internações por diarreia e leptospirose |
| 5 | **Atlas Digital de Desastres** | MIDR / Defesa Civil | Efeito urbano: alagamentos e inundações registrados |

Os datasets se conectam pela chave **código do município (IBGE) + mês**. Os detalhes estão no [guia de referência](https://docs.google.com/document/d/1p4yyvHJ40BFNUMaAcRBqtXAfHNvRq3aH3amrBmDGPcY/edit?tab=t.0).

---

## Principais decisões

Resumo das decisões tomadas até agora. A justificativa completa de cada dataset está no guia de referência, e as decisões operacionais do pipeline vão para o registro de decisões.

- **Recorte na RMB, não no estado inteiro.** Começamos pensando em Belém, Ananindeua e Marituba e depois consideramos o Pará inteiro. A RMB ficou como meio-termo: permite comparar municípios de tamanhos diferentes sem um volume de dados difícil de manejar.
- **CHIRPS como fonte principal de chuva e INMET como validação.** O INMET mede a chuva diretamente, mas só tem estação em Belém e Castanhal. O CHIRPS estima a chuva para todos os municípios, sem lacunas. Por isso usamos o CHIRPS nas análises e comparamos com o INMET nos municípios que têm estação, para verificar se a estimativa é confiável.
- **Período 2008–2024.** É o intervalo em que todos os datasets têm dados: o SIH começa em 2008, e SINAN e Atlas estão consolidados até 2024.
- **Grão município × mês na gold.** É a granularidade comum a todas as fontes depois da agregação.
- **Uma tabela gold por hipótese** (2026-12-04). Cada tabela tem só as colunas e o grão de que a sua hipótese precisa, em vez de uma tabela única com tudo junto. Fica mais fácil ver o que atende a cada hipótese, e H2 pode ter grão de evento. As faixas de chuva, o dicionário e o mapa hipótese → tabela são gerados por código comum.
- **Chuva em faixas** (abaixo do normal, normal, acima do normal, extremo), calculadas em relação ao mesmo mês dos outros anos, para não confundir "mês extremo" com "estação chuvosa".
- **Taxas por 100 mil habitantes** nos dados de saúde, para comparar municípios de populações muito diferentes.
- **Padronização do código de município.** O DATASUS usa 6 dígitos e o IBGE usa 7. A padronização é feita na silver.

---

## Arquitetura do pipeline

```
Fontes → Bronze (dado bruto) → Silver (limpo e padronizado) → Gold (tabelas analíticas)
```

### Fluxograma geral

*(fluxograma a inserir)*

### Bronze

Dados brutos exatamente como vieram da fonte, com URL, data de coleta e hash registrados.

*(fluxograma a inserir)*

### Silver

Dados limpos, tipados e padronizados, com chaves harmonizadas entre os datasets e validações de qualidade.

*(fluxograma a inserir)*

### Gold

Tabelas analíticas que integram os datasets, com dicionário de dados e a indicação de qual tabela atende a cada hipótese.

| Hipótese | Tabela gold | Grão | Fontes integradas | Análise que viria em seguida (fora do escopo) |
|---|---|---|---|---|
| H1 | `h1_alagamento_leptospirose` | município × mês (1.632) | CHIRPS + Atlas + SINAN + população | Dentro de cada `chuva_faixa` ("acima do normal" e "extremo"), comparar `lepto_taxa_100mil` e `lepto_taxa_100mil_t1` entre meses com e sem `tem_desastre_hidro`. Inconclusiva se um grupo tiver menos de 5 meses com desastre (hoje: 4 e 4; registro nº 28) |
| H2 | `h2_impacto_hidrologico` (e o resumo `h2_resumo`) | município × mês (1.632) | CHIRPS + Atlas + SINAN + SIH + população | Comparar taxas e persistência nas defasagens t a t+3 de leptospirose e doenças gastrointestinais (SIH, A00–A09) entre episódios graves ou recorrentes (`meses_com_desastre_3m` > 1) e episódios pontuais ou leves. Limitações: poucos eventos no Atlas; possível subnotificação ou atraso de registro |
| H3 | `h3_estacao_chuvosa_leptospirose` | município × ano (136) | CHIRPS + SINAN + população | Correlação de Spearman entre `chuva_estacao_mm` e `lepto_taxa_100mil_ano`, por município e com todos juntos; comparar a taxa entre anos com e sem `estacao_acima_normal` (32 e 104 município × ano). Limitações: 17 anos por município; anos com zero caso nos municípios pequenos; subnotificação que pode mudar ao longo do tempo |
| H3 inicial (substituída) | `h3_chuva_extrema` (e o resumo `h3_resumo`) | fonte × unidade × mês (2.040) | CHIRPS + INMET | Comparar a proporção de meses "extremo" entre 2008–2016 e 2017–2024, por fonte (teste de duas proporções), e a tendência anual (Mann-Kendall). Limitações: 17 anos; percentis do período inteiro; A202 com 77 de 204 meses inválidos; INMET só em Belém e Castanhal |

*(fluxograma a inserir)*

---

## Estrutura do repositório

*(em andamento)*

```
.
├── data/                  # gerado pelo pipeline (não versionado)
│   ├── bronze/            # dado bruto + manifest.csv (versionado)
│   ├── silver/
│   └── gold/
├── docs/
│   └── registro_decisoes.md
├── notebooks/
├── painel/                # apresentação da gold (index.html; dados.js gerado)
├── src/pipeline/
│   ├── config.py          # recorte, municípios, caminhos
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── requirements.txt
└── README.md
```

### Ambiente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Como reexecutar

Todos os comandos rodam na raiz do repositório, com o ambiente criado acima.

### Bronze

**O que precisa:** Python 3.12, internet com acesso a HTTPS e a FTP (porta 21, usada pelo DATASUS) e cerca de **1,8 GB** livres em disco. Nenhuma fonte exige cadastro, login ou download manual.

Um único comando baixa todas as fontes para `data/bronze/` e registra cada arquivo em `data/bronze/manifest.csv`, com URL, data de coleta, formato, sha256, linhas e colunas:

```bash
.venv/bin/python -m src.pipeline.bronze
```

No fim, ele imprime quantos arquivos baixou e pulou, os avisos e os erros. Ele termina com código diferente de 0 se alguma fonte falhar. Uma fonte com erro não impede as outras.

| Fonte | Comando só dela | Arquivos | Espaço | Tempo aproximado* |
|---|---|---|---|---|
| Malha municipal (geobr/IPEA, 2022) | `... bronze malha` | 1 Parquet | 257 MB | < 1 min |
| CHIRPS v3 | `... bronze chirps` | 204 GeoTIFFs mensais | 818 MB | 4 min |
| INMET (A201 e A202) | `... bronze inmet` | 34 CSVs (2 estações × 17 anos) | 28 MB | < 1 min |
| SINAN Leptospirose | `... bronze sinan` | 17 `.dbc` anuais | 22 MB | < 1 min |
| SIH AIH Reduzida (Pará) | `... bronze sih` | 210 `.dbc` mensais (2008-01 a 2025-06) | 533 MB | 10 min |
| Atlas Digital de Desastres | `... bronze atlas` | 1 CSV | 83 MB | < 1 min |
| População (IBGE/SIDRA) | `... bronze populacao` | 3 JSONs | 40 KB | < 1 min |

\* Medido em 2026-12-03, numa conexão doméstica. No total foram uns 20 minutos. O comando de cada linha é `.venv/bin/python -m src.pipeline.bronze <fonte>`, e dá para passar mais de uma fonte de uma vez.

**Rodar de novo é seguro.** Um arquivo que já existe e tem o hash registrado no manifesto é pulado, sem download. Se o arquivo no disco tiver hash diferente do manifesto, a coleta para com erro e não sobrescreve nada. Para baixar de novo de propósito, use `--force`.

**Como conferir que chegou à mesma bronze.** Depois de rodar do zero, `git diff data/bronze/manifest.csv` deve mudar só a coluna `data_coleta`: hashes, linhas e colunas iguais aos versionados. O único aviso esperado é a população sem dado para 2023 (registro de decisões, nº 11). Uma diferença de hash pode ter três causas:
- o DATASUS republicou um ano do SINAN ou um mês do SIH;
- o IBGE revisou uma estimativa de população;
- saiu uma versão nova do Atlas, mas a URL em `config.py` fixa a versão de 2026-08-06, então isso só acontece se o arquivo dessa versão for trocado.

Essas diferenças devem ser explicadas no registro de decisões.

**Detalhes de cada fonte** (justificativas no [registro de decisões](docs/registro_decisoes.md)):
- **CHIRPS:** usa o recorte `latam` do produto mensal, idêntico ao global na RMB (nº 1).
- **INMET:** baixa do ZIP anual só os CSVs das estações A201 e A202, por HTTP Range, sem trazer o ZIP inteiro (nº 9 e 12).
- **SINAN:** usa a pasta FINAIS do FTP e a PRELIM se o ano ainda não tiver arquivo final (nº 7).
- **SIH:** vai até 6 meses depois de dez/2024, porque internações do fim do ano aparecem nos arquivos seguintes (nº 8, aguardando a equipe).
- **População:** usa as estimativas (tabela 6579) e os Censos 2010 (202) e 2022 (4709). Os anos de cada consulta são fixos, para a resposta não mudar quando o IBGE publicar anos novos (nº 11).

### Silver

**Pré-requisito:** a bronze completa em `data/bronze/` (seção acima). A silver não acessa a internet.

**Comando único** (na raiz do repositório), cerca de 45 s:

```bash
.venv/bin/python -m src.pipeline.silver
```

Também dá para rodar só algumas fontes: `python -m src.pipeline.silver sinan sih`. Cada fonte grava um Parquet em `data/silver/` e para com erro se a validação de qualidade falhar. Uma fonte com erro não impede as outras, e o comando termina com código ≠ 0. Rodar de novo sobrescreve os Parquets com o mesmo conteúdo.

| Fonte | Saída | Linhas | Grão | Tempo | O que a silver faz | Registro |
|---|---|---|---|---|---|---|
| CHIRPS | `chirps_mensal.parquet` | 1.632 | município × mês | ~7 s | média de chuva ponderada pela fração de cada pixel no município | nº 3–5 |
| INMET | `inmet_mensal.parquet` | 408 | estação × mês | ~2 s | hora UTC → UTC−3; -9999/vazio = ausente; `mes_valido` com ≥ 90% das horas | nº 15, 18 |
| SINAN | `sinan_mensal.parquet` | 1.632 | município × mês | ~1 s | residentes da RMB, confirmados, sem duplicidade, mês dos primeiros sintomas | nº 19 |
| SIH | `sih_mensal.parquet` | 1.632 | município × mês | ~33 s | residentes da RMB, CID principal A00–A09 e A27, AIH principal única, mês da internação | nº 8, 20 |
| Atlas | `atlas_eventos.parquet` | 18 | evento | < 1 s | RMB, COBRADE 12100/12200/12300, data do evento, danos humanos | nº 21 |
| População | `populacao_anual.parquet` | 136 | município × ano | < 1 s | estimativas e Censos como publicados; 2023 interpolado | nº 14, 17 |

Chaves: `cod_ibge` (7 dígitos) e `ano_mes` (`AAAA-MM`). Na população, `ano` no lugar de `ano_mes`. Os códigos de 6 dígitos do DATASUS viram 7 dígitos na silver. Meses sem caso ou sem internação entram com 0. Valores atípicos (regra de Tukey com 3·IQR) são **marcados** em colunas `*_atipic*` e nunca removidos (registro nº 22).

**Como conferir:** cada fonte imprime as linhas removidas em cada filtro. Com os 8 municípios, os números estão no [registro de decisões](docs/registro_decisoes.md), nº 32, e devem se repetir (os dos nº 5 e 14–22 foram medidos com 7). Os testes das funções de limpeza rodam com `.venv/bin/python -m pytest tests/`.

### Gold

**Pré-requisito:** a silver completa em `data/silver/`. A gold não acessa a internet.

```bash
.venv/bin/python -m src.pipeline.gold
```

Grava em `data/gold/` cada tabela em Parquet, o `dicionario_dados.csv` (tabela, coluna, tipo, descrição, origem) e o `mapa_hipoteses.csv` (hipótese → tabela → análise seguinte). Cada tabela para com erro se a validação falhar. Rodar de novo gera o mesmo arquivo (mesmo sha256).

| Tabela | Linhas | O que a gold faz | Registro |
|---|---|---|---|
| `h1_alagamento_leptospirose` | 1.632 (8 × 204) | faixa de chuva pelos percentis do mesmo mês do calendário; eventos do Atlas por mês; taxa de leptospirose por 100 mil hab. em t e t+1 | nº 13, 25–28 |
| `h3_estacao_chuvosa_leptospirose` | 136 (8 × 17) | soma da chuva de jan–mai e faixa entre os 17 anos do município; casos de leptospirose do ano civil e taxa por 100 mil hab. (H3) | nº 37–41 |
| `h3_chuva_extrema` | 2.040 (1.632 CHIRPS + 408 INMET) | faixa de chuva pelo mesmo mês do calendário; mês inválido do INMET sem faixa; período da H3 inicial (substituída) | nº 13, 29–31, 33 |
| `h3_resumo` | 22 | meses avaliados, extremos e proporção por unidade e período (H3 inicial) | nº 31, 33 |
| `validacao_chirps_inmet` | 408 (2 estações × 204) | CHIRPS do município ao lado da chuva medida na estação | nº 35, 36 |

**Como conferir:** a gold de H1 imprime a junção (18 eventos em 15 meses, 0 chaves sem par), a contagem por faixa (4/9/2/2 meses em cada município × mês do calendário) e o tamanho dos grupos de H1 (meses com desastre: 1 / 6 / 4 / 4 por faixa). A gold não compara as taxas: isso é a análise seguinte.

### Painel (apresentação da gold)

**Pré-requisito:** a gold completa em `data/gold/`. O painel não acessa a internet nem usa bibliotecas externas.

```bash
.venv/bin/python -m src.pipeline.painel
```

O comando leva menos de 1 s e grava `painel/dados.js` (não versionado). Depois basta abrir `painel/index.html` no navegador, com dois cliques. Os dados ficam num `.js`, e não num JSON, porque o navegador bloqueia a leitura de arquivos por `fetch` em páginas abertas direto do disco.

**O que ele mostra.** Uma tela só, sem rolagem. O primeiro capítulo, **Os dados**, mostra as fontes, o caminho bronze → silver → gold (arquivos, tamanho, tabelas) e quanto de cada fonte sobra para o recorte; os números vêm do manifesto da bronze, da silver e da gold. Os outros quatro usam uma linha do tempo de 2008 a 2024 em que cada coluna é um mês: chuva (satélite, colorida pela faixa), estação do INMET, desastres, leptospirose e doenças gastrointestinais (internações SUS, CID A00–A09), e mudam o que essa linha destaca:

| Capítulo | Linha do tempo | Gráfico do capítulo |
|---|---|---|
| Abertura | todas as faixas | a pergunta de pesquisa como título e a legenda, acima da linha do tempo |
| H3 | janeiro a maio de cada ano, chuva e leptospirose | chuva de jan–mai e taxa de leptospirose do ano, ano a ano, com os anos de estação acima do normal marcados |
| H1 | o mês do alagamento e o seguinte | taxa de leptospirose com e sem alagamento em cada faixa de chuva, com o tamanho de cada grupo |
| H2 | os 4 meses a partir de cada desastre | uma ficha por desastre, separando os graves ou repetidos dos isolados |

**Atalhos:** ← → trocam de capítulo, ↑ ↓ trocam de município, F abre em tela cheia e T troca entre tema claro e escuro (a escolha fica salva no navegador). Passar o mouse num mês mostra os números; clicar fixa o mês. Para mudar a ordem dos capítulos, reordene a lista `CAPITULOS` em `painel/painel.js`.

O painel só mostra os dados da gold e não faz teste estatístico. A única conta nova é a mediana da taxa no mesmo mês do calendário, por município, usada como "normal" nas fichas da H2 (ainda a registrar no registro de decisões). As cores foram conferidas para daltonismo e contraste nos dois temas.

---

## Status

- [x] Definição do tema e do recorte
- [x] Escolha e documentação dos datasets
- [x] Pergunta de pesquisa (justificativa do tema a escrever)
- [x] Hipóteses de pesquisa (versão inicial; revisão em discussão)
- [x] Camada bronze (coleta reexecutável)
- [x] Camada silver (limpeza, padronização e marcação de atípicos)
- [x] Validação CHIRPS × INMET (ver ressalvas no registro nº 35 e 36)
- [ ] Camada gold e dicionário de dados (H1, H2 e H3 prontas; H3 trocada em 2026-12-04, nº 41)
- [ ] Mapa hipótese → tabela gold (H1, H2 e H3 prontas)
- [ ] Registro de decisões (em dia até a silver)
- [x] Painel de apresentação da gold em [painel/](painel/) (H1, H2 e H3; ver [Painel](#painel-apresentação-da-gold))
- [ ] Notebook da gold (H2 em [notebooks/gold_h2.ipynb](notebooks/gold_h2.ipynb); [notebooks/gold_h3.ipynb](notebooks/gold_h3.ipynb) e [docs/bibliografia_h3.md](docs/bibliografia_h3.md) são da H3 inicial; falta o da nova H3)
- [ ] Fluxogramas

## Equipe

- Ana Alice Dias
- Caio Vasconcelos
- Yasmin Barata
