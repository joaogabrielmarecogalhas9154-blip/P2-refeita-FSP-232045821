# Dicionário de variáveis

Todas as bases estão em `dados/tratados/`. Versão em planilha: `dicionario_variaveis.csv`.


## `base_municipios_2024_2025.csv`

| Variável | Definição | Unidade | Fonte | Período | Ausentes | Transformação |
|---|---|---|---|---|---|---|
| `cod_ibge` | Código IBGE do município (7 dígitos) | código | IBGE, API de localidades | — | — | — |
| `municipio` | Nome do município | texto | IBGE | — | — | — |
| `ano` | Exercício das receitas e da população | ano | — | 2024, 2025 | — | — |
| `fonte_receita` | Demonstrativo de onde vieram as receitas | texto | Siconfi | 2024–2025 | 'sem dados' quando nem DCA nem RREO foram entregues (Anagé, 2025) | DCA Anexo I-C; RREO Anexo 03 para quem não entregou a DCA |
| `cota_icms` | Cota-parte do ICMS recebida (conta 1.7.2.1.50.0.0; no RREO, linha Cota-Parte do ICMS) | R$ correntes | Tesouro Nacional, Siconfi (DCA I-C, Receitas Brutas Realizadas; RREO 03, total dos últimos 12 meses) | 2024–2025 | NaN, nunca zero; município sem dado sai da simulação do ano | valor bruto, antes da dedução do FUNDEB |
| `rec_corrente` | Receita corrente bruta (conta 1.0.0.0.00.0.0; no RREO, RECEITAS CORRENTES (I)) | R$ correntes | Siconfi | 2024–2025 | NaN | — |
| `rec_tributaria` | Impostos, taxas e contribuições de melhoria (conta 1.1.0.0.00.0.0) | R$ correntes | Siconfi | 2024–2025 | NaN | — |
| `iss` | Impostos sobre serviços (conta 1.1.1.4.51.0.0) | R$ correntes | Siconfi | 2024–2025 | NaN | — |
| `fpm` | Cota-parte do FPM (conta 1.7.1.1.51.0.0) | R$ correntes | Siconfi | 2024–2025 | NaN | — |
| `populacao` | População residente estimada | habitantes | IBGE, SIDRA, tabela 6579 | 2024–2025 | — | — |
| `area_km2` | Área da unidade territorial | km² | IBGE, SIDRA, tabela 4714 (Censo 2022) | 2022 | — | — |
| `imed` | Índice de Melhoria da Educação (IMED), resultado definitivo; soma 18 no estado | índice | SEC-BA, Portaria do IMED, ano-base 2025, Anexo Único | ano-base 2025 | — | transcrito do PDF oficial (dados/brutos/imed); conferidos 417 municípios e soma 18 |
| `pib_2023_mil` | PIB a preços correntes | R$ mil | IBGE, SIDRA, tabela 5938 | 2023 | — | — |
| `pib_pc_2023` | PIB de 2023 por habitante | R$ | IBGE | 2023 | — | pib_2023_mil × 1.000 / população do ano |
| `va_total_2021_mil; va_agro_2021_mil; va_industria_2021_mil; va_servicos_2021_mil; va_adm_publica_2021_mil` | Valor adicionado bruto total e por setor | R$ mil | IBGE, SIDRA, tabela 5938 | 2021 (último ano com valor por setor na tabela) | — | — |
| `part_industria; part_agro` | Participação da indústria e da agropecuária no valor adicionado | proporção (0–1) | IBGE | 2021 | — | va_setor / va_total |
| `setor_maior_peso` | Setor com maior valor adicionado entre agropecuária, indústria, serviços e administração pública | categoria | IBGE | 2021 | — | maior dos quatro valores |
| `cota_pc` | Cota-parte do ICMS por habitante | R$/hab. | Siconfi e IBGE | 2024–2025 | NaN | cota_icms / populacao |

## `simulacao_municipios_2025.csv`

| Variável | Definição | Unidade | Fonte | Período | Ausentes | Transformação |
|---|---|---|---|---|---|---|
| `cota_ibs_A … cota_ibs_D` | Cota simulada pela regra do IBS em cada cenário | R$ correntes de 2025 | elaboração própria | 2025 | — | s_i = wP·P_i/ΣP + wE·IMED_i/ΣIMED + wA·A_i/ΣA + wI/N; C_i^IBS = s_i·M, com M = soma da cota observada |
| `var_A_pct … var_D_pct` | Variação da cota com a regra do IBS | % | elaboração própria | 2025 | — | 100·(C^IBS/C − 1) |
| `var_A_rc_pct … var_D_rc_pct` | Variação da cota em proporção da receita corrente | % da receita corrente | elaboração própria | 2025 | — | 100·(C^IBS − C)/RC |
| `delta_A; delta_A_pc` | Variação absoluta da cota no cenário A, total e por habitante | R$; R$/hab. | elaboração própria | 2025 | — | C^IBS − C; (C^IBS − C)/P |
| `rank_cota_pc` | Posição do município na cota por habitante (1 = maior) | posição | elaboração própria | 2025 | — | ordenação decrescente de cota_pc |

## `trajetoria_barreiras_camacari.csv`

| Variável | Definição | Unidade | Fonte | Período | Ausentes | Transformação |
|---|---|---|---|---|---|---|
| `rec_icms_cota_real; rec_corrente_real; rec_tributaria_real; rec_fpm_real` | Cota do ICMS, receita corrente, receita tributária e FPM de Barreiras e Camaçari | R$ de 2025 | base do trabalho anterior (dados/original/tratado_municipios.csv), Siconfi DCA | 2016–2025 | — | deflator: média anual do IPCA, ano-base 2025 (dados/original/deflator_ipca.csv) |
| `cota_ibs_A_2025` | Cota simulada no cenário A | R$ de 2025 | elaboração própria | 2025 | vazio nos demais anos | — |

## `painel_municipios_2016_2025.csv`

| Variável | Definição | Unidade | Fonte | Período | Ausentes | Transformação |
|---|---|---|---|---|---|---|
| `cod_ibge; municipio; ano; cod_regiao_imediata; regiao_imediata; cod_regiao_intermediaria` | Identificação do município, do ano e das regiões do IBGE | código / texto | IBGE, API de localidades | 2016–2025 | — | — |
| `cota_icms; fpm` | Cota-parte do ICMS e do FPM: soma das contas de nível mais alto identificadas por código e rótulo | R$ correntes | Siconfi, DCA Anexo I-C (Receitas Brutas Realizadas) | 2016–2025 | NaN quando a DCA não foi entregue ou declarou as transferências só de forma agregada (36, 12 e 18 municípios em 2016, 2017 e 2018); em 2024–2025, completado com o RREO | codigo/rubricas_receita.py atravessa os ementários de 2018 e 2022 |
| `rec_corrente; rec_tributaria` | Receita corrente e receita de impostos, taxas e contribuições de melhoria | R$ correntes | Siconfi, DCA Anexo I-C | 2016–2025 | NaN | conta exata da hierarquia (1.0 e 1.1) |
| `desp_corrente; desp_capital` | Despesas correntes e de capital empenhadas | R$ correntes | Siconfi, DCA Anexo I-D (Despesas Empenhadas) | 2016–2025 | NaN | conta exata da hierarquia (3.0 e 4.0) |
| `populacao; pop_fonte` | População e sua origem | habitantes | IBGE, SIDRA 6579 e 4714 | 2016–2025 | 2022 = Censo; 2023 = média entre o Censo 2022 e a estimativa de 2024 | — |
| `pib_mil` | PIB a preços correntes | R$ mil | IBGE, SIDRA 5938 | 2016–2023 | NaN em 2024–2025 (ainda não publicado) | — |
| `*_pc_real; pib_pc_real` | Variáveis por habitante em reais de 2025 | R$ de 2025 por habitante | elaboração própria | 2016–2025 | NaN | valor × fator do IPCA (dados/original/deflator_ipca.csv) / população |

## Endereços das fontes

- Siconfi (DCA e RREO): <https://apidatalake.tesouro.gov.br/ords/siconfi/tt/>
- IBGE SIDRA: <https://sidra.ibge.gov.br> (tabelas 6579, 4714 e 5938)
- IBGE localidades e malhas: <https://servicodados.ibge.gov.br/api/docs>
- IMED, ano-base 2025 (SEC-BA): <https://www.ba.gov.br/educacao/sites/site-sec/files/2026-10/RESULTADO%20DEFINITIVO%20IMED%20-%20ANO%20BASE%202025.SETEMBRO.26.pdf>
- Base do trabalho anterior: `dados/original/` (ver o README dessa pasta)
