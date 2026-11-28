# -*- coding: utf-8 -*-
"""Figuras 2, 3 e 4 do artigo e a trajetória de Barreiras e Camaçari (2016-2025).

A Figura 1 sai do bibliometrix (bibliometria/bibliometria.R).

Entradas: dados/tratados/simulacao_municipios_2025.csv e resultados/transicao_barreiras_camacari.csv
          (codigo/simulacao_ibs.py) e dados/original/tratado_municipios.csv (base do trabalho anterior,
          valores em reais de 2025 pela média anual do IPCA)
Saídas:   resultados/figura2_variacao_por_cota.png, figura3_trajetoria.png, figura4_transicao.png
          dados/tratados/trajetoria_barreiras_camacari.csv
Uso:      python codigo/figuras.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
TR, RES, ORIG = RAIZ / "dados" / "tratados", RAIZ / "resultados", RAIZ / "dados" / "original"
AZUL, LARANJA, AGUA = "#2a78d6", "#eb6834", "#1baf7a"
TINTA, CINZA, GRADE = "#222222", "#555555", "#dddddd"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["FreeSerif", "Times New Roman", "DejaVu Serif"],
    "font.size": 11, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": CINZA, "xtick.color": CINZA,
    "ytick.color": CINZA, "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
})
fmt_br = mt.FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
menos = mt.FuncFormatter(lambda v, _: f"{v:.0f}".replace("-", "−"))


def figura2(d):
    fig, ax = plt.subplots(figsize=(5.85, 3.6))
    grupos = [("Serviços ou administração pública", d.setor_maior_peso.isin(["Serviços", "Administração pública"]), AZUL, "o"),
              ("Indústria", d.setor_maior_peso.eq("Indústria"), LARANJA, "s"),
              ("Agropecuária", d.setor_maior_peso.eq("Agropecuária"), AGUA, "^")]
    for nome, m, cor, mk in grupos:
        ax.scatter(d.cota_pc[m], d.var_A_pct[m], s=16, c=cor, marker=mk, edgecolors="white", linewidths=0.4,
                   label=f"{nome} ({m.sum()})", zorder=3)
    media = d.cota_icms.sum() / d.populacao.sum()
    ax.axvline(media, color="#777777", ls="--", lw=0.9)
    ax.text(media * 0.97, 172, "média do estado", color="#777777", fontsize=8.5, va="bottom", ha="right")
    ax.axhline(0, color=CINZA, lw=0.9)
    destaques = {"Salvador": (-42, -16), "Feira de Santana": (-72, -15), "Barreiras": (7, 7),
                 "Camaçari": (7, 9), "São Francisco do Conde": (-95, 10)}
    for mun, (dx, dy) in destaques.items():
        r = d[d.municipio == mun].iloc[0]
        ax.scatter(r.cota_pc, r.var_A_pct, s=60, facecolors="none", edgecolors=TINTA, linewidths=1.1, zorder=4)
        ax.annotate(mun, (r.cota_pc, r.var_A_pct), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=TINTA)
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(mt.FixedLocator([300, 500, 1000, 2000, 5000]))
    ax.xaxis.set_major_formatter(fmt_br)
    ax.xaxis.set_minor_formatter(mt.NullFormatter())
    ax.yaxis.set_major_formatter(menos)
    ax.set_xlabel("Cota-parte do ICMS em 2025, R$ por habitante (escala logarítmica)")
    ax.set_ylabel("Variação com a regra do IBS, cenário A (%)")
    ax.legend(title="Setor com maior peso no valor adicionado (municípios)", fontsize=8.5, title_fontsize=8.5,
              frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(RES / "figura2_variacao_por_cota.png")
    plt.close(fig)


def figura3(d):
    t = pd.read_csv(ORIG / "tratado_municipios.csv")
    t = t[t.ano.between(2016, 2025)][["municipio", "ano", "rec_icms_cota_real", "rec_corrente_real", "rec_tributaria_real", "rec_fpm_real"]]
    sim = d.set_index("municipio").cota_ibs_A
    t["cota_ibs_A_2025"] = t.municipio.map(sim).where(t.ano == 2025)
    t.to_csv(TR / "trajetoria_barreiras_camacari.csv", index=False, encoding="utf-8-sig")
    fig, ax = plt.subplots(figsize=(5.9, 2.85))
    for mun, cor, mk in (("Barreiras", AZUL, "o"), ("Camaçari", LARANJA, "s")):
        g = t[t.municipio == mun]
        ax.plot(g.ano, g.rec_icms_cota_real / 1e6, color=cor, marker=mk, ms=4.5, lw=2, label=f"{mun}: cota do ICMS observada")
        y0, y1 = g.rec_icms_cota_real.iloc[-1] / 1e6, sim[mun] / 1e6
        ax.plot([2025, 2025.35], [y0, y1], color=cor, ls=":", lw=1.2)
        ax.scatter([2025.35], [y1], s=55, facecolors="white", edgecolors=cor, linewidths=1.6, marker=mk, zorder=4,
                   label=f"{mun}: cota simulada pela regra do IBS (2025)")
        ax.annotate(f"R$ {y1:.1f} mi".replace(".", ","), (2025.35, y1), xytext=(7, -3), textcoords="offset points", fontsize=8.5, color=TINTA)
    ax.set_xticks(range(2016, 2026))
    ax.set_xlim(2015.6, 2026.4)
    ax.set_ylim(0, 800)
    ax.set_yticks(range(0, 801, 100))
    ax.set_ylabel("R$ milhões de 2025 (IPCA)")
    ax.grid(axis="x", visible=False)
    h, l = ax.get_legend_handles_labels()
    ordem = [0, 1, 2, 3]
    ax.legend([h[i] for i in ordem], [l[i] for i in ordem], fontsize=8.5, frameon=False, loc="center left", bbox_to_anchor=(0.01, 0.48))
    fig.tight_layout()
    fig.savefig(RES / "figura3_trajetoria.png")
    plt.close(fig)


def figura4():
    tr = pd.read_csv(RES / "transicao_barreiras_camacari.csv")
    anos = [2029, 2030, 2031, 2032, 2033, 2040, 2050, 2060, 2070, 2077, 2078]
    fig, ax = plt.subplots(figsize=(6.0, 2.85))
    for mun, cor, mk in (("Barreiras", AZUL, "o"), ("Camaçari", LARANJA, "s")):
        g = tr[(tr.municipio == mun) & tr.ano.isin(anos)]
        ax.plot(g.ano, g.var_pct, color=cor, marker=mk, ms=4.5, lw=2, label=mun)
    for x, rot, ha, dx in ((2033, "fim do ICMS", "left", 0.6), (2078, "fim da retenção", "right", -0.6)):
        ax.axvline(x, color="#777777", ls="--", lw=0.9)
        ax.text(x + dx, 2.5, rot, color="#777777", fontsize=8.5, ha=ha, va="bottom")
    ax.axhline(0, color=CINZA, lw=0.9)
    ax.set_ylim(-72, 8)
    ax.yaxis.set_major_formatter(menos)
    ax.set_xlabel("Ano")
    ax.set_ylabel("Variação da cota frente à regra\natual, cenário A (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(fontsize=8.5, frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(RES / "figura4_transicao.png")
    plt.close(fig)


def figura_desvinculacao(d, serie=None):
    """Cota por habitante contra PIB por habitante (2025), regra atual e regra do IBS; se houver a
    série do painel, um segundo quadro com a elasticidade ano a ano (2016-2025)."""
    n = 2 if serie is not None else 1
    fig, axs = plt.subplots(1, n, figsize=(6.0 if n == 1 else 6.5, 3.3), gridspec_kw={"width_ratios": [1.45, 1]} if n == 2 else None)
    ax = axs[0] if n == 2 else axs
    x = d.pib_pc_2023
    for nome, c, cor, mk in (("Regra atual (ICMS)", d.cota_icms, AZUL, "o"), ("Regra do IBS (A)", d.cota_ibs_A, LARANJA, "s")):
        y = c / d.populacao
        ax.scatter(x, y, s=10, c=cor, marker=mk, edgecolors="white", linewidths=0.3, alpha=0.9, zorder=3)
        b = np.polyfit(np.log(x), np.log(y), 1)
        xx = np.linspace(np.log(x).min(), np.log(x).max(), 50)
        ax.plot(np.exp(xx), np.exp(np.polyval(b, xx)), color=cor, lw=1.6, zorder=4,
                label=f"{nome}: elasticidade {b[0]:.2f}".replace(".", ",").replace("-", "−"))
    ax.set_xscale("log"); ax.set_yscale("log")
    for eixo in (ax.xaxis, ax.yaxis):
        eixo.set_major_formatter(fmt_br); eixo.set_minor_formatter(mt.NullFormatter())
    ax.xaxis.set_major_locator(mt.FixedLocator([10000, 30000, 100000, 300000]))
    ax.yaxis.set_major_locator(mt.FixedLocator([200, 500, 1000, 2000, 5000]))
    ax.set_xlabel("PIB por habitante, 2023 (R$, escala log.)", fontsize=9.5)
    ax.set_ylabel("Cota por habitante, 2025 (R$, escala log.)", fontsize=9.5)
    ax.tick_params(labelsize=9)
    ax.legend(fontsize=7.8, frameon=True, framealpha=0.9, edgecolor="none", loc="upper left")
    if n == 2:
        ax2 = axs[1]
        ax2.plot(serie.ano, serie.elasticidade_observada, color=AZUL, marker="o", ms=4, lw=2, label="Regra atual")
        ax2.plot(serie.ano, serie.elasticidade_A, color=LARANJA, marker="s", ms=4, lw=2, label="Regra do IBS (A)")
        ax2.axhline(0, color=CINZA, lw=0.9)
        ax2.set_ylim(-0.2, 1.0)
        ax2.set_xticks([2016, 2019, 2022, 2025])
        ax2.tick_params(labelsize=9)
        ax2.set_ylabel("Elasticidade cota–PIB", fontsize=9.5)
        ax2.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",").replace("-", "−")))
        ax2.grid(axis="x", visible=False)
        ax2.legend(fontsize=7.8, frameon=False, loc="center right")
        ax.set_title("(a) Municípios, 2025", fontsize=9.5, color=CINZA)
        ax2.set_title("(b) Elasticidade por ano", fontsize=9.5, color=CINZA)
    fig.tight_layout()
    fig.savefig(RES / "figura_desvinculacao.png")
    plt.close(fig)


if __name__ == "__main__":
    d = pd.read_csv(TR / "simulacao_municipios_2025.csv")
    figura2(d)
    figura3(d)
    figura4()
    serie = RES / "painel_elasticidade_por_ano.csv"
    figura_desvinculacao(d, pd.read_csv(serie) if serie.exists() else None)
    print("Figuras gravadas em", RES)
