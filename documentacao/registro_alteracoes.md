# Registro das alterações

Este registro compara a P2 refeita com o trabalho anterior e lista as correções feitas depois da correção do professor.

## 1. Ponto de partida

- **Trabalho anterior:** a P2 original do autor, *Dependência de transferências, autonomia fiscal e efeito flypaper: Barreiras e Camaçari (BA) e os governos locais da Hungria (2016–2025)*. Ela foi corrigida pelo professor na versão de referência `1999bd0` (<https://github.com/joaogabrielmarecogalhas9154-blip/P2-FSP-232045821>). Essa P2, por sua vez, partia da P1 de João Paulo Cortes da Cunha Dutra (241021838): <https://github.com/Jhons777/P1-Finan-as-do-Setor-Publico---Jo-o-Paulo-Cortes-Da-Cunha-Dutra-241021838>.
- **Comando novo do professor ("Refazer P2"):**
  - tema livre dentro da disciplina;
  - estudo bibliométrico com o bibliometrix nas duas primeiras páginas, no formato de Baker, Larcker e Wang (2022);
  - objeto empírico com dados reais.

  O comando não exige um país, e por isso a Hungria saiu.

- **Dados da Hungria:** os arquivos coletados para a primeira P2 (Eurostat e Banco Mundial, 2012–2025: brutos, painel tratado, indicadores, comparação com a P1, dicionário e scripts) foram copiados sem alteração para `dados/hungria_P2_original/`. Ficam apenas como registro do que foi coletado antes: não entram em nenhuma tabela, figura ou número do artigo, e nenhum script da P2 refeita os lê. A Seção 3.2 do artigo explica a exclusão.

## 2. Dados

| | P2 original | P2 refeita |
|---|---|---|
| Unidades | Barreiras e Camaçari | Os 417 municípios da Bahia, com Barreiras e Camaçari em destaque |
| Período | 2014–2025 (painel) | 2025 (simulação), 2024 (robustez) e 2016–2025 (trajetória dos dois municípios) |
| Receitas | Siconfi, DCA | Siconfi, DCA Anexo I-C; RREO Anexo 03 para quem não entregou a DCA |
| Outras fontes | IBGE (PIB, população, Censo 2022, IPCA); Eurostat e Banco Mundial (Hungria) | IBGE (tabelas 6579, 4714 e 5938); IMED ano-base 2025 (SEC-BA) |

**Dados originais.** A base tratada da P2 está em `dados/original/` (`tratado_municipios.csv` e `deflator_ipca.csv`), sem alteração. Ela serve à trajetória de 2016–2025 da Figura 3, em reais de 2025 pela média anual do IPCA.

**Dados brutos novos.** Ficam em `dados/brutos/`, como foram baixados em 15/11/2026; o arquivo `log_coleta.csv` registra cada consulta. O IMED foi transcrito do PDF oficial da SEC-BA para `dados/brutos/imed/`; a conferência dá 417 municípios e soma igual a 18.

**Dados ausentes.** Nenhum valor ausente foi substituído por zero.

| Município | Ano | Situação | Tratamento |
|---|---|---|---|
| Caetité | 2024 e 2025 | Sem DCA | Receitas do RREO Anexo 03 |
| Saubara | 2024 | Sem DCA | Receitas do RREO Anexo 03 |
| Antônio Gonçalves | 2025 | Sem DCA | Receitas do RREO Anexo 03 |
| Itanhém | 2025 | Sem DCA | Receitas do RREO Anexo 03 |
| Anagé | 2025 | Sem DCA e sem RREO | Fica fora da simulação de 2025 (416 municípios). Em 2024, sua cota foi 0,09% do montante. |

**Possíveis erros de registro.** Seis municípios têm, em 2025, cota abaixo de 0,6 ou acima de 1,6 vez a de 2024: Carinhanha, Conceição do Jacuípe, Entre Rios, Gentio do Ouro, Ribeira do Amparo e Várzea Nova. Eles ficam na análise principal e saem no teste de robustez (Seção 4.6).

**Quebras e limites das séries.** Na tabela 5938 do SIDRA, o valor adicionado por setor só existe até 2021; o PIB vai até 2023. Por isso o artigo usa o PIB de 2023 e as participações setoriais de 2021. A população de 2024 e 2025 é estimativa do IBGE, e a de 2022 vem do Censo.

## 3. Análise

| P2 original | P2 refeita |
|---|---|
| Pergunta sobre a medida da dependência e o efeito flypaper em dois municípios | Pergunta sobre a regra de partilha: como a troca do valor adicionado pela população redistribui a cota-parte |
| Regressões em painel com 20 observações (dois municípios × dez anos), erros HC1 | Simulação estática para 416 municípios em quatro cenários (A a D), Gini e Theil ponderados, p90/p10, regressões descritivas em corte transversal (MQO com HC1, MQO sem a cauda, MQO em log e regressão na mediana com bootstrap), distância de Cook e VIF |
| Comparação com os governos locais da Hungria | Sem país (comando novo); comparação com a literatura internacional sobre fórmulas de partilha. Os dados da Hungria coletados antes estão em `dados/hungria_P2_original/`, sem uso |

## 4. Respostas à correção do professor

Ver `resposta_correcao.md`. Em resumo:

1. O texto passou a separar classificação contábil, critério de repartição, origem econômica e autonomia decisória (Seção 2.1).
2. O indicador sem a cota do ICMS virou cenário de sensibilidade (Seção 4.7 e Conclusão).
3. Barreiras e Camaçari são tratados como casos ilustrativos, sem inferência sobre mecanismos (Seção 4.4 e Conclusão).
4. O painel de 20 observações saiu.
5. O bibliometrix foi rodado no R. O log e o `sessionInfo` estão em `bibliometria/resultados_bibliometria/`, e a Figura 1 do artigo é a saída do R.

## 5. Correções feitas na revisão de 25/11/2026

**Texto**

- A Seção 2.1 ganhou o parágrafo das quatro dimensões.
- Foram reescritos o último parágrafo da Discussão e o terceiro ponto da Conclusão.
- A Seção 4.4 passou a abrir dizendo que os dois municípios são casos ilustrativos.
- A linguagem causal foi suavizada em três frases:
  - "é provável que se converta em gasto" virou uma expectativa da literatura, não testada aqui;
  - "a expansão agrícola trouxe" virou "a cota mais que dobrou em termos reais";
  - "deve mudar o padrão do gasto" virou "pode mudar".
- Saiu da Conclusão a comparação "fronteira agrícola × polo industrial" baseada em dois casos.

**Bibliometria**

- A contagem do R aponta 4 artigos sobre Brasil e critérios, e não 3. O texto agora registra os quatro e explica por que a leitura dos resumos deixa três: o quarto só cita o Brasil numa comparação internacional.
- A nota da Tabela 1, que tinha sumido da versão em Word, voltou e agora informa as versões do bibliometrix e do R.
- A Figura 1 foi substituída pela figura gerada no R.

**Reprodução dos números.** Os scripts foram reescritos a partir dos dados brutos. Os números conferidos (122 na versão final) estão em `conferencia_numeros.csv`. Cinco células das tabelas mudaram na última casa decimal:

| Tabela | Célula | Antes | Depois |
|---|---|---|---|
| 6 | Faixa de 10 a 20 mil, variação no cenário D | 27,8 | 27,9 (valor 27,85) |
| 7 | Coluna (1), constante | 12.852,3 | 12.852,6 |
| 7 | Coluna (1), IND | 781,1 | 781,0 |
| 7 | Coluna (1), AGRO | −52,0 | −52,1 |
| 7 | Coluna (2), constante | 5.374,8 | 5.375,0 |

Nenhuma conclusão muda. Os erros-padrão, a significância e as colunas (3) e (4) coincidem com a versão anterior.

**Referências**

- Foi retirado o ano repetido em seis documentos.
- IBGE, Tesouro Nacional e SEFAZ-BA receberam local, editora e ano.
- A tabela de conferência está em `conferencia_referencias.csv`: 107 referências, sendo 91 artigos de periódico, todos citados no texto, e 16 documentos.

**Figuras e PDF**

- As Figuras 2 a 4 são agora geradas por `codigo/figuras.py`.
- O PDF passou a ser gerado do Word por `codigo/gera_pdf.py`, e o sumário foi atualizado.

## 6. Revisão de 27/11/2026

- **Referencial (Seção 2.3):**
  - o parágrafo sobre arrecadação e efeito flypaper passou a informar o método e o tamanho do efeito de cada estudo (Hesse, Japão, Chile, São Paulo) e a discutir por que os resultados divergem;
  - entrou um parágrafo que liga a literatura às escolhas do desenho: medidas de desigualdade, teste com os dados de 2024 e cuidado com o critério populacional.
- **Metodologia e robustez:** a simulação foi refeita com montante 10% menor e 10% maior (`resultados/sensibilidade_montante.csv`). Os municípios que ganham ficam entre 334 e 365, e o Gini da cota por habitante não muda.
- **Limitações:** o seguro-receita foi acrescentado.
- **Histórico (Seção 2.1):** o texto registra que a cota segue o valor adicionado desde o Decreto-Lei n.º 1.216/1972, critério mantido pela Constituição de 1988. O IBS é a primeira regra que retira a produção da fórmula.
- **Desvinculação (Seção 4.2, Figura 3):** a elasticidade da cota por habitante ao PIB por habitante cai de 0,80 para −0,04. Os 10% de municípios mais ricos, com 41% da população, passam de 57% para 39% da cota.
- **Painel 2016–2025:**
  - Coleta complementar (`codigo/coleta_painel.py`, 27/11/2026): DCA I-C de 2016–2023, DCA I-D de 2016–2025, população, PIB, regiões e malha do IBGE.
  - Resultados (`codigo/painel.py`):
    - Gini da cota entre 0,39 e 0,42 de 2016 a 2023, caindo para 0,36 e 0,34 com a LC 53/2022;
    - elasticidade estável entre 0,78 e 0,89;
    - equação (3) com efeitos fixos e erros agrupados (nova Seção 4.6 e Tabela 9; hipótese H5).
  - Isso responde também à crítica da correção sobre a dependência serial: os erros são agrupados por município e, na verificação, por região.
- **Mapa dos ganhadores e perdedores (Figura 4).** As antigas Figuras 3 e 4 passaram a 5 e 6, e as antigas Seções 4.6 e 4.7 passaram a 4.7 e 4.8.
- **Referências:** entraram o Decreto-Lei n.º 1.216/1972 e o texto original da Constituição de 1988 (artigo 158). As referências passam a 109: 91 artigos de periódico e 18 documentos.
- **Resumo:** reescrito com os novos resultados, em 245 palavras.
- **Dados ausentes no painel:**
  - Em 2016, 2017 e 2018, respectivamente 36, 12 e 18 municípios não entregaram a DCA ou declararam as transferências só de forma agregada. Ficam sem cota nesses anos.
  - A população de 2023 é a média entre o Censo 2022 e a estimativa de 2024.

## 7. Revisão de 28/11/2026

- **Dados da Hungria:** os arquivos da primeira P2 foram copiados para `dados/hungria_P2_original/`, com um `LEIAME.md` que diz de onde vieram e que não são usados. A Seção 3.2 do artigo passou a dizer que esses dados foram coletados, mas não entram em nenhuma tabela, figura ou número.
- **Pontos do parecer sobre a quarta versão** (detalhes em `resposta_parecer.md`, Seção "Parecer de 28/11/2026"):
  - o Resumo e a Introdução passaram a dizer que a relação com o gasto vai de 2016 a 2023; o Resumo ficou com 248 palavras;
  - a Seção 4.6 passou a explicar por que o coeficiente positivo da cota sobre a receita tributária própria (0,094) não indica que a cota estimule a arrecadação;
  - a Conclusão passou a registrar os limites da LC 53/2022 como ponto de partida para um desenho causal: a mudança atingiu todos os municípios ao mesmo tempo, por exigência da EC 108/2020, e a parcela do IMED depende dos resultados educacionais de cada município;
  - a Tabela 3 ganhou a linha do IMED (E_i);
  - nas referências, os endereços eletrônicos passaram a quebrar só em barras e hífens, na mesma fonte do texto.
- O artigo passou de 41 para 42 páginas. Os 122 números conferidos continuam batendo com os scripts.
