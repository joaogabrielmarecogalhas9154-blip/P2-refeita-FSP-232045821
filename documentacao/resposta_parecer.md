# Resposta ao parecer de revisão (21/11/2026)

Parecer de revisão do artigo refeito, anterior à correção do professor (ver `resposta_correcao.md`). Caminhos atualizados para a organização final do repositório.

Cada ponto do parecer, o que foi feito e onde está no artigo.

## Críticas de mérito

| Ponto | Decisão | O que mudou |
|---|---|---|
| A. Cenário com o IMED | Aceito | Novo **cenário D**: 85% população, 10% IMED (ano-base 2025, resultado definitivo da SEC-BA) e 5% partes iguais. A tabela do IMED foi transcrita do documento oficial e conferida: 417 municípios, soma = 18. Resultado: Gini da cota 0,043; 352 ganham; Salvador ganha R$ 576 mi (21% dos ganhos, contra 24% no A); Barreiras −43,5% e Camaçari −63,9%. Correlação de Spearman entre A e D: 0,997. Seções 3.5, 4.2 a 4.6 e Tabelas 4, 6 e 8. |
| B. Regressão quase tautológica e com alavancagem | Aceito | A Metodologia reconhece que Δ/P ≈ constante − cota atual por habitante. A regressão foi reestimada sem a cauda (cota > R$ 3.000/hab.), com a variação em log, por MQO e por regressão quantílica na mediana (bootstrap de 500 repetições), e foi medida a distância de Cook. Quatro municípios, com D de Cook entre 0,78 e 0,92, produziam o sinal positivo da indústria. Nas especificações robustas, a indústria e a agropecuária são negativas e significativas. Tabela 7 com quatro colunas. |
| C. H1 é propriedade matemática | Aceito | A H1 foi reformulada: a troca move parcela expressiva do montante, mas reduz a desigualdade da **receita corrente por habitante** muito menos do que a da cota. Novo indicador: Gini da receita corrente por habitante, de 0,136 para 0,117 (−14%, contra −91% na cota). Seções 2.4, 3.5, 4.2 e 4.7. |
| D. Viés da base na bibliometria | Parcialmente aceito | O estudo bibliométrico nas duas primeiras páginas é exigência do professor, nos moldes de Baker et al. (2022), e foi mantido. O texto agora diz que a busca em inglês na Scopus deixa de fora periódicos brasileiros e notas técnicas, e que a lacuna é da literatura internacional indexada, não do debate nacional. Uma busca paralela na SciELO ficou de fora. |
| E. Ponto cego do ISS e do IBS municipal (Salvador) | Aceito | Novo parágrafo: o ganho de Salvador na cota pode ser compensação parcial de perdas do IBS municipal no destino; na simulação do IPEA, as perdas com o ISS concentram-se em municípios ricos de São Paulo e a maioria das capitais ganha; o saldo de Salvador não é medido aqui. Também na Conclusão e nas limitações. |

## Perguntas de defesa (incorporadas ao texto)

1. **Crescimento populacional do agronegócio.** Pelas estimativas do IBGE, Barreiras cresceu 7,4% e Luís Eduardo Magalhães 9,7% de 2022 a 2025, contra 5,2% do estado. Com 0,7 p.p. ao ano acima da média até 2078, a cota simulada de Barreiras seria cerca de 45% maior e a perda final cairia de 45% para cerca de 20%. Seção 4.5 e limitações.
2. **Efeito flypaper diluído no mandato.** Em 2032 a regra nova pesa 8%: menos de 0,4% da receita corrente do ganhador mediano. O efeito sobre o gasto será pequeno nos primeiros mandatos. Seções 4.5 e 4.7.
3. **Exclusão de Anagé.** Em 2024, sua cota foi 0,09% do montante; a exclusão não altera os agregados. Seção 3.3.

## Revisão formal

| Ponto | Verificação |
|---|---|
| "grupo upo de controle" | Não existe no texto-fonte; o arquivo diz "grupo de controle". Era defeito de extração do PDF. |
| DOI de Saens et al. truncado | O DOI está completo (10.1007/s11127-026-01438-x); a quebra de linha enganou a leitura. |
| Ponto e vírgula nas tabelas | Todas as tabelas usam vírgula decimal e ponto de milhar (ex.: 321.636; 33,3%). Era defeito de leitura. |
| Sinais de menos na Tabela 7 | Renderizam corretamente; aproveitou-se para trocar o hífen por sinal de menos tipográfico em todas as tabelas geradas. |

## Arquivos correspondentes

- `dados/brutos/imed/imed_ano_base_2025.csv` (SEC-BA, resultado definitivo do IMED, ano-base 2025)
- `codigo/simulacao_ibs.py` (cenário D, Gini da receita corrente, regressões robustas, distância de Cook)
- `codigo/figuras.py` (Figuras 2 a 4)
- `resultados/tabela7_regressoes.csv` (quatro especificações) e `resultados/resumo_numeros.json` (municípios influentes, robustez)

## Parecer de 28/11/2026 (quarta versão)

Vários pontos desse parecer vieram da extração de texto do PDF, e não do PDF em si. Cada ponto foi conferido na página renderizada.

| Ponto | Situação | O que foi feito |
|---|---|---|
| A. Símbolos da Equação (3); "J_it" na Tabela 3 | Sem erro no PDF | A equação mostra γ1, γ2, γ3, α_i, λ_t e u_it, e a Tabela 3 traz f_it (p. 17 e 18). Os símbolos se perdem só na extração de texto. |
| B. Tabela 7: sinais esperados, R² da mediana, 781,0 × 781,1 | Sem erro no PDF | A coluna de sinais traz − para ln PIBpc, IND e AGRO e + para ln P. O R² da coluna (4) aparece como "–", porque a regressão na mediana não tem R². O texto não cita 781,1. |
| C. Recorte de 2016–2023 no Resumo e na Introdução | Aceito | O Resumo diz "painel de 2016 a 2025 (gasto até 2023)". A Introdução diz que a relação com o gasto vai de 2016 a 2023, último ano com PIB municipal. |
| D. Coeficiente de 0,094 na receita própria | Aceito | A Seção 4.6 explica que a cota segue o valor adicionado, que também move a base do ISS, que o PIB anual capta essa atividade só em parte e que o coeficiente não indica que a cota estimule a arrecadação. |
| E. LC 53/2022 e EC 108/2020 | Aceito | A Conclusão diz que a mudança atingiu todos os municípios ao mesmo tempo, por exigência da EC 108/2020, e que a parcela do IMED depende dos resultados educacionais de cada município. |
| Título da Seção 4.6 no sumário | Sem erro | Sumário e texto trazem o mesmo título, "Cota, FPM e gasto municipal (2016–2023)". |
| "upo" na p. 12 | Sem erro no PDF | O texto diz "um amplo grupo de países". |
| Decimais com ponto nas Tabelas 2, 4, 5 e 6 | Sem erro no PDF | Todas as tabelas usam vírgula decimal; a busca por números com ponto decimal no PDF não encontrou nenhum fora da numeração das seções. |
| Tabela 8: "−45,1 −51,9 a −43,5" | Sem erro no PDF | São duas colunas: variação no cenário A (−45,1) e intervalo dos cenários B a D (−51,9 a −43,5). |
| Figura 4 com legenda duplicada; "Bafreiras" na Figura 6 | Sem erro no PDF | A Figura 4 tem uma legenda, e a Figura 6 escreve "Barreiras". |
| Quebras de URL nas referências | Aceito | O `gera_pdf.py` passou a usar o pacote `url`, com quebra só em barras e hífens e a mesma fonte do texto. Nenhum endereço quebra mais no meio de uma palavra ou depois de "https:". |
| Tabela 3 sem o IMED | Aceito | Nova linha: E_i, Índice de Melhoria da Educação (IMED), ano-base 2025, soma 18 no estado, fonte SEC-BA. |
