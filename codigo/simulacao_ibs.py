# -*- coding: utf-8 -*-
"""Simulação da cota-parte dos municípios da Bahia pela regra do IBS (EC 132/2023).

Aplica ao montante observado da cota-parte do ICMS de 2025 (e de 2024, na robustez) a
regra de partilha do IBS, em quatro cenários para os 15% que dependem de lei estadual,
e calcula as medidas de concentração, os ganhadores e perdedores, as regressões e a
transição. Reproduz as Tabelas 4 a 8 e os números citados no texto.

Entrada: dados/tratados/base_municipios_2024_2025.csv (gerada por codigo/tratamento.py)
Saídas:  resultados/*.csv e dados/tratados/simulacao_municipios_2025.csv
Uso:     python codigo/simulacao_ibs.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

RAIZ = Path(__file__).resolve().parents[1]
TR = RAIZ / "dados" / "tratados"
RES = RAIZ / "resultados"
RES.mkdir(exist_ok=True)

# pesos: população (P), educação/IMED (E), área (A), partes iguais (I)
CENARIOS = {
    "A": dict(P=0.95, E=0.00, A=0.00, I=0.05),
    "B": dict(P=0.80, E=0.00, A=0.00, I=0.20),
    "C": dict(P=0.90, E=0.00, A=0.05, I=0.05),
    "D": dict(P=0.85, E=0.10, A=0.00, I=0.05),
}
SEMENTE = 232045821


# ---------------------------------------------------------------- medidas
def gini_pond(x, w):
    """Gini de x ponderado por w (pessoas): cada habitante recebe o valor per capita do seu município."""
    o = np.argsort(x)
    x, w = np.asarray(x, float)[o], np.asarray(w, float)[o]
    cw = np.cumsum(w) / w.sum()
    cx = np.cumsum(x * w) / (x * w).sum()
    cw0, cx0 = np.r_[0, cw], np.r_[0, cx]
    return 1 - np.sum((cw0[1:] - cw0[:-1]) * (cx0[1:] + cx0[:-1]))


def theil_pond(x, w):
    x, w = np.asarray(x, float), np.asarray(w, float)
    mu = np.sum(x * w) / w.sum()
    r = x / mu
    return np.sum(w / w.sum() * r * np.log(r))


def simula(d, pesos):
    """Cota simulada de cada município: s_i = wP P_i/ΣP + wE E_i/ΣE + wA A_i/ΣA + wI/N."""
    M = d.cota_icms.sum()
    s = pesos["P"] * d.populacao / d.populacao.sum() + pesos["I"] / len(d)
    if pesos["E"]:
        s = s + pesos["E"] * d.imed / d.imed.sum()
    if pesos["A"]:
        s = s + pesos["A"] * d.area_km2 / d.area_km2.sum()
    return s * M


def medidas(d, cota):
    pc = cota / d.populacao
    rc_pc = (d.rec_corrente + (cota - d.cota_icms)) / d.populacao
    delta = cota - d.cota_icms
    return {
        "gini_pc": gini_pond(pc, d.populacao),
        "theil_pc": theil_pond(pc, d.populacao),
        "p90_p10": np.percentile(pc, 90) / np.percentile(pc, 10),   # entre municípios, sem ponderar
        "dez_maiores_pct": 100 * np.sort(cota.values)[-10:].sum() / cota.sum(),
        "gini_rc_pc": gini_pond(rc_pc, d.populacao),
        "ganham": int((delta > 0).sum()),
        "perdem": int((delta < 0).sum()),
        "redistribuido_pct": 100 * delta[delta > 0].sum() / d.cota_icms.sum(),
    }


# ---------------------------------------------------------------- regressões
def mqo_hc1(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    V = XtXi @ (X.T * e ** 2) @ X @ XtXi * n / (n - k)
    r2 = 1 - e @ e / np.sum((y - y.mean()) ** 2)
    return b, np.sqrt(np.diag(V)), r2, n


def quantreg(y, X, tau=0.5, boot=500, semente=SEMENTE):
    """Regressão quantílica por programação linear (HiGHS), erros-padrão por bootstrap de pares."""
    Xc = np.column_stack([np.ones(len(y)), X])
    def ajusta(yy, XX):
        n, k = XX.shape
        c = np.r_[np.zeros(k), np.zeros(k), tau * np.ones(n), (1 - tau) * np.ones(n)]
        A = np.hstack([XX, -XX, np.eye(n), -np.eye(n)])
        r = linprog(c, A_eq=A, b_eq=yy, bounds=(0, None), method="highs")
        return r.x[:k] - r.x[k:2 * k]
    b = ajusta(y, Xc)
    rng = np.random.default_rng(semente)
    bs = []
    for _ in range(boot):
        i = rng.integers(0, len(y), len(y))
        bs.append(ajusta(y[i], Xc[i]))
    return b, np.std(bs, axis=0, ddof=1), len(y)


def vif(X):
    out = []
    for j in range(X.shape[1]):
        y = X[:, j]
        o = np.delete(X, j, axis=1)
        o = np.column_stack([np.ones(len(y)), o])
        b, *_ = np.linalg.lstsq(o, y, rcond=None)
        e = y - o @ b
        r2 = 1 - e @ e / np.sum((y - y.mean()) ** 2)
        out.append(1 / (1 - r2))
    return out


def cook(y, X):
    Xc = np.column_stack([np.ones(len(y)), X])
    H = Xc @ np.linalg.inv(Xc.T @ Xc) @ Xc.T
    b, *_ = np.linalg.lstsq(Xc, y, rcond=None)
    e = y - Xc @ b
    k = Xc.shape[1]
    s2 = e @ e / (len(y) - k)
    h = np.diag(H)
    return e ** 2 / (k * s2) * h / (1 - h) ** 2


def estrelas(b, se):
    z = abs(b / se)
    return "***" if z > 2.576 else "**" if z > 1.960 else "*" if z > 1.645 else ""


# ---------------------------------------------------------------- transição (ADCT, art. 131)
def peso_regra_nova(ano):
    """Fração do IBS partilhada pela regra nova: f_t (fase do IBS) x (1 - r_t) (retenção)."""
    if ano < 2029:
        return 0.0
    f = {2029: 0.10, 2030: 0.20, 2031: 0.30, 2032: 0.40}.get(ano, 1.0)  # IBS substitui 10% a 40% do ICMS
    r = 0.80 if ano <= 2032 else 0.90 if ano == 2033 else max(0.0, 0.90 - (ano - 2033) / 45 * 0.90)
    return f * (1 - r)


def main():
    base = pd.read_csv(TR / "base_municipios_2024_2025.csv")
    resumo = {}
    linhas_tab4 = []
    sim = {}
    for ano in (2025, 2024):
        d = base[(base.ano == ano) & base.cota_icms.notna()].reset_index(drop=True)
        if ano == 2025:
            linhas_tab4.append({"regra": "ICMS observado", **medidas(d, d.cota_icms)})
        for k, w in CENARIOS.items():
            c = simula(d, w)
            m = medidas(d, c)
            if ano == 2025:
                linhas_tab4.append({"regra": f"IBS - cenário {k}", **m})
                d[f"cota_ibs_{k}"] = c
            elif k == "A":
                resumo["robustez_2024"] = {"gini_obs": gini_pond(d.cota_pc, d.populacao), "gini_A": m["gini_pc"],
                                           "ganham_A": m["ganham"], "redistribuido_pct_A": m["redistribuido_pct"]}
        sim[ano] = d
    tab4 = pd.DataFrame(linhas_tab4)
    tab4.loc[0, ["ganham", "perdem", "redistribuido_pct"]] = np.nan
    tab4.round(3).to_csv(RES / "tabela4_concentracao.csv", index=False)

    d = sim[2025]
    M = d.cota_icms.sum()
    for k in CENARIOS:
        d[f"var_{k}_pct"] = 100 * (d[f"cota_ibs_{k}"] / d.cota_icms - 1)
        d[f"var_{k}_rc_pct"] = 100 * (d[f"cota_ibs_{k}"] - d.cota_icms) / d.rec_corrente
    d["delta_A"] = d.cota_ibs_A - d.cota_icms
    d["delta_A_pc"] = d.delta_A / d.populacao
    d["rank_cota_pc"] = d.cota_pc.rank(ascending=False, method="min").astype(int)
    d.to_csv(TR / "simulacao_municipios_2025.csv", index=False, encoding="utf-8-sig")

    resumo["montante_2025_bi"] = M / 1e9
    b24 = base[base.ano == 2024]
    resumo["fora_da_simulacao_2025"] = base[(base.ano == 2025) & base.cota_icms.isna()].municipio.tolist()
    resumo["parcela_2024_dos_excluidos_pct"] = 100 * b24[b24.municipio.isin(resumo["fora_da_simulacao_2025"])].cota_icms.sum() / b24.cota_icms.sum()
    resumo["municipios_2025"] = len(d)
    resumo["cota_pc_media"] = M / d.populacao.sum()
    resumo["cota_pc_mediana"] = float(d.cota_pc.median())
    perd = d[d.delta_A < 0].sort_values("delta_A")
    resumo["perda_total_A_bi"] = -perd.delta_A.sum() / 1e9
    resumo["doze_maiores_perdas_pct"] = 100 * perd.delta_A.head(12).sum() / perd.delta_A.sum()
    resumo["perdem_mais_10pct_rc"] = {k: int((d[f"var_{k}_rc_pct"] < -10).sum()) for k in CENARIOS}
    resumo["mediana_var_rc_perdedores_A"] = float(perd.var_A_rc_pct.median())
    ganh = d[d.delta_A > 0]
    resumo["mediana_var_rc_ganhadores_A"] = float(ganh.var_A_rc_pct.median())
    sal = d[d.municipio == "Salvador"].iloc[0]
    resumo["salvador"] = {k: {"ganho_mi": (sal[f"cota_ibs_{k}"] - sal.cota_icms) / 1e6,
                              "pct_dos_ganhos": 100 * (sal[f"cota_ibs_{k}"] - sal.cota_icms) / (d[f"cota_ibs_{k}"] - d.cota_icms).clip(lower=0).sum()}
                          for k in CENARIOS}
    resumo["spearman_A_D"] = float(d.var_A_pct.rank().corr(d.var_D_pct.rank()))

    # Tabela 5: doze maiores perdas absolutas no cenário A
    t5 = perd.head(12)[["municipio", "setor_maior_peso", "populacao", "cota_pc", "cota_icms", "cota_ibs_A", "var_A_pct", "var_A_rc_pct"]].copy()
    t5[["cota_icms", "cota_ibs_A"]] /= 1e6
    t5.round(1).to_csv(RES / "tabela5_maiores_perdas.csv", index=False)

    # Tabela 6: faixas de população e setor
    faixas = pd.cut(d.populacao, [0, 10e3, 20e3, 50e3, 100e3, 500e3, np.inf],
                    labels=["até 10 mil", "10 a 20 mil", "20 a 50 mil", "50 a 100 mil", "100 a 500 mil", "mais de 500 mil"], right=False)
    def grupo(g):
        return pd.Series({"municipios": len(g), "ganham_A": int((g.delta_A > 0).sum()),
                          "cota_icms_pc": g.cota_icms.sum() / g.populacao.sum(),
                          "cota_ibs_A_pc": g.cota_ibs_A.sum() / g.populacao.sum(),
                          "var_A_pct": 100 * (g.cota_ibs_A.sum() / g.cota_icms.sum() - 1),
                          "var_D_pct": 100 * (g.cota_ibs_D.sum() / g.cota_icms.sum() - 1),
                          "var_B_pct": 100 * (g.cota_ibs_B.sum() / g.cota_icms.sum() - 1)})
    t6 = pd.concat([d.groupby(faixas, observed=False).apply(grupo).assign(grupo="faixa de população"),
                    d.groupby("setor_maior_peso").apply(grupo).assign(grupo="setor")])
    t6.round(1).to_csv(RES / "tabela6_faixas_setores.csv")

    # Tabela 7: regressões
    X = np.column_stack([np.log(d.pib_pc_2023), d.part_industria, d.part_agro, np.log(d.populacao)])
    y1 = d.delta_A_pc.values
    y3 = np.log(d.cota_ibs_A / d.cota_icms).values
    cauda = (d.cota_pc <= 3000).values
    reg = {}
    reg["(1) MQO"] = mqo_hc1(y1, X)
    reg["(2) MQO, sem cauda"] = mqo_hc1(y1[cauda], X[cauda])
    reg["(3) MQO log"] = mqo_hc1(y3, X)
    bq, seq, nq = quantreg(y3, X)
    reg["(4) Mediana log"] = (bq, seq, np.nan, nq)
    nomes = ["Constante", "ln PIBpc", "IND", "AGRO", "ln P"]
    t7 = []
    for col, (b, se, r2, n) in reg.items():
        for j, v in enumerate(nomes):
            t7.append({"coluna": col, "variavel": v, "coef": b[j], "ep": se[j], "sig": estrelas(b[j], se[j])})
        t7.append({"coluna": col, "variavel": "R2", "coef": r2})
        t7.append({"coluna": col, "variavel": "N", "coef": n})
    pd.DataFrame(t7).to_csv(RES / "tabela7_regressoes.csv", index=False)
    resumo["vif_max"] = float(max(vif(X)))
    ck = cook(y1, X)
    resumo["cook_acima_4n"] = d.municipio[ck > 4 / len(d)].tolist()
    resumo["cook_maiores"] = pd.Series(ck, index=d.municipio).sort_values(ascending=False).head(4).round(2).to_dict()
    resumo["excluidos_sem_cauda"] = d.municipio[~cauda].tolist()

    # Tabela 8: Barreiras e Camaçari
    t8 = d[d.municipio.isin(["Barreiras", "Camaçari"])][
        ["municipio", "populacao", "cota_icms", "cota_pc", "rank_cota_pc", "cota_ibs_A", "var_A_pct", "var_B_pct", "var_C_pct", "var_D_pct", "var_A_rc_pct",
         "rec_tributaria", "rec_corrente", "fpm"]].copy()
    t8["trib_sobre_rc_pct"] = 100 * t8.rec_tributaria / t8.rec_corrente
    t8["cota_ibs_A_sobre_fpm_pct"] = 100 * t8.cota_ibs_A / t8.fpm
    t8["cota_icms_sobre_fpm_pct"] = 100 * t8.cota_icms / t8.fpm
    for c in ("cota_icms", "cota_ibs_A", "rec_tributaria", "rec_corrente", "fpm"):
        t8[c] /= 1e6
    t8.round(1).to_csv(RES / "tabela8_barreiras_camacari.csv", index=False)

    # robustez: sem os municípios com saltos implausíveis da cota entre 2024 e 2025
    b24 = base[base.ano == 2024].set_index("cod_ibge").cota_icms
    razao = d.set_index("cod_ibge").cota_icms / b24.reindex(d.cod_ibge).values
    saltos = razao[(razao < 0.6) | (razao > 1.6)].index
    resumo["saltos_2024_2025"] = d.set_index("cod_ibge").loc[saltos, "municipio"].tolist()
    d2 = d[~d.cod_ibge.isin(saltos)].reset_index(drop=True)
    c2 = simula(d2, CENARIOS["A"])
    m2 = medidas(d2, c2)
    resumo["robustez_sem_saltos"] = {"gini_obs": gini_pond(d2.cota_pc, d2.populacao), "gini_A": m2["gini_pc"], "ganham": m2["ganham"], "n": len(d2),
                                     "perdem_mais_10pct_rc": int(((c2 - d2.cota_icms) / d2.rec_corrente < -0.10).sum())}

    # desvinculação entre produção e cota: elasticidade da cota por habitante ao PIB por habitante
    x = np.log(d.pib_pc_2023)
    decil = d.pib_pc_2023 >= d.pib_pc_2023.quantile(0.9)
    desv = []
    for nome, c in (("ICMS observado", d.cota_icms), ("IBS - cenário A", d.cota_ibs_A), ("IBS - cenário D", d.cota_ibs_D)):
        y = np.log(c / d.populacao)
        b, ep, r2, n = mqo_hc1(y.values, x.values.reshape(-1, 1))
        desv.append({"regra": nome, "elasticidade": b[1], "ep_hc1": ep[1], "correlacao": float(np.corrcoef(x, y)[0, 1]),
                     "decil_mais_rico_pct_populacao": 100 * d.populacao[decil].sum() / d.populacao.sum(),
                     "decil_mais_rico_pct_cota": 100 * c[decil].sum() / c.sum()})
    pd.DataFrame(desv).round(4).to_csv(RES / "desvinculacao_producao_cota.csv", index=False)
    resumo["desvinculacao"] = desv

    # sensibilidade ao montante: o IBS que caberá aos municípios não será igual à cota do ICMS
    sens = []
    for k in (0.9, 1.0, 1.1):
        c = d.cota_ibs_A * k
        v = c / d.cota_icms - 1
        sens.append({"fator_montante": k, "ganham": int((v > 0).sum()),
                     "gini_pc": gini_pond(c / d.populacao, d.populacao),
                     "barreiras_var_pct": 100 * v[d.municipio == "Barreiras"].iloc[0],
                     "camacari_var_pct": 100 * v[d.municipio == "Camaçari"].iloc[0],
                     "perdem_mais_10pct_rc": int(((c - d.cota_icms) / d.rec_corrente < -0.10).sum())})
    pd.DataFrame(sens).round(3).to_csv(RES / "sensibilidade_montante.csv", index=False)
    resumo["sensibilidade_montante"] = sens

    # transição: peso da regra nova e trajetória de Barreiras e Camaçari (população e montante de 2025)
    anos = np.arange(2026, 2079)
    tr = []
    for t in anos:
        w = peso_regra_nova(t)
        for mun in ("Barreiras", "Camaçari"):
            r = d[d.municipio == mun].iloc[0]
            tr.append({"ano": t, "municipio": mun, "peso_regra_nova": w,
                       "cota_mi": ((1 - w) * r.cota_icms + w * r.cota_ibs_A) / 1e6,
                       "var_pct": 100 * w * (r.cota_ibs_A / r.cota_icms - 1)})
    pd.DataFrame(tr).to_csv(RES / "transicao_barreiras_camacari.csv", index=False)
    resumo["ano_peso_maior_que_metade"] = int(min(t for t in anos if peso_regra_nova(t) > 0.5))

    json.dump(resumo, open(RES / "resumo_numeros.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print(tab4.round(3).to_string(index=False))
    print(json.dumps(resumo, ensure_ascii=False, indent=1, default=lambda v: round(float(v), 3)))


if __name__ == "__main__":
    main()
