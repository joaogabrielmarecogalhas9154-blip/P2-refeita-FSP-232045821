# -*- coding: utf-8 -*-
"""Gera o PDF do artigo a partir do arquivo Word (fonte única do texto).

Uso:  python codigo/gera_pdf.py artigo/232045821_P2_refeita_FSP.docx artigo/

O Word é convertido em LaTeX pelo pandoc; o script troca capa, sumário,
tabelas e figuras por versões formatadas e compila com lualatex (duas
passadas, para o sumário). Requer pandoc >= 3 e TeX Live com LuaLaTeX (fontspec, TeX Gyre Termes,
mathptmx, titlesec, caption, booktabs, setspace, geometry, url, ragged2e).
"""
import re, subprocess, sys, shutil
from pathlib import Path

DOCX = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else DOCX.parent).resolve()
B = OUT / "_build"
if B.exists():
    shutil.rmtree(B)
B.mkdir(parents=True)

subprocess.run(["pandoc", str(DOCX), "-t", "latex", "--wrap=none",
                f"--extract-media={B}", "-o", str(B / "body.tex")],
               check=True, stderr=subprocess.DEVNULL)
t = (B / "body.tex").read_text(encoding="utf-8")

# ---------------------------------------------------------------- limpeza geral
# LuaLaTeX com fontes Type 1 (T1): só o bloco Latin-1 de letras acentuadas sai direto;
# o resto vira comando LaTeX.
UNI = {"§": "\\S{}", "ª": "\\textordfeminine{}", "º": "\\textordmasculine{}", "°": "\\textdegree{}",
       "ć": "\\'c", "Ć": "\\'C", "č": "\\v{c}", "Č": "\\v{C}", "Ě": "\\v{E}", "ě": "\\v{e}",
       "Ř": "\\v{R}", "ř": "\\v{r}", "Š": "\\v{S}", "š": "\\v{s}", "Ž": "\\v{Z}", "ž": "\\v{z}",
       "ł": "\\l{}", "−": "\\ensuremath{-}", "²": "\\textsuperscript{2}", "ő": "\\H{o}", "ű": "\\H{u}", "ğ": "\\u{g}", "ı": "\\i{}", "ş": "\\c{s}"}
for a, b in UNI.items():
    t = t.replace(a, b)
resto = sorted({c for c in t if ord(c) > 0xFF or 0x80 <= ord(c) < 0xC0 or c in "×÷ßÿ"})
assert not resto, f"caracteres sem tratamento: {resto}"
t = re.sub(r"\\hypertarget\{[^}]*\}\{%\n(\\(?:sub)?section\{.*?\})\\label\{[^}]*\}\}", r"\1", t, flags=re.S)
t = re.sub(r"\\(sub)?section\{\d+(?:\.\d+)?\s+", r"\\\1section{", t)
t = re.sub(r"((?:\\mathit\{[A-Za-z]\})+)", lambda m: "\\mathit{" + "".join(re.findall(r"\\mathit\{(.)\}", m.group(1))) + "}", t)
t = t.replace("^{}", "")
t = re.sub(r"\\quad\\quad\((\d)\)\\\]", r"\\tag{\1}\\]", t)
# vírgula decimal dentro de fórmulas (sem o espaço que o modo matemático põe depois da vírgula)
t = re.sub(r"\\\(.*?\\\)|\\\[.*?\\\]", lambda m: re.sub(r"(\d),(\d)", r"\1{,}\2", m.group(0)), t, flags=re.S)
# o parágrafo que continua depois de uma equação em destaque não leva recuo
t = re.sub(r"\\\]\n\n(?=[a-zà-ú])", "\\]\n", t)

# ---------------------------------------------------------------- capa, sumário e resumo
logo = re.search(r"\\includegraphics\[[^\]]*\]\{([^}]*)\}", t).group(1)
i_res = t.find("\\textbf{RESUMO}")
i_intro = t.find("\\section{INTRODUÇÃO}")
resumo = t[i_res + len("\\textbf{RESUMO}"):i_intro].strip()
corpo = t[i_intro:]

# ---------------------------------------------------------------- tabelas
def linhas(bloco):
    """Devolve (cabeçalho, corpo) de uma longtable do pandoc como listas de células."""
    def parse(s):
        s = re.sub(r"\\begin\{minipage\}\[b\]\{\\linewidth\}\\raggedright\s*", "", s)
        s = s.replace("\\end{minipage}", "")
        for r in ("\\midrule\\noalign{}", "\\toprule\\noalign{}", "\\bottomrule\\noalign{}"):
            s = s.replace(r, "")
        rows = [r.strip() for r in re.split(r"\\\\\s*\n", s) if r.strip()]
        return [[re.sub(r"\s+", " ", c.replace("{% ", "{").replace("%\n", "")).strip()
                 for c in re.split(r"(?<!\\)&", r)] for r in rows]
    a = bloco.find("\\toprule\\noalign{}")
    h = bloco.find("\\endhead")
    f = bloco.find("\\endlastfoot")
    return parse(bloco[a:h]), parse(bloco[f + len("\\endlastfoot"):bloco.rfind("\\end{longtable}")])

# especificação: colunas, tamanho da fonte, nº de linhas do corpo que são cabeçalho,
# cabeçalho manual (opcional) e linhas antes das quais entra um \midrule
SPEC = {
    1: dict(col="@{}lcccc@{}", size="\\small", h=3, mid=["Total"]),
    2: dict(col="@{}lccc@{}", size="\\small", h=0, sep="5pt"),
    3: dict(col="@{}lp{9.2cm}l@{}", size="\\small", h=0),
    4: dict(col="@{}lccccccc@{}", size="\\footnotesize", h=3, sep="3.8pt",
            head=(" & \\multicolumn{4}{c}{Cota-parte} & \\multicolumn{1}{c}{Receita corrente} & & \\\\\n"
                  "\\cmidrule(lr){2-5}\\cmidrule(lr){6-6}\n"
                  " & Gini & Theil & p90/p10 & 10 maiores & Gini & Ganham / & Redistribuído \\\\\n"
                  "Regra & per capita & per capita & per capita & (\\% do total) & per capita & perdem & (\\% do total) \\\\\n")),
    5: dict(col="@{}llrrrrrr@{}", size="\\footnotesize", h=2, sep="3.5pt"),
    6: dict(col="@{}lrrrrrr@{}", size="\\small", h=2),
    7: dict(col="@{}lcrrrr@{}", size="\\small", h=3, mid=["\\(R^{2}\\)"]),
    8: dict(col="@{}lrrrrrrr@{}", size="\\footnotesize", h=2, sep="3.8pt"),
    9: dict(col="@{}p{3.9cm}*{4}{>{\\centering\\arraybackslash}p{2.65cm}}@{}", size="\\footnotesize", h=1, sep="4pt",
            mid=["Valor-p: cota = FPM"]),
}

def tabela(m):
    k = int(m.group(1)); cap = m.group(2).strip(); bloco = m.group(3); nota = (m.group(4) or "").strip()
    s = SPEC[k]
    head, rows = linhas(bloco)
    if s["h"]:
        head, rows = rows[:s["h"]], rows[s["h"]:]
    cab = s.get("head") or "".join(" & ".join(r) + " \\\\\n" for r in head)
    corpo_t = ""
    for r in rows:
        if r and r[0] in s.get("mid", []):
            corpo_t += "\\midrule\n"
        corpo_t += " & ".join(r) + " \\\\\n"
    return ("\\begin{table}[!htbp]\n\\centering\n\\caption{" + cap + "}\\label{tab:" + str(k) + "}\n"
            "{" + s["size"] + "\\setstretch{1.05}\\setlength{\\tabcolsep}{" + s.get("sep", "6pt") + "}\n\\begin{tabular}{" + s["col"] + "}\n\\toprule\n" + cab +
            "\\midrule\n" + corpo_t + "\\bottomrule\n\\end{tabular}}\n" +
            ("\\fonte{" + nota + "}\n" if nota else "") + "\\end{table}\n\n")

corpo = re.sub(r"\\textbf\{Tabela (\d+):\}\s*(.*?)\n\n(\\begin\{longtable\}.*?\\end\{longtable\})\n\n(?:((?:Fonte|Nota):.*?)\n\n)?",
               tabela, corpo, flags=re.S)

# ---------------------------------------------------------------- figuras
def figura(m):
    k, cap, arq, nota = m.group(1), m.group(2).strip(), m.group(3), m.group(4).strip()
    return ("\\begin{figure}[!htbp]\n\\centering\n\\caption{" + cap + "}\\label{fig:" + k + "}\n"
            "\\includegraphics[width=\\textwidth]{" + arq + "}\n\\fonte{" + nota + "}\n\\end{figure}\n\n")

corpo = re.sub(r"\\textbf\{Figura (\d+):\}\s*(.*?)\n\n\\includegraphics\[[^\]]*\]\{([^}]*)\}\n\n(Fonte:.*?)\n\n",
               figura, corpo, flags=re.S)
assert "longtable" not in corpo and "\\textbf{Figura" not in corpo and "\\textbf{Tabela" not in corpo

# ---------------------------------------------------------------- referências
corpo = corpo.replace("\\section{REFERÊNCIAS}",
                      "\\clearpage\\phantomsection\\addcontentsline{toc}{section}{REFERÊNCIAS}\n"
                      "\\section*{REFERÊNCIAS}\n\\begin{referencias}", 1) + "\n\\end{referencias}\n"

# hifenização do português gerada por regra (a instalação não traz os padrões
# hyph-pt): quebra antes de consoante seguida de vogal, sem separar os grupos
# consonantais de início de sílaba (br, cr, pl, ch, lh, nh...) nem as vogais.
VOG = "aeiouáéíóúâêôãõàü"
CONS = "bcdfghjklmnpqrstvwxzç"
GRUPOS = ["bl", "br", "cl", "cr", "dl", "dr", "fl", "fr", "gl", "gr", "kl", "kr",
          "pl", "pr", "tl", "tr", "vl", "vr", "ch", "lh", "nh"]
PAT = [f"1{c}{v}" for c in CONS for v in VOG] + \
      [f"1{g[0]}2{g[1]}{v}" for g in GRUPOS for v in VOG] + ["1gu", "1qu"]
PADROES = " ".join(PAT)

PRE = r"""\documentclass[12pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\newlanguage\portugues
\begingroup\language=\portugues \patterns{""" + PADROES + r"""}\endgroup
\language=\portugues \lefthyphenmin=2 \righthyphenmin=3
\usepackage[top=3cm,left=3cm,bottom=2cm,right=2cm]{geometry}
\usepackage{amsmath,graphicx,booktabs,array,calc,setspace,xcolor,ragged2e,indentfirst}
\usepackage[labelfont=bf,labelsep=colon,font=small,justification=centering,skip=4pt]{caption}
\usepackage{titlesec}
\usepackage{url}
\usepackage[hidelinks]{hyperref}
\urlstyle{same}
\def\UrlBreaks{\do\/\do\-\do\.\do\_}
\def\UrlBigBreaks{}
\def\UrlNoBreaks{\do\:}
\mathchardef\UrlBreakPenalty=2000
\renewcommand{\tablename}{Tabela}
\renewcommand{\figurename}{Figura}
\renewcommand{\contentsname}{SUMÁRIO}
\onehalfspacing
\setlength{\parindent}{1.25cm}
\setlength{\parskip}{0pt}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\titleformat{\section}{\normalfont\bfseries}{\thesection}{0.6em}{}
\titleformat{\subsection}{\normalfont\bfseries}{\thesubsection}{0.6em}{}
\titlespacing*{\section}{0pt}{1.2em}{0.6em}
\titlespacing*{\subsection}{0pt}{1em}{0.5em}
\newcommand{\fonte}[1]{\par\vspace{3pt}{\footnotesize\setstretch{1}\justifying\noindent #1\par}}
\newenvironment{referencias}{\begin{flushleft}\setstretch{1}\setlength{\parindent}{0pt}\setlength{\parskip}{0.9em}}{\end{flushleft}}
\renewcommand{\textfraction}{0.15}
\renewcommand{\topfraction}{0.85}
\renewcommand{\floatpagefraction}{0.75}
\begin{document}
"""

CAPA = r"""\begin{titlepage}
\centering
\includegraphics[width=5.5cm]{%s}\par
\vspace{3.2cm}
João Gabriel Maréco Galhas --- Matrícula 232045821\par
Universidade de Brasília (UnB) --- Finanças do Setor Público (CCA0169), Turma 01, 2026.2\par
Professor: Lucas Oliveira Gomes Ferreira\par
\vspace{4.5cm}
{\bfseries Da produção à população: a repartição da cota-parte do IBS e os municípios da Bahia\par}
\vfill
Brasília, novembro de 2026\par
\end{titlepage}
\setcounter{page}{2}
{\setstretch{1.15}\tableofcontents\thispagestyle{empty}}
\clearpage
\begin{center}\bfseries RESUMO\end{center}
{\setstretch{1.3}\noindent
%s\par}
\vspace{1em}
""" % (logo, resumo.replace("\n\n", "\n\n\\noindent "))

(B / "artigo.tex").write_text(PRE + CAPA + corpo + "\n\\end{document}\n", encoding="utf-8")
for _ in range(2):
    r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", "artigo.tex"],
                       cwd=B, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-3000:]); sys.exit(1)
pdf = OUT / (DOCX.stem + ".pdf")
shutil.copy(B / "artigo.pdf", pdf)
print("PDF:", pdf)
print([l for l in r.stdout.splitlines() if "Overfull" in l][:20])
