# -*- coding: utf-8 -*-
"""Tratamento: monta a base municipal de 2024 e 2025 usada na simulação.

Entrada: dados/brutos/ (Siconfi DCA I-C e RREO 03, IBGE SIDRA, IMED da SEC-BA)
Saída:   dados/tratados/base_municipios_2024_2025.csv  (uma linha por município e ano)

Regras:
- receitas: DCA Anexo I-C, coluna "Receitas Brutas Realizadas" (antes das deduções do
  FUNDEB); para quem não entregou a DCA, RREO Anexo 03 do 6.º bimestre, coluna
  "TOTAL (ÚLTIMOS 12 MESES)";
- nenhum valor ausente vira zero: município sem DCA e sem RREO fica com NaN e sai da
  simulação daquele ano (Anagé em 2025);
- valores em reais correntes do próprio ano (cada comparação é feita dentro do ano).

Uso: python codigo/tratamento.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BR = RAIZ / "dados" / "brutos"
TR = RAIZ / "dados" / "tratados"
TR.mkdir(parents=True, exist_ok=True)

# contas da DCA Anexo I-C (receita orçamentária)
DCA = {
    "rec_corrente": "RO1.0.0.0.00.0.0",       # Receitas Correntes
    "rec_tributaria": "RO1.1.0.0.00.0.0",     # Impostos, Taxas e Contribuições de Melhoria
    "iss": "RO1.1.1.4.51.0.0",                # Impostos sobre Serviços
    "fpm": "RO1.7.1.1.51.0.0",                # Cota-Parte do FPM
    "cota_icms": "RO1.7.2.1.50.0.0",          # Cota-Parte do ICMS
}
# linhas equivalentes do RREO Anexo 03 (receita corrente líquida)
RREO = {
    "rec_corrente": "ReceitasCorrentesLiquidasExcetoTransferenciasEFUNDEB",  # RECEITAS CORRENTES (I)
    "cota_icms": "RREO3CotaParteDoICMS",
    "rec_tributaria": "ReceitaTributariaLiquidaExcetoTransferenciasEFUNDEB",  # Impostos, Taxas e Contrib. de Melhoria
    "fpm": "RREO3CotaParteDoFPM",
    "iss": "ISSLiquidoExcetoTransferenciasEFUNDEB",
}


def receitas(ano):
    d = pd.read_csv(BR / f"siconfi_dca_ic_ba_{ano}.csv.gz")
    d = d[d.coluna == "Receitas Brutas Realizadas"]
    w = (d[d.cod_conta.isin(DCA.values())]
         .pivot_table(index="cod_ibge", columns="cod_conta", values="valor", aggfunc="sum"))
    w = w.rename(columns={v: k for k, v in DCA.items()}).reset_index()
    w["fonte_receita"] = "DCA Anexo I-C"
    r = pd.read_csv(BR / f"siconfi_rreo03_ba_{ano}.csv.gz")
    r = r[r.coluna == "TOTAL (ÚLTIMOS 12 MESES)"]
    rr = (r[r.cod_conta.isin(RREO.values())]
          .pivot_table(index="cod_ibge", columns="cod_conta", values="valor", aggfunc="sum"))
    rr = rr.rename(columns={v: k for k, v in RREO.items()}).reset_index()
    rr = rr[~rr.cod_ibge.isin(w.cod_ibge)]
    rr["fonte_receita"] = "RREO Anexo 03 (DCA não entregue)"
    out = pd.concat([w, rr], ignore_index=True)
    out["ano"] = ano
    return out


def ibge():
    mun = pd.read_csv(BR / "ibge_municipios_ba.csv")
    pop = pd.read_csv(BR / "sidra_populacao_ba.csv")
    pop = pop.rename(columns={"Município (Código)": "cod_ibge", "Ano": "ano", "valor_num": "populacao"})[["cod_ibge", "ano", "populacao"]]
    c = pd.read_csv(BR / "sidra_censo2022_ba.csv")
    area = c[c["Variável (Código)"] == 6318].rename(columns={"Município (Código)": "cod_ibge", "valor_num": "area_km2"})[["cod_ibge", "area_km2"]]
    p = pd.read_csv(BR / "sidra_pib_ba.csv").rename(columns={"Município (Código)": "cod_ibge"})
    def var(cod, ano, nome):
        s = p[(p["Variável (Código)"] == cod) & (p.Ano == ano)][["cod_ibge", "valor_num"]]
        return s.rename(columns={"valor_num": nome}).set_index("cod_ibge")
    econ = pd.concat([
        var(37, 2023, "pib_2023_mil"),
        var(498, 2021, "va_total_2021_mil"),
        var(513, 2021, "va_agro_2021_mil"),
        var(517, 2021, "va_industria_2021_mil"),
        var(6575, 2021, "va_servicos_2021_mil"),
        var(525, 2021, "va_adm_publica_2021_mil"),
    ], axis=1).reset_index()
    imed = pd.read_csv(BR / "imed" / "imed_ano_base_2025.csv", sep=";", decimal=",")
    imed = imed.rename(columns={"codigo_ibge": "cod_ibge"})[["cod_ibge", "imed"]]
    base = mun.merge(area, on="cod_ibge", how="left").merge(econ, on="cod_ibge", how="left").merge(imed, on="cod_ibge", how="left")
    return base, pop


def main():
    base, pop = ibge()
    rec = pd.concat([receitas(2024), receitas(2025)], ignore_index=True)
    linhas = []
    for ano in (2024, 2025):
        b = base.copy()
        b["ano"] = ano
        linhas.append(b)
    df = pd.concat(linhas, ignore_index=True)
    df = df.merge(pop, on=["cod_ibge", "ano"], how="left").merge(rec, on=["cod_ibge", "ano"], how="left")
    # variáveis derivadas
    df["cota_pc"] = df.cota_icms / df.populacao
    df["pib_pc_2023"] = df.pib_2023_mil * 1000 / df.populacao
    df["part_industria"] = df.va_industria_2021_mil / df.va_total_2021_mil
    df["part_agro"] = df.va_agro_2021_mil / df.va_total_2021_mil
    setores = {"va_agro_2021_mil": "Agropecuária", "va_industria_2021_mil": "Indústria",
               "va_servicos_2021_mil": "Serviços", "va_adm_publica_2021_mil": "Administração pública"}
    df["setor_maior_peso"] = df[list(setores)].idxmax(axis=1).map(setores)
    df["fonte_receita"] = df.fonte_receita.fillna("sem dados (DCA e RREO não entregues)")
    cols = ["cod_ibge", "municipio", "ano", "fonte_receita", "cota_icms", "rec_corrente", "rec_tributaria",
            "iss", "fpm", "populacao", "area_km2", "imed", "pib_2023_mil", "pib_pc_2023",
            "va_total_2021_mil", "va_agro_2021_mil", "va_industria_2021_mil", "va_servicos_2021_mil",
            "va_adm_publica_2021_mil", "part_industria", "part_agro", "setor_maior_peso", "cota_pc"]
    df = df[cols].sort_values(["ano", "cod_ibge"])
    df.to_csv(TR / "base_municipios_2024_2025.csv", index=False, encoding="utf-8-sig")
    for ano in (2024, 2025):
        s = df[df.ano == ano]
        print(f"{ano}: {s.cota_icms.notna().sum()} municípios com cota | montante R$ {s.cota_icms.sum() / 1e9:.2f} bi | "
              f"fonte: {s.fonte_receita.value_counts().to_dict()}")


if __name__ == "__main__":
    main()
