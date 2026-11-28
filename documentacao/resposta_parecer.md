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
