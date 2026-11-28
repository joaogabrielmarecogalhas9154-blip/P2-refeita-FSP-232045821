# -*- coding: utf-8 -*-
"""Tabela de conferência das referências do artigo.

Lê o Word do artigo, separa cada referência (autores, ano, título, periódico, DOI),
classifica em artigo de periódico ou documento (legislação, base de dados, tese,
nota técnica) e procura no texto as seções em que cada uma é citada.

Uso: python codigo/confere_referencias.py artigo/232045821_P2_refeita_FSP.docx documentacao/
Saída: documentacao/conferencia_referencias.csv (separador ';')
"""
import csv, re, sys, unicodedata, zipfile
from pathlib import Path

docx, saida = Path(sys.argv[1]), Path(sys.argv[2])
x = zipfile.ZipFile(docx).read("word/document.xml").decode("utf-8")
paras = re.findall(r"<w:p[ >].*?</w:p>", x, flags=re.S)
def texto(p): return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)).replace("&amp;", "&").replace("\xa0", " ")
def italico(p):
    rs = re.findall(r"<w:r>.*?</w:r>|<w:r [^>]*>.*?</w:r>", p, flags=re.S)
    return "".join(texto(r) for r in rs if re.search(r"<w:i/>|<w:i w:val=\"(1|true)\"/>", r)).strip()

T = [texto(p) for p in paras]
i_intro = next(k for k, t in enumerate(T) if t.strip() == "1 INTRODUÇÃO" and k > 30)
i_ref = next(k for k, t in enumerate(T) if t.strip() == "REFERÊNCIAS" and k > i_intro)

# corpo do texto com a seção de cada parágrafo (inclui legendas e notas de tabelas e figuras)
corpo, secao = [], ""
for t in T[i_intro:i_ref]:
    m = re.match(r"^(\d)(\.\d)?\s+[A-ZÀ-Ý]", t.strip())
    if m and len(t) < 120:
        secao = m.group(1)
        continue
    corpo.append((secao, t))
NOMES = {"1": "Introdução", "2": "Referencial", "3": "Metodologia", "4": "Resultados", "5": "Conclusão"}

DOC = ("BAHIA", "BRASIL", "IBGE", "SECRETARIA", "SUPREMO", "TESOURO", "TRIBUNAL")
def sem_acento(s): return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower().replace("’", "'")

linhas = []
for p in paras[i_ref + 1:]:
    t = texto(p).strip()
    if not t:
        continue
    it = italico(p)
    # autores: até o primeiro ". " que não fecha uma inicial
    corte = None
    for m in re.finditer(r"\. ", t):
        ant = t[:m.start()].split()[-1] if t[:m.start()].split() else ""
        if re.fullmatch(r"[A-ZÀ-Ý]|[A-ZÀ-Ý]\.[A-ZÀ-Ý]", ant):
            continue
        corte = m.start(); break
    autores = t[:corte]
    resto = t[corte + 2:]
    sobrenomes = [a.split(",")[0].strip() for a in autores.split("; ")]
    anos = re.findall(r"\b((?:19|20)\d{2}[a-z]?)\b", re.split(r"\bdoi:|Disponível em", t)[0])
    ano = anos[-1] if anos else ""
    doi = (re.search(r"doi:\s*(\S+?)\.?$", t) or re.search(r"doi:\s*(\S+)", t))
    doi = doi.group(1).rstrip(".") if doi else ""
    titulo = resto.split(it)[0].strip().rstrip(".") if it and it in resto else resto.split(". ")[0]
    eh_doc = sobrenomes[0].startswith(DOC) or "Tese de doutorado" in t or "Nota técnica" in t
    tipo = "documento" if eh_doc else "artigo de periódico"
    # rótulo como aparece no texto
    tit = lambda s: " ".join(w.capitalize() if w.isupper() else w for w in re.split(r"(?<=[ -])", s.title()) ) if s.isupper() else s
    nome = lambda s: "-".join(w[:1].upper() + w[1:].lower() for w in s.split("-")).replace("D’ascenzo", "D’Ascenzo")
    s1 = " ".join(w if w in ("IBGE",) else nome(w) for w in sobrenomes[0].split())
    if len(sobrenomes) == 1:
        rot = s1
    elif len(sobrenomes) == 2:
        rot = s1 + " e " + " ".join(nome(w) for w in sobrenomes[1].split())
    else:
        rot = s1 + " et al."
    if eh_doc and sobrenomes[0] in ("SECRETARIA DA FAZENDA DO ESTADO DA BAHIA",):
        rot = "Secretaria da Fazenda do Estado da Bahia"
    if t.startswith("BAHIA. SECRETARIA DA EDUCAÇÃO"):
        rot = "Bahia. Secretaria da Educação"
    linhas.append(dict(autores=autores, rotulo=rot, ano=ano, titulo=titulo, periodico=it if not eh_doc else "",
                       doi=doi, tipo=tipo, referencia=t))

# anos repetidos para o mesmo rótulo recebem a, b... na ordem da lista (como no natbib)
from collections import defaultdict
grupos = defaultdict(list)
for l in linhas:
    grupos[(l["rotulo"], l["ano"][:4])].append(l)
for (rot, ano), ls in grupos.items():
    if len(ls) > 1 and not re.search(r"[a-z]$", ls[0]["ano"]):
        for k, l in enumerate(ls):
            l["ano"] = ano + "abcdefgh"[k]

for l in linhas:
    rot = re.escape(sem_acento(l["rotulo"])).replace(r"\ et\ al\.", r"\s+et\s+al\.")
    rot = rot.replace(r"\ e\ ", r"\s+e\s+")
    ano = re.escape(l["ano"])
    pad = re.compile(r"(?<![a-z])(?<!da )(?<!do )" + rot + r"(?:,\s*|\s*\(|\s*,\s*\d{4}[a-z]?;\s*|\s*\(\d{4}[a-z]?;\s*)" + ano + r"(?![a-z0-9])")
    secs = []
    n = 0
    for s, t in corpo:
        k = len(pad.findall(sem_acento(t)))
        if k:
            n += k
            if NOMES.get(s, s) not in secs:
                secs.append(NOMES.get(s, s))
    l["citacoes_no_texto"] = n
    l["secoes"] = ", ".join(secs)

saida.mkdir(parents=True, exist_ok=True)
cols = ["n", "tipo", "rotulo", "ano", "titulo", "periodico", "doi", "citacoes_no_texto", "secoes", "referencia"]
with open(saida / "conferencia_referencias.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter=";")
    w.writeheader()
    for k, l in enumerate(linhas, 1):
        w.writerow({"n": k, **{c: l[c] for c in cols[1:]}})

art = [l for l in linhas if l["tipo"] == "artigo de periódico"]
print(f"Referências: {len(linhas)} | artigos de periódico: {len(art)} | documentos: {len(linhas) - len(art)}")
print(f"Artigos com DOI: {sum(1 for l in art if l['doi'])}")
# sentido inverso: citações no texto (Sobrenome, ano) sem referência correspondente
chaves = {(sem_acento(l["rotulo"].split(" e ")[0].replace(" et al.", "")), l["ano"]) for l in linhas}
txt = sem_acento(" ".join(t for _, t in corpo))
cit = set()
for m in re.finditer(r"([a-z][a-z'’\- ]{1,60}?)(?: et al\.| e [a-z'\-]+(?: [a-z]+)?)?(?:,\s*| \()((?:19|20)\d{2}[a-z]?)(?![\d%])", txt):
    nome_c = m.group(1).split("; ")[-1].split("(")[-1].strip()
    cit.add((nome_c, m.group(2)))
orfas = sorted(c for c in cit if not any(c[0].endswith(k[0]) and c[1] == k[1] for k in chaves))
print("Citações sem referência (conferir à mão; inclui falsos positivos de datas no texto):", orfas)
print("Não localizadas no texto:", [f"{l['rotulo']} ({l['ano']})" for l in linhas if not l["citacoes_no_texto"]])
