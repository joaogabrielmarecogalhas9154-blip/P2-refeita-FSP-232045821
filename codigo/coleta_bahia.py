"""
P2 refeita - Finanças do Setor Público (UnB) - Coleta dos dados brutos dos 417 municípios da Bahia

O que baixa (tudo de fontes oficiais, sem alterar valores):
  1. Lista dos municípios da Bahia (IBGE, API de localidades)
  2. DCA Anexo I-C (receitas) de cada município, 2024 e 2025 (Tesouro Nacional, Siconfi)
     -> cota-parte do ICMS, ISS, receitas correntes e deduções do FUNDEB
  3. RREO Anexo 03 do 6º bimestre para quem não entregou a DCA (Siconfi)
  4. População estimada 2024-2025 (IBGE, tabela 6579), Censo 2022 com área territorial (tabela 4714)
     e PIB municipal com valor adicionado por setor (tabela 5938, três últimos anos)

Uso: python codigo/coleta_bahia.py        (no Colab, use o notebook P2R_coleta_colab.ipynb)
Saídas em dados/brutos/ (as respostas do Siconfi ficam em cache em dados/brutos/cache_siconfi/, então,
se a conexão cair, basta rodar de novo que ele continua de onde parou).
Nenhum valor ausente é substituído por zero: o que faltar fica registrado em dados/brutos/log_coleta.csv.
"""
import json
import os
import time
from datetime import datetime

import pandas as pd
import requests

UF = 29                      # Bahia
ANOS = [2024, 2025]          # 2025: último exercício com DCA completa
SICONFI = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
SIDRA = "https://apisidra.ibge.gov.br/values"
OUT = os.path.join("dados", "brutos")
CACHE = os.path.join(OUT, "cache_siconfi")
os.makedirs(CACHE, exist_ok=True)
log = []


def registrar(fonte, detalhe, status, n=None):
    log.append({"data_hora": datetime.now().isoformat(timespec="seconds"), "fonte": fonte,
                "detalhe": detalhe, "status": status, "linhas": n})


def get_json(url, params=None, tentativas=6):
    erro = ""
    for i in range(tentativas):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r.json()
            erro = f"HTTP {r.status_code}"
            if r.status_code == 429:          # limite de requisições: espera mais
                time.sleep(15 * (i + 1))
                continue
        except Exception as e:
            erro = repr(e)
        time.sleep(3 * (i + 1))
    raise RuntimeError(erro)


def siconfi_paginado(recurso, params):
    itens, offset = [], 0
    while True:
        d = get_json(f"{SICONFI}/{recurso}", {**params, "offset": offset})
        itens += d.get("items", [])
        if not d.get("hasMore"):
            return itens
        offset += d.get("limit", len(d.get("items", []))) or 0
        time.sleep(0.7)


# ------------------------------------------------------------------ 1. municípios
def municipios():
    try:
        d = get_json(f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{UF}/municipios")
        df = pd.DataFrame([{"cod_ibge": m["id"], "municipio": m["nome"]} for m in d])
        fonte = "IBGE localidades"
    except Exception as e:
        # reserva: a lista sai da própria tabela de população do SIDRA ("Abaíra - BA")
        print(f"  API de localidades indisponível ({e}); usando a lista do SIDRA")
        p = pd.read_csv(os.path.join(OUT, "sidra_populacao_ba.csv"), dtype=str)
        cod = [c for c in p.columns if c.startswith("Município (Código)")][0]
        nom = [c for c in p.columns if c == "Município"][0]
        df = p[[cod, nom]].drop_duplicates().rename(columns={cod: "cod_ibge", nom: "municipio"})
        df["municipio"] = df.municipio.str.replace(r" - BA$", "", regex=True)
        df["cod_ibge"] = df.cod_ibge.astype(int)
        fonte = "IBGE SIDRA (lista de reserva)"
    df = df.sort_values("cod_ibge")
    df.to_csv(os.path.join(OUT, "ibge_municipios_ba.csv"), index=False, encoding="utf-8-sig")
    registrar(fonte, "municípios da Bahia", "OK", len(df))
    print(f"{len(df)} municípios da Bahia")
    return df


# ------------------------------------------------------------------ 2 e 3. Siconfi
def coleta_siconfi(mun):
    total = len(mun) * len(ANOS)
    feitos = 0
    for ano in ANOS:
        for cod, nome in zip(mun.cod_ibge, mun.municipio):
            feitos += 1
            arq = os.path.join(CACHE, f"dca_{ano}_{cod}.json")
            if not os.path.exists(arq):
                try:
                    itens = siconfi_paginado("dca", {"an_exercicio": ano, "id_ente": cod, "no_anexo": "DCA-Anexo I-C"})
                    json.dump(itens, open(arq, "w", encoding="utf-8"))
                    time.sleep(0.7)
                except Exception as e:
                    registrar("Siconfi DCA I-C", f"{nome} {ano}", f"ERRO {e}")
                    continue
            itens = json.load(open(arq, encoding="utf-8"))
            if not itens:   # DCA não entregue: tenta o RREO Anexo 03 (6º bimestre)
                arq_r = os.path.join(CACHE, f"rreo_{ano}_{cod}.json")
                if not os.path.exists(arq_r):
                    try:
                        it = siconfi_paginado("rreo", {"an_exercicio": ano, "nr_periodo": 6, "co_tipo_demonstrativo": "RREO",
                                                       "no_anexo": "RREO-Anexo 03", "co_esfera": "M", "id_ente": cod})
                        json.dump(it, open(arq_r, "w", encoding="utf-8"))
                        time.sleep(0.7)
                    except Exception as e:
                        registrar("Siconfi RREO 03", f"{nome} {ano}", f"ERRO {e}")
                        continue
                n_r = len(json.load(open(arq_r, encoding="utf-8")))
                registrar("Siconfi DCA I-C", f"{nome} {ano}", "SEM DADOS (DCA não entregue)", 0)
                registrar("Siconfi RREO 03", f"{nome} {ano}", "OK" if n_r else "SEM DADOS", n_r)
            else:
                registrar("Siconfi DCA I-C", f"{nome} {ano}", "OK", len(itens))
            if feitos % 25 == 0:
                print(f"  Siconfi: {feitos}/{total}")
    # junta o cache em arquivos brutos compactados (um por demonstrativo e ano)
    for tipo in ("dca", "rreo"):
        for ano in ANOS:
            frames = []
            for cod in mun.cod_ibge:
                arq = os.path.join(CACHE, f"{tipo}_{ano}_{cod}.json")
                if os.path.exists(arq):
                    it = json.load(open(arq, encoding="utf-8"))
                    if it:
                        frames.append(pd.DataFrame(it))
            if frames:
                nome = "siconfi_dca_ic" if tipo == "dca" else "siconfi_rreo03"
                pd.concat(frames, ignore_index=True).to_csv(
                    os.path.join(OUT, f"{nome}_ba_{ano}.csv.gz"), index=False, encoding="utf-8-sig", compression="gzip")


# ------------------------------------------------------------------ 4. IBGE SIDRA
def sidra(caminho, arquivo, descricao):
    try:
        d = get_json(f"{SIDRA}{caminho}")
        df = pd.DataFrame(d[1:])
        df.columns = [d[0].get(c, c) for c in df.columns]
        df["valor_num"] = pd.to_numeric(df["Valor"], errors="coerce")   # '...', '-', 'X' viram NaN, nunca 0
        df.to_csv(os.path.join(OUT, arquivo), index=False, encoding="utf-8-sig")
        registrar("IBGE SIDRA", descricao, "OK", len(df))
        print(f"  SIDRA OK: {descricao} ({len(df)} linhas)")
    except Exception as e:
        registrar("IBGE SIDRA", descricao, f"ERRO {e}")
        print(f"  SIDRA ERRO: {descricao}: {e}")


def coleta_ibge():
    ba = f"in%20n3%20{UF}"
    sidra(f"/t/6579/n6/{ba}/v/all/p/2024,2025", "sidra_populacao_ba.csv", "População estimada 2024-2025 (6579)")
    sidra(f"/t/4714/n6/{ba}/v/all/p/2022", "sidra_censo2022_ba.csv", "Censo 2022: população, área e densidade (4714)")
    sidra(f"/t/5938/n6/{ba}/v/all/p/last%203", "sidra_pib_ba.csv", "PIB e valor adicionado por setor (5938)")


if __name__ == "__main__":
    import traceback
    t0 = time.time()
    try:
        coleta_ibge()            # primeiro o IBGE: a lista de municípios tem reserva nele
        mun = municipios()
        coleta_siconfi(mun)
        print(f"\nConcluído em {(time.time() - t0) / 60:.0f} min. Veja dados/brutos/log_coleta.csv")
    except Exception:
        registrar("execução", "erro inesperado", traceback.format_exc(limit=3))
        print("\n*** A coleta parou por um erro. Copie a mensagem abaixo e mande para o Claude: ***\n")
        traceback.print_exc()
    finally:                     # o log é gravado sempre, mesmo se der erro no meio
        pd.DataFrame(log).to_csv(os.path.join(OUT, "log_coleta.csv"), index=False, encoding="utf-8-sig")
