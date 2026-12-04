# CLAUDE.md

Contexto para o Claude Code trabalhar neste repositório. Responder e documentar sempre em **português (pt-BR)**.

## O projeto

Trabalho da disciplina de Ciência de Dados (6º semestre). Pesquisa orientada a dados paraenses, **Tema 2: Clima e águas**.
Equipe: Ana Alice Dias, Caio Vasconcelos e Yasmin Barata.

**Tema:** relação entre chuva e seus efeitos urbanos na Região Metropolitana de Belém (RMB): saúde (leptospirose, diarreia) e desastres (alagamentos, inundações).

O pipeline **termina na camada gold**: a gold deve deixar claro qual análise viria depois para cada hipótese. Testes estatísticos e modelos estão **fora do escopo**.

Além do pipeline, a equipe **precisa apresentar os dados da gold** (ex.: gráficos, notebook, app, Streamlit ou dashboard). **O formato ainda não foi decidido**: não presumir nem começar a apresentação sem a equipe definir como ela vai ser.

## Regra de trabalho: conferir tudo com o enunciado

O enunciado completo está em [docs/enunciado.md](docs/enunciado.md) e é **a régua do projeto**. A equipe constrói o projeto aos poucos, e **a cada entrega ou passo** o Claude deve:

1. Reler a parte do enunciado relacionada ao passo.
2. Dizer explicitamente se o que foi feito **está de acordo**, apontando o trecho do enunciado que sustenta isso.
3. Apontar o que **falta** ou o que **diverge** (inclusive o que o enunciado pede e ainda não foi feito), sem corrigir por conta própria quando for decisão da equipe.

O enunciado avalia **a qualidade das escolhas e a justificativa de cada uma**: sempre checar se a decisão tem justificativa registrada.

Documentos de referência:
- Enunciado (lauda): [docs/enunciado.md](docs/enunciado.md) — transcrição integral; os requisitos estão resumidos abaixo.
- Guia dos datasets (Google Doc): https://docs.google.com/document/d/1p4yyvHJ40BFNUMaAcRBqtXAfHNvRq3aH3amrBmDGPcY — descrição completa das 5 fontes (link, licença, colunas, limitações).
- [README.md](README.md): resumo público do projeto, decisões e status.

## Requisitos do enunciado (o que é avaliado)

1. **1 pergunta de pesquisa** com recorte espacial e temporal explícitos. *(ainda a definir)*
2. **≥ 2 datasets** públicos, de fontes distintas, citáveis, conectados no pipeline. Para cada um: fonte/órgão, link, data de acesso, licença, período, granularidade, volume (linhas × colunas), limitações.
3. **≥ 3 hipóteses** formuladas *antes* de explorar os dados, no formato: Hipótese | Variáveis | Dataset(s) | O que sustentaria | O que refutaria. Se mudarem, manter a versão inicial e explicar a revisão. *(ainda a definir)*
4. **Pipeline bronze → silver → gold reexecutável do zero** por alguém de fora, chegando à mesma gold.
   - Bronze: arquivo bruto sem alteração + fonte, data de coleta e formato registrados.
   - Silver: limpo, tipado, padronizado, chaves harmonizadas, validações de qualidade.
   - Gold: tabelas analíticas integrando os datasets + dicionário de dados + mapa hipótese → tabela.
5. **Apresentação dos dados da gold** (notebook, app, Streamlit ou dashboard, com gráficos). *(formato a definir)*
6. **Registro de decisões** ([docs/registro_decisoes.md](docs/registro_decisoes.md)): toda ação relevante (remover, imputar, converter, juntar, agregar, descartar coluna) começa com uma hipótese operacional escrita antes e verificada depois. Hipóteses erradas **ficam** no registro.

Também pedido no contexto do enunciado: **base bibliográfica mínima** (entra no documento de pesquisa). *(ainda não iniciada)*

Princípio do enunciado: "mínimos são pisos, não metas" — cada dataset/hipótese extra precisa de justificativa. Como usamos 5 datasets (+ população), **cada um precisa de justificativa explícita** para ter entrado.

### Entregáveis (4 partes)

1. **Documento de pesquisa**: tema e justificativa, pergunta, quadro de hipóteses, descrição dos datasets.
2. **Pipeline**: código das três camadas + instruções para reexecutar do zero.
3. **Gold documentada em um notebook**: tabelas finais, dicionário de dados, mapa tabela → hipótese.
4. **Registro de decisões**: hipóteses operacionais, incluindo as que não se confirmaram.

## Recorte e decisões já tomadas

- **Espaço:** 8 municípios da RMB — códigos em [src/pipeline/config.py](src/pipeline/config.py) (conferir na API de localidades do IBGE antes de fixar).
- **Tempo:** 2008–2024 (SIH começa em 2008; SINAN e Atlas consolidados até 2024).
- **Grão da gold:** município × mês → 8 × 204 = 1.632 linhas.
- **Chave de junção:** código IBGE 7 dígitos + `ano_mes`. DATASUS usa 6 dígitos → padronizar na silver.
- Chuva em **faixas** (abaixo do normal / normal / acima / extremo) relativas ao **mesmo mês** de outros anos.
- Saúde em **taxa por 100 mil hab.** → precisa de população municipal anual (IBGE/SIDRA: estimativas e Censo); essa fonte ainda não está listada entre os datasets.

## Datasets

| # | Dataset | Papel | Formato / acesso | Pontos de atenção |
|---|---|---|---|---|
| 1 | CHIRPS v3 (CHC/UCSB) | Chuva principal, por município | GeoTIFF mensal em data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/; zonal com geobr + exactextract (média ponderada por fração do pixel) | Estimativa; municípios pequenos têm poucos pixels |
| 2 | INMET A201 (Belém), A202 (Castanhal) | Validação do CHIRPS (tabela gold separada) e H3 inicial (frequência de meses extremos; substituída em 2026-12-04, registro nº 41) | Só os CSVs de A201/A202, lidos do ZIP anual por HTTP Range; CSV `;`, vírgula decimal, latin-1, 8 linhas de cabeçalho | Horário em UTC → converter p/ UTC−3; ausentes = -9999 ou vazio |
| 3 | SINAN Leptospirose | Casos confirmados | PySUS, `LEPTBR{ano}.dbc` | Colunas ID_MN_RESI, DT_SIN_PRI, CLASSI_FIN; subnotificação; muitos zeros em municípios pequenos |
| 4 | SIH AIH Reduzida | Internações A00–A09 e A27 | PySUS, `RDPA{aamm}.dbc` | Agregar por DT_INTER, não pelo mês do arquivo; MUNIC_RES; só SUS |
| 5 | Atlas Digital de Desastres (MIDR/S2iD) | Desastres hidrológicos | XLS/CSV exportado de atlasdigital.mdr.gov.br | Filtrar COBRADE de alagamento/inundação/enxurrada; poucos eventos; pré-2013 heterogêneo |

## Ambiente e estrutura

- Python 3.12, virtualenv em `.venv/` (`python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).
- `src/pipeline/{bronze,silver,gold}/` — código de cada camada; `config.py` centraliza recorte e caminhos.
- `data/{bronze,silver,gold}/` — **não versionado** (regenerado pelo pipeline). Só `data/bronze/manifest.csv` (dataset, arquivo, url, data_coleta, formato, sha256, linhas, colunas) entra no git.
- `notebooks/` — exploração e o notebook de documentação da gold.
- `docs/` — registro de decisões e demais documentos.

## Convenções

- Bronze nunca altera o arquivo baixado; cada download registra uma linha no manifesto com hash.
- Formato de saída de silver/gold: Parquet. Nomes de colunas em snake_case, português (`cod_ibge`, `ano_mes`, `chuva_mm`).
- Cada passo de limpeza/junção que envolva decisão deve virar uma linha no registro de decisões.
- Git: branch de trabalho `develop`, principal `main`. Commits no estilo gitmoji do yuricode (`:tada: init: ...`).
