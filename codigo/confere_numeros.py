# -*- coding: utf-8 -*-
"""Confere os números citados no artigo contra os resultados reproduzidos pelos scripts.

Roda depois de simulacao_ibs.py. Grava documentacao/conferencia_numeros.csv com o valor
publicado, o valor recalculado (arredondado como no texto) e se os dois coincidem.
Uso: python codigo/confere_numeros.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RES, TR, DOC = RAIZ / "resultados", RAIZ / "dados" / "tratados", RAIZ / "documentacao"
r = json.load(open(RES / "resumo_numeros.json", encoding="utf-8"))
t4 = pd.read_csv(RES / "tabela4_concentracao.csv").set_index("regra")
t7 = pd.read_csv(RES / "tabela7_regressoes.csv")
t8 = pd.read_csv(RES / "tabela8_barreiras_camacari.csv").set_index("municipio")
d = pd.read_csv(TR / "simulacao_municipios_2025.csv")
tj = pd.read_csv(TR / "trajetoria_barreiras_camacari.csv")


def br(v, casas=1):
    s = f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "−")


def coef(col, var, campo="coef", casas=1):
    return t7[(t7.coluna == col) & (t7.variavel == var)][campo].iloc[0]


traj = lambda m, a: tj[(tj.municipio == m) & (tj.ano == a)].rec_icms_cota_real.iloc[0] / 1e6
itens = [
    ("4.1", "Montante da cota-parte em 2025 (R$ bilhões)", "10,61", br(r["montante_2025_bi"], 2)),
    ("4.1", "Municípios com dados em 2025", "416", str(r["municipios_2025"])),
    ("4.1", "Cota média por habitante (R$)", "715", br(r["cota_pc_media"], 0)),
    ("4.1", "Cota mediana por habitante (R$)", "499", br(r["cota_pc_mediana"], 0)),
    ("4.1", "Percentil 90 da cota por habitante (R$)", "933", br(np.percentile(d.cota_pc, 90), 0)),
    ("4.1", "Cota/receita corrente no município mediano (%)", "7,8", br(100 * (d.cota_icms / d.rec_corrente).median())),
]
for regra, rot in (("ICMS observado", "observado"), ("IBS - cenário A", "A"), ("IBS - cenário B", "B"),
                   ("IBS - cenário C", "C"), ("IBS - cenário D", "D")):
    pub = {"observado": ("0,343", "0,298", "2,5", "36,7", "0,136"), "A": ("0,030", "0,002", "1,2", "33,1", "0,117"),
           "B": ("0,118", "0,025", "1,8", "28,3", "0,126"), "C": ("0,059", "0,007", "1,3", "31,6", "0,119"),
           "D": ("0,043", "0,003", "1,2", "32,2", "0,118")}[rot]
    v = t4.loc[regra]
    itens += [("Tab. 4", f"Gini da cota per capita ({rot})", pub[0], br(v.gini_pc, 3)),
              ("Tab. 4", f"Theil ({rot})", pub[1], br(v.theil_pc, 3)),
              ("Tab. 4", f"p90/p10 ({rot})", pub[2], br(v.p90_p10, 1)),
              ("Tab. 4", f"Dez maiores, % do total ({rot})", pub[3], br(v.dez_maiores_pct, 1)),
              ("Tab. 4", f"Gini da receita corrente per capita ({rot})", pub[4], br(v.gini_rc_pc, 3))]
    if rot != "observado":
        pg = {"A": ("350 / 66", "26,0"), "B": ("364 / 52", "27,7"), "C": ("357 / 59", "25,6"), "D": ("352 / 64", "25,7")}[rot]
        itens += [("Tab. 4", f"Ganham / perdem ({rot})", pg[0], f"{int(v.ganham)} / {int(v.perdem)}"),
                  ("Tab. 4", f"Redistribuído, % ({rot})", pg[1], br(v.redistribuido_pct, 1))]
itens += [
    ("4.2", "Montante que muda de mãos no cenário A (R$ bilhões)", "2,75", br(r["perda_total_A_bi"], 2)),
    ("4.2", "Cota por habitante no cenário A: mínimo (R$)", "679", br((d.cota_ibs_A / d.populacao).min(), 0)),
    ("4.2", "Cota por habitante no cenário A: máximo (R$)", "1.036", br((d.cota_ibs_A / d.populacao).max(), 0)),
    ("4.2", "População dos municípios que ganham no cenário A (%)", "79", br(100 * d[d.delta_A > 0].populacao.sum() / d.populacao.sum(), 0)),
    ("4.3", "Participação dos doze maiores perdedores nas perdas (%)", "77,2", br(r["doze_maiores_perdas_pct"])),
    ("4.3", "Municípios que perderiam mais de 10% da receita corrente (A)", "22", str(r["perdem_mais_10pct_rc"]["A"])),
    ("4.3", "Ganhador mediano: ganho em % da receita corrente", "4,4", br(r["mediana_var_rc_ganhadores_A"])),
    ("4.3", "Perdedor mediano: perda em % da receita corrente", "4,1", br(-r["mediana_var_rc_perdedores_A"])),
    ("4.3", "Salvador: ganho no cenário A (R$ milhões)", "669", br(r["salvador"]["A"]["ganho_mi"], 0)),
    ("4.3", "Salvador: parcela dos ganhos no cenário A (%)", "24", br(r["salvador"]["A"]["pct_dos_ganhos"], 0)),
    ("4.3", "Salvador: ganho no cenário D (R$ milhões)", "576", br(r["salvador"]["D"]["ganho_mi"], 0)),
    ("4.3", "Salvador: parcela dos ganhos no cenário D (%)", "21", br(r["salvador"]["D"]["pct_dos_ganhos"], 0)),
    ("Tab. 7", "VIF máximo", "2,26", br(r["vif_max"], 2)),
]
for col in ("(1) MQO", "(2) MQO, sem cauda", "(3) MQO log", "(4) Mediana log"):
    casas = 1 if col.startswith(("(1)", "(2)")) else 3
    for var in ("ln PIBpc", "IND", "AGRO", "ln P", "Constante"):
        itens.append(("Tab. 7", f"{col}: {var}", None, br(coef(col, var), casas) + str(t7[(t7.coluna == col) & (t7.variavel == var)].sig.fillna("").iloc[0])))
pub7 = ["−1.516,1***", "781,0", "−52,1", "188,3***", "12.852,6***",
        "−590,3***", "−839,8***", "−211,3", "64,8***", "5.375,0***",
        "−0,763***", "−0,778***", "−0,482**", "0,091***", "6,997***",
        "−0,638***", "−1,199***", "−0,615***", "0,083***", "5,953***"]
k = 0
for i, it in enumerate(itens):
    if it[2] is None:
        itens[i] = (it[0], it[1], pub7[k], it[3]); k += 1
itens += [
    ("Tab. 8", "Barreiras: variação da cota, cenário A (%)", "−45,1", br(t8.loc["Barreiras", "var_A_pct"])),
    ("Tab. 8", "Camaçari: variação da cota, cenário A (%)", "−64,0", br(t8.loc["Camaçari", "var_A_pct"])),
    ("Tab. 8", "Barreiras: variação em % da receita corrente", "−9,2", br(t8.loc["Barreiras", "var_A_rc_pct"])),
    ("Tab. 8", "Camaçari: variação em % da receita corrente", "−17,2", br(t8.loc["Camaçari", "var_A_rc_pct"])),
    ("4.4", "Barreiras: cota simulada / FPM (%)", "55", br(t8.loc["Barreiras", "cota_ibs_A_sobre_fpm_pct"], 0)),
    ("4.4", "Barreiras: tributos próprios / receita corrente (%)", "17", br(t8.loc["Barreiras", "trib_sobre_rc_pct"], 0)),
    ("4.4", "Barreiras: cota real 2016 (R$ milhões de 2025)", "89", br(traj("Barreiras", 2016), 0)),
    ("4.4", "Barreiras: cota real 2025 (R$ milhões de 2025)", "214", br(traj("Barreiras", 2025), 0)),
    ("4.4", "Barreiras: alta real 2016-2025 (%)", "141", br(100 * (traj("Barreiras", 2025) / traj("Barreiras", 2016) - 1), 0)),
    ("4.4", "Camaçari: variação real 2016-2025 (%)", "−4", br(100 * (traj("Camaçari", 2025) / traj("Camaçari", 2016) - 1), 0)),
    ("4.6", "2024: Gini observado", "0,364", br(r["robustez_2024"]["gini_obs"], 3)),
    ("4.6", "2024: Gini no cenário A", "0,029", br(r["robustez_2024"]["gini_A"], 3)),
    ("4.6", "2024: municípios que ganham", "347", str(r["robustez_2024"]["ganham_A"])),
    ("4.6", "2024: redistribuído (%)", "27,6", br(r["robustez_2024"]["redistribuido_pct_A"])),
    ("4.6", "Sem saltos: Gini observado", "0,342", br(r["robustez_sem_saltos"]["gini_obs"], 3)),
    ("4.6", "Sem saltos: Gini no cenário A", "0,030", br(r["robustez_sem_saltos"]["gini_A"], 3)),
    ("4.6", "Sem saltos: perdem mais de 10% da receita corrente", "20", str(r["robustez_sem_saltos"]["perdem_mais_10pct_rc"])),
    ("4.6", "Correlação de Spearman entre as variações A e D", "0,997", br(r["spearman_A_D"], 3)),
    ("4.6", "Correlação de Spearman entre as variações A e C", "0,98", br(d.var_A_pct.rank().corr(d.var_C_pct.rank()), 2)),
    ("4.6", "Correlação de Spearman entre as variações A e B", "0,86", br(d.var_A_pct.rank().corr(d.var_B_pct.rank()), 2)),
]
sm = {round(x["fator_montante"], 1): x for x in r["sensibilidade_montante"]}
itens += [
    ("4.6", "Montante 10% menor: municípios que ganham", "334", str(sm[0.9]["ganham"])),
    ("4.6", "Montante 10% menor: variação de Barreiras (%)", "50,6", br(-sm[0.9]["barreiras_var_pct"])),
    ("4.6", "Montante 10% menor: variação de Camaçari (%)", "67,6", br(-sm[0.9]["camacari_var_pct"])),
    ("4.6", "Montante 10% maior: municípios que ganham", "365", str(sm[1.1]["ganham"])),
    ("4.6", "Montante 10% maior: variação de Barreiras (%)", "39,6", br(-sm[1.1]["barreiras_var_pct"])),
    ("4.6", "Montante 10% maior: variação de Camaçari (%)", "60,4", br(-sm[1.1]["camacari_var_pct"])),
]
# desvinculação, década e painel (codigo/painel.py)
dv = pd.read_csv(RES / "desvinculacao_producao_cota.csv").set_index("regra")
el = pd.read_csv(RES / "painel_elasticidade_por_ano.csv")
dc = pd.read_csv(RES / "painel_concentracao_decada.csv")
pg = pd.read_csv(RES / "painel_gasto_cota_fpm.csv")
pt = pd.read_csv(RES / "painel_testes_igualdade.csv")
vol = json.load(open(RES / "painel_volatilidade_cota.json"))
mp = json.load(open(RES / "painel_mapa_resumo.json", encoding="utf-8"))
pc = lambda e, v, campo="coef": pg[pg.especificacao.str.startswith(e) & (pg.variavel == v)][campo].iloc[0]
pp = lambda e: pt[pt.especificacao.str.startswith(e)].p.iloc[0]
meso = {m["mesorregiao"]: m for m in mp["por_meso"]}
itens += [
    ("4.2", "Elasticidade cota-PIB, regra atual", "0,80", br(dv.loc["ICMS observado", "elasticidade"], 2)),
    ("4.2", "Elasticidade cota-PIB, regra do IBS (A)", "−0,04", br(dv.loc["IBS - cenário A", "elasticidade"], 2)),
    ("4.2", "Decil mais rico em PIB por habitante: % da população", "41", br(dv.loc["ICMS observado", "decil_mais_rico_pct_populacao"], 0)),
    ("4.2", "Decil mais rico: % da cota hoje", "57", br(dv.loc["ICMS observado", "decil_mais_rico_pct_cota"], 0)),
    ("4.2", "Decil mais rico: % da cota pela regra do IBS", "39", br(dv.loc["IBS - cenário A", "decil_mais_rico_pct_cota"], 0)),
    ("4.2", "Elasticidade observada 2016-2025: mínimo", "0,78", br(el.elasticidade_observada.min(), 2)),
    ("4.2", "Elasticidade observada 2016-2025: máximo", "0,89", br(el.elasticidade_observada.max(), 2)),
    ("4.1", "Gini da cota 2016-2023: mínimo", "0,39", br(dc[dc.ano <= 2023].gini_observado.min(), 2)),
    ("4.1", "Gini da cota 2016-2023: máximo", "0,42", br(dc[dc.ano <= 2023].gini_observado.max(), 2)),
    ("4.3", "Extremo oeste: municípios que perdem mais de 50%", "7", str(mp["perdem_mais_50pct_por_meso"].get("Extremo Oeste Baiano"))),
    ("4.3", "Região Metropolitana de Salvador: perdem mais de 50%", "6", str(mp["perdem_mais_50pct_por_meso"].get("Metropolitana de Salvador"))),
    ("4.3", "Nordeste baiano: municípios que ganham", "53", str(meso["Nordeste Baiano"]["ganham"])),
    ("4.3", "Nordeste baiano: aumento mediano (%)", "77", br(meso["Nordeste Baiano"]["var_mediana"], 0)),
    ("4.6", "Painel (1): FPM", "1,03", br(pc("(1)", "fpm_pc_real"), 2)),
    ("4.6", "Painel (1): cota do ICMS", "0,27", br(pc("(1)", "cota_icms_pc_real"), 2)),
    ("4.6", "Painel (1): valor-p cota = FPM", "0,036", br(pp("(1)"), 3)),
    ("4.6", "Painel (3) sem a cauda: cota do ICMS", "0,71", br(pc("(3)", "cota_icms_pc_real"), 2)),
    ("4.6", "Painel (3): valor-p cota = FPM", "0,16", br(pp("(3)"), 2)),
    ("4.6", "Painel (5) aparado: cota do ICMS", "0,69", br(pc("(5)", "cota_icms_pc_real"), 2)),
    ("4.6", "Painel (5) aparado: FPM", "1,00", br(pc("(5)", "fpm_pc_real"), 2)),
    ("4.6", "Painel (5): valor-p cota = FPM", "0,06", br(pp("(5)"), 2)),
    ("4.6", "Painel (4) receita própria: cota do ICMS", "0,09", br(pc("(4)", "cota_icms_pc_real"), 2)),
    ("4.6", "Coeficiente de variação mediano da cota: cauda", "0,30", br(vol["cv_mediano_cauda"], 2)),
    ("4.6", "Coeficiente de variação mediano da cota: demais", "0,13", br(vol["cv_mediano_demais"], 2)),
]
df = pd.DataFrame(itens, columns=["onde", "numero", "no_artigo", "reproduzido"])
df["confere"] = np.where(df.no_artigo == df.reproduzido, "sim", "NÃO")
DOC.mkdir(exist_ok=True)
df.to_csv(DOC / "conferencia_numeros.csv", index=False, sep=";", encoding="utf-8-sig")
print(f"{(df.confere == 'sim').sum()} de {len(df)} números conferem.")
print(df[df.confere != "sim"].to_string(index=False))
