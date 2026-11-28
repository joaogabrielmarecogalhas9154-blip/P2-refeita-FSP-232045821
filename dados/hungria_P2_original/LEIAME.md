# Dados da Hungria (P2 original, não usados nesta versão)

**Estes dados foram coletados para a primeira P2 e não são usados na P2 refeita.** Nenhuma tabela, figura ou número do artigo `artigo/232045821_P2_refeita_FSP.pdf` sai desta pasta, e nenhum script da P2 refeita lê estes arquivos.

## Por que estão aqui

Na distribuição original da P2, o conjunto da matrícula 232045821 era Hungria, Camaçari/BA e Barreiras/BA. A primeira P2 comparou os dois municípios com os governos locais da Hungria (*Dependência de transferências, autonomia fiscal e efeito flypaper: Barreiras e Camaçari (BA) e os governos locais da Hungria (2016–2025)*).

O comando do "Refazer P2" pede:

- tema livre dentro da disciplina;
- o estudo bibliométrico no formato de Baker, Larcker e Wang (2022);
- um objeto empírico com dados reais.

Ele não exige um país. A P2 refeita estuda a repartição da cota-parte do IBS entre os 417 municípios da Bahia, com Barreiras e Camaçari em destaque. A Hungria não tem um nível intermediário de governo que reparta um imposto próprio com os municípios, que é o que a pergunta examina, por isso ficou fora da análise. A explicação está na Seção 3.2 do artigo e em `documentacao/registro_alteracoes.md`.

Os arquivos foram mantidos para que se veja o que foi coletado antes e para que a mudança de recorte fique rastreável.

## Origem

Os arquivos são cópias sem alteração do repositório da P2 original: <https://github.com/joaogabrielmarecogalhas9154-blip/P2-FSP-232045821>, versão `1999bd0`, de 25/10/2026.

As planilhas da Hungria herdadas da P1 (`Hungria_2014_2023.xlsx` e `P1_FSP_Q1_Q2_Teoria_Hungria (1).xlsx`) continuam no repositório original, em `data/original/P1_anterior/`.

## Conteúdo

| Arquivo | Caminho no repositório original | O que é |
|---|---|---|
| `brutos/eurostat_gov_10a_main_HU.csv` | `data/raw/` | Receitas, despesas e saldos do governo geral (S13) e dos governos locais (S1313), Eurostat `gov_10a_main`, 2012–2025 |
| `brutos/eurostat_gov_10a_exp_HU.csv` | `data/raw/` | Despesa por função (COFOG), Eurostat `gov_10a_exp` |
| `brutos/eurostat_gov_10a_taxag_HU.csv` | `data/raw/` | Receita tributária por tipo de imposto, Eurostat `gov_10a_taxag` |
| `brutos/eurostat_prc_hicp_aind_HU.csv` | `data/raw/` | Índice harmonizado de preços (HICP), média anual, Eurostat `prc_hicp_aind` |
| `brutos/wdi_hungria_brasil_bruto.csv` | `data/raw/` | PIB, população e câmbio da Hungria e do Brasil, Banco Mundial (WDI) |
| `brutos/wdi_metadados_indicadores.csv` | `data/raw/` | Definição e fonte de cada indicador do WDI |
| `brutos/log_coleta_hungria.csv` | `data/raw/` | Registro da coleta: indicador, situação e anos com dado |
| `tratados/tratado_hungria.csv` | `data/tratados/` | Painel anual dos governos locais da Hungria (2012–2025), em milhões de HUF, % do PIB e HUF de 2025 por habitante |
| `tratados/hungria_cofog_local.csv` | `data/tratados/` | Despesa dos governos locais por função (COFOG) |
| `tratados/indicadores_hungria.csv` | `resultados/` | Indicadores usados na primeira P2 (despesa e receita locais em % do PIB, peso das transferências e dos impostos) |
| `comparacao_P1_P2_hungria.csv` | `data/registro_alteracoes/` | Comparação entre os valores da P1 e os da primeira P2 |
| `dicionario_hungria.csv` | `docs/dicionario_variaveis.csv` (linhas da Hungria) | Definição, fonte, unidade, cobertura e transformação de cada variável |
| `codigo/coleta_hungria.py`, `codigo/tratamento_hungria.py`, `codigo/config.py` | `codigo/` | Scripts que geraram os arquivos acima |

## Observação sobre os scripts

Os scripts foram copiados para consulta. Eles esperam a estrutura de pastas do repositório original (`data/raw/`, `data/tratados/`) e devem ser rodados lá. Não fazem parte da reprodução da P2 refeita descrita no `README.md` principal.
