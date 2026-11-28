# P2 refeita – Finanças do Setor Público (UnB, CCA0169, 2026.2)

**Da produção à população: a repartição da cota-parte do IBS e os municípios da Bahia**

João Gabriel Maréco Galhas · Matrícula **232045821** · Prof. Lucas Oliveira Gomes Ferreira

- **Artigo:** [`artigo/232045821_P2_refeita_FSP.pdf`](artigo/232045821_P2_refeita_FSP.pdf). A versão editável em Word é [`artigo/232045821_P2_refeita_FSP.docx`](artigo/232045821_P2_refeita_FSP.docx), com o mesmo texto; o PDF é gerado a partir dela.
- **Trabalho anterior:** a P2 original do autor sobre Barreiras, Camaçari e a Hungria: <https://github.com/joaogabrielmarecogalhas9154-blip/P2-FSP-232045821> (versão `1999bd0`, de 25/10/2026, corrigida pelo professor). Ela partiu da P1 de João Paulo Cortes da Cunha Dutra (241021838): <https://github.com/Jhons777/P1-Finan-as-do-Setor-Publico---Jo-o-Paulo-Cortes-Da-Cunha-Dutra-241021838>.
- **Hungria:** os dados da Hungria coletados para a primeira P2 estão em [`dados/hungria_P2_original/`](dados/hungria_P2_original/LEIAME.md), separados e sem uso. O comando do "Refazer P2" não exige país, e nenhuma tabela, figura ou número do artigo sai dessa pasta.
- **O que mudou em relação à P2 original e à correção:** [`documentacao/registro_alteracoes.md`](documentacao/registro_alteracoes.md) e [`documentacao/resposta_correcao.md`](documentacao/resposta_correcao.md).

## O estudo em uma frase

O artigo aplica a regra de partilha do IBS (EC 132/2023: 80% população, 10% educação, 5% meio ambiente e 5% partes iguais) ao montante da cota-parte do ICMS de 2025 dos 417 municípios baianos, em quatro cenários para os critérios que dependem de lei estadual. Mede quem ganha, quem perde e quanto muda a desigualdade, com destaque para Barreiras e Camaçari. Com um painel de 2016 a 2025, mostra que o vínculo entre a cota e o PIB (elasticidade de 0,8) é estável na década e desaparece com a regra nova. O painel também mostra que o gasto corrente acompanha o FPM e, fora de cinco casos extremos, a cota do ICMS.

## Organização

```
├── artigo/              artigo em PDF e em Word (nomeados pela matrícula)
├── bibliometria/        estudo bibliométrico (bibliometrix, R)
│   ├── bibliometria.R          script
│   ├── scopus_reparticao.bib   exportação da Scopus (15/11/2026, 481 registros)
│   ├── resultados_bibliometria/  saídas do R: log, sessionInfo, base .rds, tabelas, produção anual, triagem
│   ├── tabelas/                Tabela 1 do artigo (LaTeX)
│   └── figuras/                Figura 1 do artigo
├── codigo/              scripts em Python (ordem abaixo)
├── dados/
│   ├── original/        DADOS ORIGINAIS: base tratada do trabalho anterior (Barreiras e Camaçari, 2014–2025)
│   ├── brutos/          DADOS BRUTOS ATUALIZADOS: como baixados das fontes (Siconfi, IBGE, IMED) + log da coleta
│   ├── tratados/        DADOS TRATADOS: base municipal 2024–2025, simulação 2025, trajetória dos dois municípios
│   └── hungria_P2_original/  dados da Hungria coletados para a primeira P2; NÃO usados nesta versão (ver LEIAME)
├── resultados/          tabelas (CSV), figuras e resumo dos números do artigo
└── documentacao/        dicionário de variáveis, registro das alterações, respostas à correção e ao parecer,
                         conferência das referências e dos números
```

## Como reproduzir

Requisitos: Python 3.10 ou superior, com `pip install -r requirements.txt`, e R com o pacote `bibliometrix` (o script instala o que faltar). Para regerar o PDF a partir do Word, também são necessários o pandoc 3 e o TeX Live com LuaLaTeX. Rode os comandos na raiz do repositório:

| Passo | Comando | O que faz | Saída |
|---|---|---|---|
| 1a | `python codigo/coleta_bahia.py` | Baixa a DCA Anexo I-C de 2024 e 2025 dos 417 municípios (Siconfi), o RREO Anexo 03 de quem não entregou a DCA e as tabelas 6579, 4714 e 5938 do IBGE. Leva de 30 a 45 minutos; os dados já baixados estão em `dados/brutos/`, então este passo é opcional. | `dados/brutos/` |
| 1b | `python codigo/coleta_painel.py` (ou o notebook `codigo/P2R_coleta_painel_colab.ipynb` no Colab) | Painel complementar: DCA I-C de 2016 a 2023, DCA I-D (despesas) de 2016 a 2025, população e PIB de cada ano, regiões imediatas e malha municipal do IBGE. Leva de 40 a 90 minutos; opcional, pelo mesmo motivo. | `dados/brutos/painel/` |
| 2 | `python codigo/tratamento.py` | Monta a base municipal de 2024–2025: contas da DCA (ou do RREO), população, área, PIB, valor adicionado por setor e IMED. | `dados/tratados/base_municipios_2024_2025.csv` |
| 3 | `python codigo/simulacao_ibs.py` | Simula os cenários A a D. Calcula Gini, Theil, p90/p10, ganhadores e perdedores e a desvinculação entre cota e PIB. Roda as regressões (MQO com HC1, regressão na mediana com bootstrap, Cook e VIF), a robustez (2024, sem saltos, montante) e a transição. | `resultados/tabela4` a `tabela8`, `desvinculacao_producao_cota.csv`, `sensibilidade_montante.csv`, `transicao_*.csv`, `resumo_numeros.json` e `dados/tratados/simulacao_municipios_2025.csv` |
| 4 | `python codigo/painel.py` | Painel 2016–2025. Calcula a concentração e a elasticidade cota–PIB por ano e a equação (3), que relaciona gasto, cota, FPM e PIB com efeitos fixos e erros agrupados. Gera o mapa (Figura 4). | `dados/tratados/painel_municipios_2016_2025.csv`, `resultados/painel_*.csv`, `resultados/figura6_mapa_cenario_A.png` |
| 5 | `python codigo/figuras.py` | Gera as Figuras 2, 3 (desvinculação), 5 e 6 e a trajetória de 2016–2025. | `resultados/figura*.png` e `dados/tratados/trajetoria_barreiras_camacari.csv` |
| 6 | `python codigo/confere_numeros.py` | Confere 122 números do artigo contra os resultados dos passos 3 a 5. | `documentacao/conferencia_numeros.csv` |
| 7 | No RStudio: abrir `bibliometria/bibliometria.R`, *Session > Set Working Directory > To Source File Location*, *Source* | Estudo bibliométrico (Tabela 1 e Figura 1). | `bibliometria/resultados_bibliometria/`, `tabelas/` e `figuras/` |
| 8 | `python codigo/confere_referencias.py artigo/232045821_P2_refeita_FSP.docx documentacao/` | Tabela de conferência das referências: tipo, DOI e seções em que cada uma é citada. | `documentacao/conferencia_referencias.csv` |
| 9 | `python codigo/gera_pdf.py artigo/232045821_P2_refeita_FSP.docx artigo/` | Gera o PDF a partir do Word. | `artigo/232045821_P2_refeita_FSP.pdf` |

Os passos 2 a 6 levam poucos minutos; o bootstrap da regressão na mediana e as regressões do painel são os mais demorados.

## Fontes

| Dado | Fonte | Endereço |
|---|---|---|
| Cota-parte do ICMS, receitas correntes, tributárias, ISS e FPM (DCA Anexo I-C; RREO Anexo 03) e despesas (DCA Anexo I-D) | Tesouro Nacional – Siconfi | <https://apidatalake.tesouro.gov.br/ords/siconfi/tt/> |
| População estimada (6579), Censo 2022 com área (4714), PIB e valor adicionado por setor (5938) | IBGE – SIDRA | <https://sidra.ibge.gov.br> |
| Regiões imediatas e malha municipal | IBGE – API de localidades e de malhas | <https://servicodados.ibge.gov.br/api/docs> |
| Índice de Melhoria da Educação (IMED), ano-base 2025, resultado definitivo | Secretaria da Educação da Bahia | [PDF da portaria](https://www.ba.gov.br/educacao/sites/site-sec/files/2026-10/RESULTADO%20DEFINITIVO%20IMED%20-%20ANO%20BASE%202025.SETEMBRO.26.pdf) |
| Artigos para o estudo bibliométrico | Scopus (busca em 15/11/2026) | <https://www.scopus.com> |
| Série 2016–2025 de Barreiras e Camaçari, em reais de 2025 (IPCA) | Trabalho anterior (`dados/original/`), a partir do Siconfi e do IBGE | — |

Valores monetários: a simulação compara valores dentro do mesmo ano, em reais correntes. A trajetória de 2016–2025 e o painel estão em reais de 2025, corrigidos pela média anual do IPCA (`dados/original/deflator_ipca.csv`). Nenhum dado ausente é substituído por zero; os casos estão listados no registro das alterações.
