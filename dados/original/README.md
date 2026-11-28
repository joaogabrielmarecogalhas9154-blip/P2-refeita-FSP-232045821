# Dados originais

Cópia sem alteração da base tratada do trabalho anterior (P2 original do autor, <https://github.com/joaogabrielmarecogalhas9154-blip/P2-FSP-232045821>, versão `1999bd0`):

- `tratado_municipios.csv`: Barreiras (2903201) e Camaçari (2905701), 2014–2025. Traz as receitas e despesas da DCA (Siconfi) em reais correntes e em reais de 2025 (sufixo `_real`), além de população, PIB e indicadores. O dicionário completo está no repositório da P2 original, em `docs/dicionario_variaveis.md`.
- `deflator_ipca.csv`: média anual do IPCA (IBGE, SIDRA 1737) e o fator que leva cada ano a preços de 2025.

A P2 original, por sua vez, foi construída a partir da P1 de João Paulo Cortes da Cunha Dutra (241021838), cujos arquivos estão em <https://github.com/Jhons777/P1-Finan-as-do-Setor-Publico---Jo-o-Paulo-Cortes-Da-Cunha-Dutra-241021838>.

Na P2 refeita, esta base é usada só na trajetória de 2016–2025 da Figura 3 (`codigo/figuras.py`). Os valores de 2025 coincidem com os coletados de novo para os 417 municípios: a cota do ICMS de 2025 é de R$ 214,4 milhões em Barreiras e de R$ 610,2 milhões em Camaçari nas duas bases.
