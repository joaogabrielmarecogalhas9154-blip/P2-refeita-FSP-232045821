"""
P2 refeita - Coleta complementar: painel 2016-2025 dos 417 municípios da Bahia

O que baixa (fontes oficiais, sem alterar valores):
  1. DCA Anexo I-C (receitas) de 2016 a 2023 (2024 e 2025 já estão em dados/brutos/)
  2. DCA Anexo I-D (despesas por natureza) de 2016 a 2025
  3. IBGE SIDRA: população estimada de todos os anos (tabela 6579) e PIB municipal de 2016 a 2023 (5938)
  4. IBGE localidades: regiões imediatas e intermediárias de cada município
  5. IBGE malhas: contorno dos municípios da Bahia (GeoJSON), para o mapa

Uso: python codigo/coleta_painel.py   (no Colab, use o notebook P2R_coleta_painel_colab.ipynb)
As respostas do Siconfi ficam em cache (pasta CACHE); se a conexão cair, rode de novo que ele
continua de onde parou. Nenhum valor ausente vira zero: o que faltar fica no log.
"""
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

import pandas as pd
import requests

UF = 29
ANOS_IC = list(range(2016, 2024))     # receitas: 2024 e 2025 já coletadas
ANOS_ID = list(range(2016, 2026))     # despesas: todos os anos
SICONFI = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
SIDRA = "https://apisidra.ibge.gov.br/values"
OUT = os.path.join("dados", "brutos", "painel")
CACHE = os.environ.get("CACHE_SICONFI", os.path.join(OUT, "cache_siconfi"))
TRABALHADORES = 3                      # consultas simultâneas ao Siconfi (a API limita a frequência)
os.makedirs(OUT, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)
log, trava = [], threading.Lock()


def registrar(fonte, detalhe, status, n=None):
    with trava:
        log.append({"data_hora": datetime.now().isoformat(timespec="seconds"), "fonte": fonte,
                    "detalhe": detalhe, "status": status, "linhas": n})


def get_json(url, params=None, tentativas=8):
    erro = ""
    for i in range(tentativas):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r.json()
            erro = f"HTTP {r.status_code}"
            if r.status_code == 429:
                time.sleep(20 * (i + 1))
                continue
        except Exception as e:
            erro = repr(e)
        time.sleep(4 * (i + 1))
    raise RuntimeError(erro)


def siconfi_paginado(recurso, params):
    itens, offset = [], 0
    while True:
        d = get_json(f"{SICONFI}/{recurso}", {**params, "offset": offset})
        itens += d.get("items", [])
        if not d.get("hasMore"):
            return itens
        offset += d.get("limit", len(d.get("items", []))) or 0
        time.sleep(0.5)


# ------------------------------------------------------------------ IBGE
def localidades():
    d = get_json(f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{UF}/municipios")
    linhas = []
    for m in d:
        ri = m.get("regiao-imediata") or {}
        rint = ri.get("regiao-intermediaria") or {}
        mi = m.get("microrregiao") or {}
        me = mi.get("mesorregiao") or {}
        linhas.append({"cod_ibge": m["id"], "municipio": m["nome"],
                       "cod_regiao_imediata": ri.get("id"), "regiao_imediata": ri.get("nome"),
                       "cod_regiao_intermediaria": rint.get("id"), "regiao_intermediaria": rint.get("nome"),
                       "cod_microrregiao": mi.get("id"), "microrregiao": mi.get("nome"),
                       "cod_mesorregiao": me.get("id"), "mesorregiao": me.get("nome")})
    df = pd.DataFrame(linhas).sort_values("cod_ibge")
    df.to_csv(os.path.join(OUT, "ibge_regioes_ba.csv"), index=False, encoding="utf-8-sig")
    registrar("IBGE localidades", "regiões dos municípios da Bahia", "OK", len(df))
    print(f"Regiões: {len(df)} municípios")
    return df


def malha():
    url = (f"https://servicodados.ibge.gov.br/api/v3/malhas/estados/{UF}"
           "?formato=application/vnd.geo+json&intrarregiao=municipio&qualidade=minima")
    try:
        g = get_json(url)
        json.dump(g, open(os.path.join(OUT, "malha_municipios_ba.geojson"), "w", encoding="utf-8"))
        registrar("IBGE malhas", "municípios da Bahia (qualidade mínima)", "OK", len(g.get("features", [])))
        print(f"Malha: {len(g.get('features', []))} municípios")
    except Exception as e:
        registrar("IBGE malhas", "municípios da Bahia", f"ERRO {e}")
        print("Malha: ERRO", e)


def sidra(caminho, arquivo, descricao):
    try:
        d = get_json(f"{SIDRA}{caminho}")
        df = pd.DataFrame(d[1:])
        df.columns = [d[0].get(c, c) for c in df.columns]
        df["valor_num"] = pd.to_numeric(df["Valor"], errors="coerce")
        df.to_csv(os.path.join(OUT, arquivo), index=False, encoding="utf-8-sig")
        registrar("IBGE SIDRA", descricao, "OK", len(df))
        print(f"SIDRA OK: {descricao} ({len(df)} linhas)")
    except Exception as e:
        registrar("IBGE SIDRA", descricao, f"ERRO {e}")
        print(f"SIDRA ERRO: {descricao}: {e}")


def coleta_ibge():
    ba = f"in%20n3%20{UF}"
    sidra(f"/t/6579/n6/{ba}/v/all/p/all", "sidra_populacao_serie_ba.csv", "População estimada, todos os anos (6579)")
    sidra(f"/t/5938/n6/{ba}/v/37/p/2016,2017,2018,2019,2020,2021,2022,2023", "sidra_pib_serie_ba.csv", "PIB municipal 2016-2023 (5938)")


# ------------------------------------------------------------------ Siconfi
def baixa(tarefa):
    anexo, ano, cod, nome = tarefa
    sigla = "ic" if anexo.endswith("I-C") else "id"
    arq = os.path.join(CACHE, f"dca_{sigla}_{ano}_{cod}.json")
    if os.path.exists(arq):
        return tarefa, len(json.load(open(arq, encoding="utf-8"))), "cache"
    itens = siconfi_paginado("dca", {"an_exercicio": ano, "id_ente": cod, "no_anexo": anexo})
    json.dump(itens, open(arq, "w", encoding="utf-8"))
    time.sleep(0.4)
    return tarefa, len(itens), "novo"


def coleta_siconfi(mun):
    tarefas = [("DCA-Anexo I-C", a, c, n) for a in ANOS_IC for c, n in zip(mun.cod_ibge, mun.municipio)] + \
              [("DCA-Anexo I-D", a, c, n) for a in ANOS_ID for c, n in zip(mun.cod_ibge, mun.municipio)]
    total, feitos, t0 = len(tarefas), 0, time.time()
    print(f"Siconfi: {total} consultas")
    with ThreadPoolExecutor(TRABALHADORES) as ex:
        futuros = {ex.submit(baixa, t): t for t in tarefas}
        for f in as_completed(futuros):
            anexo, ano, cod, nome = futuros[f]
            feitos += 1
            try:
                _, n, origem = f.result()
                registrar(f"Siconfi {anexo}", f"{nome} {ano}", "OK" if n else "SEM DADOS (DCA não entregue)", n)
            except Exception as e:
                registrar(f"Siconfi {anexo}", f"{nome} {ano}", f"ERRO {e}")
            if feitos % 100 == 0:
                ritmo = (time.time() - t0) / feitos
                print(f"  {feitos}/{total}  (faltam ~{ritmo * (total - feitos) / 60:.0f} min)")
                sys.stdout.flush()
    # junta o cache em um arquivo compactado por anexo e ano
    for sigla, anos in (("ic", ANOS_IC), ("id", ANOS_ID)):
        for ano in anos:
            frames = []
            for cod in mun.cod_ibge:
                arq = os.path.join(CACHE, f"dca_{sigla}_{ano}_{cod}.json")
                if os.path.exists(arq):
                    it = json.load(open(arq, encoding="utf-8"))
                    if it:
                        frames.append(pd.DataFrame(it))
            if frames:
                pd.concat(frames, ignore_index=True).to_csv(
                    os.path.join(OUT, f"siconfi_dca_{sigla}_ba_{ano}.csv.gz"), index=False,
                    encoding="utf-8-sig", compression="gzip")


if __name__ == "__main__":
    import traceback
    t0 = time.time()
    try:
        coleta_ibge()
        mun = localidades()
        malha()
        coleta_siconfi(mun)
        print(f"\nConcluído em {(time.time() - t0) / 60:.0f} min.")
    except Exception:
        registrar("execução", "erro inesperado", traceback.format_exc(limit=3))
        print("\n*** A coleta parou por um erro. Copie a mensagem abaixo e mande para o Claude: ***\n")
        traceback.print_exc()
    finally:
        pd.DataFrame(log).to_csv(os.path.join(OUT, f"log_coleta_painel_{datetime.now():%Y%m%d_%H%M}.csv"),
                                 index=False, encoding="utf-8-sig")
