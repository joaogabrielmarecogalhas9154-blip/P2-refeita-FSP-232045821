# -*- coding: utf-8 -*-
"""Painel 2016-2025 dos municípios da Bahia: concentração da cota ao longo da década, simulação
ano a ano e resposta do gasto à cota do ICMS e ao FPM.

Entradas: dados/brutos/ (DCA I-C 2024-2025), dados/brutos/painel/ (DCA I-C 2016-2023, DCA I-D
2016-2025, população, PIB, regiões, malha), dados/original/deflator_ipca.csv e
dados/tratados/simulacao_municipios_2025.csv
Saídas:   dados/tratados/painel_municipios_2016_2025.csv, resultados/painel_*.csv,
          resultados/figura5_concentracao_decada.png, resultados/figura6_mapa_cenario_A.png
Uso:      python codigo/painel.py

Regras: receitas da DCA I-C ("Receitas Brutas Realizadas") e despesas da DCA I-D ("Despesas
Empenhadas"); cada variável é uma conta exata da hierarquia, ou, para a cota do ICMS e o FPM, a
soma das contas de nível mais alto identificadas por código e rótulo (rubricas_receita.py), o que
atravessa as mudanças do ementário de 2018 e 2022. Valores reais em reais de 2025 (média anual do
IPCA). População: estimativas do IBGE; 2022 = Censo; 2023 = média entre o Censo 2022 e a estimativa
de 2024. Nenhum ausente vira zero: município-ano sem DCA fica de fora.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
import pandas as pd
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon

from rubricas_receita import extrai, de_dca_api
from simulacao_ibs import gini_pond, simula, CENARIOS

RAIZ = Path(__file__).resolve().parents[1]
BR, PN = RAIZ / "dados" / "brutos", RAIZ / "dados" / "brutos" / "painel"
TR, RES, ORIG = RAIZ / "dados" / "tratados", RAIZ / "resultados", RAIZ / "dados" / "original"
ANOS = range(2016, 2026)
AZUL, LARANJA, CINZA = "#2a78d6", "#eb6834", "#555555"
plt.rcParams.update({"font.family": "serif", "font.serif": ["FreeSerif", "DejaVu Serif"], "font.size": 11,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#dddddd", "grid.linewidth": 0.6, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA, "savefig.dpi": 300})


# ---------------------------------------------------------------- leitura
def segs(cod, prefixo):
    if not isinstance(cod, str) or not cod.startswith(prefixo):
        return None
    try:
        return [int(x) for x in cod[len(prefixo):].split(".")]
    except ValueError:
        return None


def nivel(cod, prefixo, alvo):
    s = segs(cod, prefixo)
    return s is not None and s[:len(alvo)] == list(alvo) and all(v == 0 for v in s[len(alvo):])


def unico(df, mascara):
    sub = df[mascara]
    return float(sub.valor.iloc[0]) if len(sub) == 1 else np.nan


def receitas(ano):
    arq = PN / f"siconfi_dca_ic_ba_{ano}.csv.gz"
    if not arq.exists():
        arq = BR / f"siconfi_dca_ic_ba_{ano}.csv.gz"
    d = pd.read_csv(arq)
    d = d[d.coluna == "Receitas Brutas Realizadas"]
    out = []
    for cod, g in d.groupby("cod_ibge"):
        v, _ = extrai(de_dca_api(g))
        out.append({"cod_ibge": cod, "ano": ano,
                    "rec_corrente": unico(g, g.cod_conta.apply(lambda c: nivel(c, "RO", [1, 0]))),
                    "rec_tributaria": unico(g, g.cod_conta.apply(lambda c: nivel(c, "RO", [1, 1]))),
                    "cota_icms": v["icms_cota"], "fpm": v["fpm"]})
    return pd.DataFrame(out)


def despesas(ano):
    arq = PN / f"siconfi_dca_id_ba_{ano}.csv.gz"
    if not arq.exists():
        return pd.DataFrame(columns=["cod_ibge", "ano"])
    d = pd.read_csv(arq)
    d = d[d.coluna == "Despesas Empenhadas"]
    out = []
    for cod, g in d.groupby("cod_ibge"):
        out.append({"cod_ibge": cod, "ano": ano,
                    "desp_corrente": unico(g, g.cod_conta.apply(lambda c: nivel(c, "DO", [3, 0]))),
                    "desp_capital": unico(g, g.cod_conta.apply(lambda c: nivel(c, "DO", [4, 0])))})
    return pd.DataFrame(out)


def populacao():
    p = pd.read_csv(PN / "sidra_populacao_serie_ba.csv").rename(columns={"Município (Código)": "cod_ibge", "Ano": "ano", "valor_num": "populacao"})
    p = p[["cod_ibge", "ano", "populacao"]].dropna()
    p["ano"] = p.ano.astype(int)
    p["pop_fonte"] = "estimativa IBGE (6579)"
    c = pd.read_csv(BR / "sidra_censo2022_ba.csv")
    c = c[c["Variável (Código)"] == 93].rename(columns={"Município (Código)": "cod_ibge", "valor_num": "populacao"})[["cod_ibge", "populacao"]]
    c22 = c.assign(ano=2022, pop_fonte="Censo 2022 (4714)")
    p24 = p[p.ano == 2024].set_index("cod_ibge").populacao
    c23 = c.assign(ano=2023, populacao=(c.set_index("cod_ibge").populacao + p24.reindex(c.cod_ibge).values).values / 2,
                   pop_fonte="média entre Censo 2022 e estimativa 2024")
    p = pd.concat([p[~p.ano.isin([2022, 2023])], c22, c23], ignore_index=True)
    return p[p.ano.isin(ANOS)]


def pib():
    d = pd.read_csv(PN / "sidra_pib_serie_ba.csv").rename(columns={"Município (Código)": "cod_ibge", "Ano": "ano", "valor_num": "pib_mil"})
    d = d[d["Variável (Código)"] == 37][["cod_ibge", "ano", "pib_mil"]]
    d["ano"] = d.ano.astype(int)
    return d


def monta():
    rec = pd.concat([receitas(a) for a in ANOS], ignore_index=True)
    desp = pd.concat([despesas(a) for a in ANOS], ignore_index=True)
    mun = pd.read_csv(BR / "ibge_municipios_ba.csv")
    reg = pd.read_csv(PN / "ibge_regioes_ba.csv")[["cod_ibge", "cod_regiao_imediata", "regiao_imediata", "cod_regiao_intermediaria"]]
    defl = pd.read_csv(ORIG / "deflator_ipca.csv")[["ano", "fator_deflator"]]
    base = pd.MultiIndex.from_product([mun.cod_ibge, ANOS], names=["cod_ibge", "ano"]).to_frame(index=False)
    df = (base.merge(mun, on="cod_ibge").merge(reg, on="cod_ibge", how="left")
          .merge(rec, on=["cod_ibge", "ano"], how="left").merge(desp, on=["cod_ibge", "ano"], how="left")
          .merge(populacao(), on=["cod_ibge", "ano"], how="left").merge(pib(), on=["cod_ibge", "ano"], how="left")
          .merge(defl, on="ano", how="left"))
    # 2024 e 2025: receitas da base principal, que completa com o RREO quem não entregou a DCA
    b = pd.read_csv(TR / "base_municipios_2024_2025.csv")[["cod_ibge", "ano", "rec_corrente", "rec_tributaria", "cota_icms", "fpm", "fonte_receita"]]
    df = df.merge(b, on=["cod_ibge", "ano"], how="left", suffixes=("", "_base"))
    for c in ("rec_corrente", "rec_tributaria", "cota_icms", "fpm"):
        df[c] = df[c].where(df[c].notna(), df[f"{c}_base"])
    df = df.drop(columns=[c for c in df.columns if c.endswith("_base")])
    df["fonte_receita"] = df.fonte_receita.where(df.ano >= 2024, np.where(df.cota_icms.notna(), "DCA Anexo I-C", "sem DCA"))
    for c in ("rec_corrente", "rec_tributaria", "cota_icms", "fpm", "desp_corrente", "desp_capital"):
        df[f"{c}_pc_real"] = df[c] * df.fator_deflator / df.populacao
    df["pib_pc_real"] = df.pib_mil * 1000 * df.fator_deflator / df.populacao
    df.to_csv(TR / "painel_municipios_2016_2025.csv", index=False, encoding="utf-8-sig")
    return df


# ---------------------------------------------------------------- 1. concentração na década
def decada(df):
    linhas = []
    for a in ANOS:
        d = df[(df.ano == a) & df.cota_icms.notna() & df.populacao.notna()].reset_index(drop=True)
        c = simula(d, CENARIOS["A"])
        delta = c - d.cota_icms
        r = {"ano": a, "municipios": len(d), "montante_bi_real": (d.cota_icms * d.fator_deflator).sum() / 1e9,
             "gini_observado": gini_pond(d.cota_icms / d.populacao, d.populacao),
             "gini_A": gini_pond(c / d.populacao, d.populacao),
             "ganham_A": int((delta > 0).sum()), "redistribuido_pct_A": 100 * delta[delta > 0].sum() / d.cota_icms.sum(),
             "dez_maiores_pct": 100 * np.sort(d.cota_icms.values)[-10:].sum() / d.cota_icms.sum()}
        for mun in ("Barreiras", "Camaçari"):
            m = d.municipio == mun
            r[f"{mun.lower().replace('ç', 'c')}_var_A_pct"] = 100 * (c[m].iloc[0] / d.cota_icms[m].iloc[0] - 1) if m.any() else np.nan
        linhas.append(r)
    t = pd.DataFrame(linhas)
    t.round(4).to_csv(RES / "painel_concentracao_decada.csv", index=False)
    # elasticidade da cota por habitante ao PIB por habitante, ano a ano (PIB do próprio ano até 2023;
    # em 2024 e 2025, o de 2023, último publicado)
    pib23 = df[df.ano == 2023].set_index("cod_ibge").pib_mil
    el = []
    for a in ANOS:
        d = df[(df.ano == a) & df.cota_icms.notna() & df.populacao.notna()].reset_index(drop=True)
        pibx = d.pib_mil if a <= 2023 else d.cod_ibge.map(pib23)
        ok = pibx.notna()
        d, pibx = d[ok].reset_index(drop=True), pibx[ok].reset_index(drop=True)
        x = np.log(pibx * 1000 / d.populacao)
        c = simula(d, CENARIOS["A"])
        el.append({"ano": a, "municipios": len(d), "pib_de": min(a, 2023),
                   "elasticidade_observada": np.polyfit(x, np.log(d.cota_icms / d.populacao), 1)[0],
                   "elasticidade_A": np.polyfit(x, np.log(c / d.populacao), 1)[0]})
    pd.DataFrame(el).round(4).to_csv(RES / "painel_elasticidade_por_ano.csv", index=False)
    return t


# ---------------------------------------------------------------- 2. gasto, cota e FPM (efeitos fixos)
def fe_cluster(df, y, xs, grupo, cluster):
    """MQO com efeitos fixos de município e de ano (variáveis binárias) e erros agrupados (CR1)."""
    d = df.dropna(subset=[y] + xs + [cluster]).copy()
    X = d[xs].to_numpy(float)
    D = pd.get_dummies(d[grupo].astype(str), drop_first=True).to_numpy(float)
    T = pd.get_dummies(d.ano.astype(str), drop_first=True).to_numpy(float)
    Z = np.column_stack([X, np.ones(len(d)), D, T])
    yy = d[y].to_numpy(float)
    ZtZi = np.linalg.pinv(Z.T @ Z)
    b = ZtZi @ Z.T @ yy
    e = yy - Z @ b
    n, k = Z.shape
    G = d[cluster].nunique()
    meat = np.zeros((k, k))
    for _, idx in d.groupby(cluster).indices.items():
        s = Z[idx].T @ e[idx]
        meat += np.outer(s, s)
    V = ZtZi @ meat @ ZtZi * (G / (G - 1)) * ((n - 1) / (n - k))
    kx = len(xs)
    r2w = 1 - (e @ e) / np.sum((yy - d.groupby(grupo)[y].transform("mean").to_numpy()) ** 2)
    return b[:kx], V[:kx, :kx], n, G, r2w


def wald_igual(b, V, i, j):
    dif = b[i] - b[j]
    ep = np.sqrt(V[i, i] + V[j, j] - 2 * V[i, j])
    from scipy.stats import t as tdist
    return dif, ep, 2 * (1 - tdist.cdf(abs(dif / ep), df=200))


def gasto(df):
    """Equação (3): despesa corrente por habitante sobre cota do ICMS, FPM e PIB por habitante,
    com efeitos fixos de município e de ano (2016-2023, último ano com PIB municipal)."""
    p = df[df.ano <= 2023].copy()
    xs = ["cota_icms_pc_real", "fpm_pc_real", "pib_pc_real"]
    media = p.groupby("cod_ibge").cota_icms_pc_real.mean()
    cauda = media[media > 3000].index                     # cota média acima de R$ 3 mil por habitante
    w = p.copy()
    for c in xs + ["desp_corrente_pc_real"]:
        lo, hi = w[c].quantile([0.01, 0.99])
        w[c] = w[c].clip(lo, hi)
    especs = [
        ("(1) Despesa corrente", p, "desp_corrente_pc_real", "cod_ibge"),
        ("(2) Despesa corrente, erros por região imediata", p, "desp_corrente_pc_real", "cod_regiao_imediata"),
        ("(3) Despesa corrente, sem a cauda", p[~p.cod_ibge.isin(cauda)], "desp_corrente_pc_real", "cod_ibge"),
        ("(4) Receita tributária própria", p, "rec_tributaria_pc_real", "cod_ibge"),
        ("(5) Despesa corrente, valores aparados em 1%", w, "desp_corrente_pc_real", "cod_ibge"),
    ]
    linhas, testes = [], []
    for nome, d, y, cl in especs:
        b, V, n, G, r2 = fe_cluster(d, y, xs, "cod_ibge", cl)
        se = np.sqrt(np.diag(V))
        for j, x in enumerate(xs):
            linhas.append({"especificacao": nome, "variavel": x, "coef": b[j], "ep": se[j], "t": b[j] / se[j]})
        nmun = d.dropna(subset=[y] + xs).cod_ibge.nunique()
        linhas += [{"especificacao": nome, "variavel": "N", "coef": n},
                   {"especificacao": nome, "variavel": "municipios", "coef": nmun},
                   {"especificacao": nome, "variavel": "clusters", "coef": G},
                   {"especificacao": nome, "variavel": "R2_within", "coef": r2}]
        dif, ep, pv = wald_igual(b, V, 0, 1)
        dif2, ep2, pv2 = wald_igual(b, V, 0, 2)
        testes.append({"especificacao": nome, "icms_menos_fpm": dif, "ep": ep, "p": pv,
                       "icms_menos_pib": dif2, "ep_pib": ep2, "p_pib": pv2})
    # volatilidade da cota por habitante na década (coeficiente de variação dentro do município)
    cv = p.groupby("cod_ibge").cota_icms_pc_real.agg(lambda s: s.std() / s.mean())
    vol = {"cauda": [int(c) for c in cauda], "cv_mediano_cauda": float(cv[cv.index.isin(cauda)].median()),
           "cv_mediano_demais": float(cv[~cv.index.isin(cauda)].median())}
    json.dump(vol, open(RES / "painel_volatilidade_cota.json", "w"), indent=1)
    pd.DataFrame(linhas).to_csv(RES / "painel_gasto_cota_fpm.csv", index=False)
    pd.DataFrame(testes).to_csv(RES / "painel_testes_igualdade.csv", index=False)
    return pd.DataFrame(linhas), pd.DataFrame(testes)


# ---------------------------------------------------------------- 3. figuras
def figura_decada(t):
    plt.rcParams.update({"font.family": "serif", "font.serif": ["FreeSerif", "DejaVu Serif"], "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                         "grid.color": "#dddddd", "grid.linewidth": 0.6, "axes.edgecolor": "#bbbbbb",
                         "axes.labelcolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA, "savefig.dpi": 300})
    fig, ax = plt.subplots(figsize=(6.0, 2.9))
    ax.plot(t.ano, t.gini_observado, color=AZUL, marker="o", ms=4.5, lw=2, label="Cota do ICMS observada")
    ax.plot(t.ano, t.gini_A, color=LARANJA, marker="s", ms=4.5, lw=2, label="Cota pela regra do IBS (cenário A)")
    ax.set_ylim(0, max(0.45, t.gini_observado.max() * 1.15))
    ax.set_xticks(list(ANOS))
    ax.set_ylabel("Gini da cota por habitante")
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ",")))
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8.5, loc="center left", bbox_to_anchor=(0.01, 0.55))
    fig.tight_layout()
    fig.savefig(RES / "figura5_concentracao_decada.png")
    plt.close(fig)


def resumo_mapa():
    """Números citados na descrição do mapa (Seção 4.3)."""
    d = pd.read_csv(TR / "simulacao_municipios_2025.csv").merge(
        pd.read_csv(PN / "ibge_regioes_ba.csv")[["cod_ibge", "mesorregiao"]], on="cod_ibge")
    forte = d[d.var_A_pct < -50]
    meso = d.groupby("mesorregiao").agg(municipios=("municipio", "size"), ganham=("delta_A", lambda v: int((v > 0).sum())),
                                        var_mediana=("var_A_pct", "median"))
    out = {"perdem_mais_50pct_por_meso": forte.mesorregiao.value_counts().to_dict(),
           "por_meso": meso.round(1).reset_index().to_dict(orient="records")}
    json.dump(out, open(RES / "painel_mapa_resumo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def figura_mapa():
    g = json.load(open(PN / "malha_municipios_ba.geojson", encoding="utf-8"))
    s = pd.read_csv(TR / "simulacao_municipios_2025.csv").set_index("cod_ibge").var_A_pct
    faixas = [(-100, -50, "#b2401c"), (-50, -10, "#eb6834"), (-10, 0, "#f6c0a6"),
              (0, 25, "#bcd6f3"), (25, 75, "#6fa3e3"), (75, 1e9, "#2a78d6")]
    fig, ax = plt.subplots(figsize=(5.2, 5.6))
    patches, cores = [], []
    for f in g["features"]:
        pr = f.get("properties", {})
        cod = int(pr.get("codarea") or pr.get("CD_MUN") or pr.get("cod_ibge"))
        v = s.get(cod, np.nan)
        cor = "#e6e6e6" if np.isnan(v) else next(c for lo, hi, c in faixas if lo <= v < hi)
        geo = f["geometry"]
        polys = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        for poly in polys:
            patches.append(Polygon(np.array(poly[0]), closed=True))
            cores.append(cor)
    ax.add_collection(PatchCollection(patches, facecolor=cores, edgecolor="white", linewidths=0.25))
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.axis("off")
    rot = ["perde mais de 50%", "perde de 10% a 50%", "perde até 10%", "ganha até 25%", "ganha de 25% a 75%", "ganha mais de 75%", "sem dados (Anagé)"]
    from matplotlib.patches import Patch
    hs = [Patch(facecolor=c, edgecolor="none") for *_, c in faixas] + [Patch(facecolor="#e6e6e6", edgecolor="none")]
    ax.legend(hs, rot, title="Variação da cota, cenário A", fontsize=8, title_fontsize=8.5, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(RES / "figura6_mapa_cenario_A.png")
    plt.close(fig)


if __name__ == "__main__":
    df = monta()
    print("Painel:", df.groupby("ano")[["cota_icms", "desp_corrente", "pib_mil", "populacao"]].count().to_string())
    t = decada(df)
    print(t.round(3).to_string(index=False))
    lin, tes = gasto(df)
    print(lin.round(4).to_string(index=False))
    print(tes.round(4).to_string(index=False))
    figura_decada(t)
    resumo_mapa()
    if (PN / "malha_municipios_ba.geojson").exists():
        figura_mapa()
    print("Pronto.")
