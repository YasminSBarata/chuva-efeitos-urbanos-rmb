# Projeto de Ciência de Dados — Pesquisa orientada a dados paraenses

> Transcrição integral do enunciado (lauda) da disciplina. É a referência para conferir se cada etapa do projeto está de acordo. Não editar o conteúdo; observações da equipe ficam em outros documentos.

## Contexto e objetivo

Cada equipe vai iniciar uma pesquisa acadêmica orientada a dados sobre um tema da realidade paraense, levando o trabalho da pergunta de pesquisa até uma camada gold pronta para análise.

O projeto não pede a resposta final da pesquisa. Pede o começo bem feito: uma pergunta relevante, hipóteses que possam ser testadas, uma base bibliográfica mínima e dados organizados de forma confiável e reexecutável.

O tema de cada equipe é designado. Pergunta, recorte, fontes e ferramentas são escolhas da equipe. O que será avaliado é a qualidade dessas escolhas e a forma como cada uma foi justificada.

## Requisitos obrigatórios

Todo projeto precisa cumprir os cinco requisitos abaixo. Como cumprir cada um é decisão da equipe.

| Requisito | Mínimo exigido | Condição |
|---|---|---|
| Tema designado | 1 pergunta de pesquisa | Dentro do tema designado à equipe, com recorte no Pará: estado, região, município, bacia ou outro que a equipe defender |
| Datasets | 2 | Fontes públicas distintas, citáveis, que se conectem em algum ponto do pipeline |
| Hipóteses | 3 hipóteses iniciais | Testáveis com os dados escolhidos |
| Pipeline | Camadas bronze, silver e gold | Reexecutável do zero, da coleta até a gold |
| Notebook ou App ou Streamlit ou Dashboard | Dados da Camada gold | Apresentação de resultados (Ex: gráficos ou Dashboard) |

Os mínimos são pisos, não metas. Um terceiro dataset ou uma quarta hipótese só valem se a equipe souber dizer por que entraram.

## Temas por equipe

Cada equipe recebe um dos seis temas abaixo. O tema delimita o território da pesquisa; a pergunta, o recorte e as hipóteses dentro dele são da equipe.

| Equipe | Tema | O que cabe no tema |
|---|---|---|
| 1 | Desmatamento e uso da terra | Dinâmica do desmatamento, expansão agropecuária, áreas protegidas, regeneração |
| **2** | **Clima e águas** | **Chuvas, cheias e estiagens, nível dos rios, efeitos sobre cidades e produção** |
| 3 | Saúde e saneamento | Doenças e agravos, acesso a serviços de saúde, água, esgoto e resíduos |
| 4 | Educação básica | Desempenho, fluxo e evasão, infraestrutura escolar, desigualdades entre municípios |
| 5 | Mineração e economia municipal | Produção mineral, arrecadação, emprego e indicadores sociais dos municípios mineradores |
| 6 | Bioeconomia e produção agroextrativista | Açaí, cacau, castanha, pesca e outras cadeias: produção, renda e território |

A última coluna mostra a amplitude de cada tema, não uma lista de perguntas prontas.

## Pergunta de pesquisa e hipóteses

A pesquisa parte de uma única pergunta, com recorte espacial e temporal explícitos, e de pelo menos três hipóteses formuladas antes de a equipe explorar os dados.

As hipóteses nascem do conhecimento da equipe sobre o tema, não do que os dados já mostraram. Uma boa hipótese inicial:

- afirma algo que pode se mostrar falso;
- nomeia as variáveis envolvidas e a relação esperada entre elas;
- pode ser examinada com os datasets escolhidos;

Registrem cada hipótese neste formato:

| Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria |
|---|---|---|---|---|
| H1 | | | | |
| H2 | | | | |
| H3 | | | | |

Hipóteses podem mudar ao longo do projeto. Quando mudarem, mantenham a versão inicial e expliquem o que levou à revisão.

## Datasets

A equipe escolhe pelo menos dois datasets públicos, de fontes distintas, que juntos permitam examinar as hipóteses. Nenhuma fonte é obrigatória.

A escolha precisa responder a três perguntas:

1. Por que estes dados servem para a nossa pergunta, e o que eles não conseguem mostrar?
2. Em que os dois datasets se encontram: município, período, outra chave?
3. A granularidade e o período de cada um são compatíveis com as hipóteses?

Para cada dataset, documentem: fonte e órgão responsável, link, data de acesso, licença ou termos de uso, período coberto, granularidade, volume (linhas e colunas) e limitações conhecidas.

### Pontos de partida

A lista abaixo serve só para começar a busca. Fontes fora dela são bem-vindas, desde que públicas e citáveis.

| Assunto | Onde procurar |
|---|---|
| População, economia e produção municipal | IBGE (SIDRA), FAPESPA |
| Desmatamento e uso da terra | INPE (PRODES e DETER, no TerraBrasilis), MapBiomas |
| Clima e recursos hídricos | INMET, ANA (Hidroweb) |
| Saúde | DATASUS |
| Educação | INEP |
| Mineração | ANM (dados abertos) |
| Empresas, emprego e comércio exterior | Receita Federal (CNPJ), CAGED e RAIS, Comex Stat |
| Saneamento | SINISA (antigo SNIS) |
| Gestão pública e meio ambiente estadual | Portais de transparência e dados abertos do Governo do Pará e das prefeituras, SEMAS-PA |

## Pipeline: bronze, silver e gold

O pipeline leva os dois datasets da fonte original até uma camada gold em que cada hipótese tem os dados de que precisa para ser testada. O projeto termina na gold.

| Camada | Papel | O que precisa existir | Decisões que ficam com a equipe |
|---|---|---|---|
| Bronze | Guardar o dado como veio da fonte | Arquivos brutos sem alteração, com fonte, data de coleta e formato registrados | Como coletar de forma reexecutável; como organizar e versionar os arquivos |
| Silver | Tornar o dado confiável | Dados limpos, tipados e padronizados, com chaves harmonizadas entre os dois datasets e validações de qualidade | O que conta como duplicata, erro ou valor atípico; o que fazer com valores ausentes; quais colunas manter |
| Gold | Deixar o dado pronto para responder à pergunta | Tabelas analíticas que integram os dois datasets, com dicionário de dados, e a indicação de qual tabela atende a cada hipótese | Qual o grão de cada tabela; quais agregações, métricas e indicadores derivar |

As ferramentas são livres: Python, SQL, Spark, Databricks Free, DuckDB ou outra que a equipe justificar. A exigência é que alguém de fora consiga reexecutar o pipeline do zero e chegar à mesma gold.

Testes estatísticos, modelos e dashboards estão fora do escopo. A gold deve deixar claro qual análise viria em seguida para cada hipótese, sem executá-la.

## Registro de decisões

Toda ação relevante no pipeline começa com uma hipótese sobre os dados, escrita antes de a ação ser executada e verificada depois.

Remover registros, preencher valores ausentes, converter unidades, juntar tabelas, agregar ou descartar uma coluna são ações desse tipo. Para cada uma, a equipe declara o que acredita ser verdade, verifica nos dados e só então decide.

Essas hipóteses operacionais são diferentes das hipóteses de pesquisa: tratam do comportamento dos dados, não do fenômeno estudado.

| Nº | Camada | Ação considerada | Hipótese da ação (acreditamos que… porque…) | Como verificamos | Resultado | Decisão tomada | Alternativa descartada |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

Hipóteses que se mostraram erradas ficam no registro. Uma decisão revista com base em evidência vale mais do que uma decisão certa sem justificativa.

## Entregáveis

A entrega tem quatro partes, que juntas permitem a outra pessoa entender a pesquisa e refazer o caminho até a gold.

1. **Documento de pesquisa**: tema e justificativa, pergunta de pesquisa, quadro de hipóteses e descrição dos datasets.
2. **Pipeline**: repositório ou notebooks com o código das três camadas e as instruções para reexecutar do zero.
3. **Camada gold documentada em um notebook**: as tabelas finais, o dicionário de dados e o mapa de qual tabela atende a qual hipótese.
4. **Registro de decisões**: a tabela de hipóteses operacionais, incluindo as que não se confirmaram.
