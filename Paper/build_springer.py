# -*- coding: utf-8 -*-
"""Render paper_content.py to the Springer Nature LaTeX template (sn-jnl, Version 3.1, December 2024).
Writes Springer/sn-article.tex next to Springer/sn-bibliography.bib and copies the figure.
Compile in Overleaf (or any TeX system) together with the template's sn-jnl.cls and bst/ folder:
    pdflatex sn-article -> bibtex sn-article -> pdflatex sn-article (x2)
Usage: python build_springer.py
"""
import os
import re
import shutil
import zipfile

from paper_content import TITLE, AUTHORS, AFFILIATION, ABSTRACT, INDEX_TERMS, BLOCKS, REFS, REF_ORDER, REF_GROUPS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Springer")
os.makedirs(OUT, exist_ok=True)
ROMAN = {r: i + 1 for i, r in enumerate(["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"])}

# every cited key must exist in the .bib file
bib = open(os.path.join(OUT, "sn-bibliography.bib"), encoding="utf-8").read()
bib_keys = set(re.findall(r"^@\w+\{([^,]+),", bib, re.M))
assert bib_keys == set(REFS), f"bib/REFS mismatch: {bib_keys ^ set(REFS)}"


def sections(s):
    """IEEE-style 'Section VI-E' -> 'Section 6.5'; 'Sections IV and V' -> 'Sections 4 and 5'."""
    def one(m):
        num = str(ROMAN[m.group(1)])
        return num + ("." + str(ord(m.group(2)) - 64) if m.group(2) else "")
    s = re.sub(r"(?<=Section )([IVX]+)(?:-([A-Z]))?\b", one, s)
    s = re.sub(r"(?<=Sections )([IVX]+) and ([IVX]+)\b",
               lambda m: f"{ROMAN[m.group(1)]} and {ROMAN[m.group(2)]}", s)
    return s


def esc(s):
    s = sections(s)
    s = s.replace("<=", "\u2264").replace(">=", "\u2265")
    s = re.sub(r"(?<=[\dK])-(?=\d)(?!\d+B\b)", "\u2013", s)   # ranges, but not model names such as Qwen3-4B
    s = re.sub(r"(?<=\d)-(?=(RQ|G)\d)", "\u2013", s)
    out = []
    for chunk in re.split(r"(\\cite\{[^}]*\}|\$.+?\$|@\{\w+\}|!\{\w+\})", s):
        if chunk.startswith("\\cite") or chunk.startswith("$"):
            out.append(chunk.replace(r"\mathbb{1}", r"\mathbf{1}")); continue
        if chunk.startswith("@{"):
            out.append(r"\ref{tab:%s}" % chunk[2:-1]); continue
        if chunk.startswith("!{"):
            out.append(r"\ref{fig:%s}" % chunk[2:-1]); continue
        c = chunk.replace("\\", r"\textbackslash{}")
        for a, b in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")]:
            c = c.replace(a, b)
        c = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", c)
        c = (c.replace("\u2013", "--").replace("\u2014", "---").replace("\u2264", r"$\leq$")
              .replace("\u2265", r"$\geq$").replace("\u0177", r"$\hat{y}$").replace("~", r"$\sim$")
              .replace("\u00fc", r'\"{u}').replace("\u00e9", r"\'{e}"))
        c = re.sub(r'"([^"]*)"', r"``\1''", c)
        out.append(c)
    return "".join(out)


# ---------------------------------------------------------------- preamble and front matter
L = [r"%Version 3.1 December 2024 -- Springer Nature sn-jnl template, filled by build_springer.py",
     r"%% Generated from Paper/paper_content.py; edit that file and rerun build_springer.py rather than editing here.",
     r"\documentclass[pdflatex,sn-mathphys-num]{sn-jnl}% Math and Physical Sciences Numbered Reference Style",
     "",
     r"\usepackage{graphicx}%", r"\usepackage{multirow}%", r"\usepackage{amsmath,amssymb,amsfonts}%",
     r"\usepackage{amsthm}%", r"\usepackage{mathrsfs}%", r"\usepackage[title]{appendix}%", r"\usepackage{xcolor}%",
     r"\usepackage{textcomp}%", r"\usepackage{manyfoot}%", r"\usepackage{booktabs}%", r"\usepackage{algorithm}%",
     r"\usepackage{algorithmicx}%", r"\usepackage{algpseudocode}%", r"\usepackage{listings}%",
     r"\usepackage{tabularx}% additional package: wrapped table columns",
     r"\usepackage{array}%", "",
     r"\theoremstyle{thmstyleone}%", r"\newtheorem{theorem}{Theorem}%",
     r"\newtheorem{proposition}[theorem]{Proposition}%",
     r"\theoremstyle{thmstyletwo}%", r"\newtheorem{example}{Example}%", r"\newtheorem{remark}{Remark}%",
     r"\theoremstyle{thmstylethree}%", r"\newtheorem{definition}{Definition}%", "",
     r"\raggedbottom", "",
     r"\begin{document}", ""]
if REF_ORDER == "relevance":
    L += [r"%% Reference order: grouped by relevance, chronological within each group (same as the IEEE version).",
          r"%% sn-mathphys-num numbers references in order of first citation, so this \nocite fixes that order.",
          r"%% Delete it to number references by first citation in the text instead.",
          r"\nocite{" + ",".join(k for _, ks in REF_GROUPS for k in ks) + "}", ""]

L += [r"\title[Reliability-Aware Conversational Memory]{%s}" % TITLE, ""]
# all authors share one affiliation [1]; the first author is the corresponding author (*)
for i, (name, dept, inst, email) in enumerate(AUTHORS, 1):
    first, _, last = name.rpartition(" ")
    star = "*" if i == 1 else ""
    L += [r"\author%s[1]{\fnm{%s} \sur{%s}}" % (star, esc(first), esc(last)), r"\email{%s}" % email.replace("_", r"\_"), ""]
a_dept, a_org, a_city, a_country = AFFILIATION
L.append(r"\affil*[1]{\orgdiv{%s}, \orgname{%s}, \orgaddress{\city{%s}, \country{%s}}}"
         % (esc(a_dept), esc(a_org), a_city, a_country))
L += ["", r"\abstract{" + esc(ABSTRACT) + "}", "",
      r"\keywords{" + INDEX_TERMS + "}", "", r"\maketitle", ""]

# ---------------------------------------------------------------- body
for b in BLOCKS:
    k = b[0]
    if k == "h1":
        L += ["", r"\section{%s}\label{sec:%s}" % (b[1], re.sub(r"\W+", "-", b[1].lower()).strip("-")), ""]
    elif k == "h2":
        L += [r"\subsection{%s}" % b[1], ""]
    elif k == "p":
        L += [esc(b[1]), ""]
    elif k == "note":
        L += [r"\textit{" + esc(b[1]) + "}", ""]
    elif k in ("list", "enum"):
        env = "itemize" if k == "list" else "enumerate"
        L.append(r"\begin{%s}" % env)
        L += [r"\item " + esc(x) for x in b[1]]
        L += [r"\end{%s}" % env, ""]
    elif k == "eq":
        L += [r"\begin{equation}", b[1].replace(r"\mathbb{1}", r"\mathbf{1}"), r"\end{equation}", ""]
    elif k == "fig":
        key = b[1]   # vector PDF from draw_architecture.py / make_diagrams.py / make_plots.py
        L += [r"\begin{figure}[!htbp]", r"\centering", r"\includegraphics[width=\textwidth]{figures/%s.pdf}" % key,
              r"\caption{%s}\label{fig:%s}" % (esc(b[2]), key), r"\end{figure}", ""]
    elif k == "table":
        caption, headers, rows, widths, wide = b[1:6]
        key = b[6] if len(b) > 6 else None
        tot = sum(widths)
        spec = "".join(r">{\raggedright\arraybackslash\hsize=%.3f\hsize}X" % (w * len(widths) / tot)
                       for w in widths)
        size = r"\scriptsize" if len(headers) >= 5 else r"\footnotesize"
        L += [r"\begin{table}[!htbp]",
              r"\caption{%s}%s" % (esc(caption), r"\label{tab:%s}" % key if key else ""),
              size, r"\begin{tabularx}{\textwidth}{@{}%s@{}}" % spec, r"\toprule",
              " & ".join(esc(h) for h in headers) + r" \\", r"\midrule"]
        L += [" & ".join(esc(c) for c in row) + r" \\" for row in rows]
        L += [r"\botrule", r"\end{tabularx}", r"\end{table}", ""]

# ---------------------------------------------------------------- back matter (Springer declarations)
L += [r"\backmatter", "",
      r"\bmhead{Acknowledgements}", "", r"[To be completed, or removed if not needed.]", "",
      r"\section*{Declarations}", "",
      r"\begin{itemize}",
      r"\item \textbf{Funding:} [To be completed by the authors.]",
      r"\item \textbf{Competing interests:} [To be completed by the authors.]",
      r"\item \textbf{Ethics approval and consent to participate:} Not applicable. The experiments use only publicly "
      r"released, synthetic or anonymized conversation datasets, and no human participants were involved. The "
      r"real-user study described in the paper will be conducted only after institutional ethics approval and with "
      r"informed consent from all participants.",
      r"\item \textbf{Consent for publication:} Not applicable.",
      r"\item \textbf{Data availability:} All datasets are publicly available from their original releases: "
      r"HaluMem \cite{halumem} (CC BY-NC-ND 4.0), MemConflict \cite{memconflict} (no licence declared; used for "
      r"research only), Memora \cite{memora} (Apache-2.0), LongMemEval \cite{longmemeval}, PersonaMem "
      r"\cite{personamem} and MemoryAgentBench \cite{mab} (MIT), and LoCoMo \cite{locomo} (no licence declared). "
      r"Processed copies are not redistributed where the licence does not permit it; a manifest with file "
      r"checksums and release revisions is provided with the code.",
      r"\item \textbf{Materials availability:} Not applicable.",
      r"\item \textbf{Code availability:} The experiment notebook, prompts and result tables are available from the "
      r"corresponding author on reasonable request. [Replace with a repository link if the code is made public.]",
      r"\item \textbf{Author contribution:} [To be completed by the authors.]",
      r"\end{itemize}", "",
      r"\bibliography{sn-bibliography}", "",
      r"\end{document}", ""]

tex = "\n".join(L).replace("Table \\ref", "Table~\\ref").replace("Fig. \\ref", "Fig.~\\ref")
bad = sorted({ch for ch in tex if ord(ch) > 127})
open(os.path.join(OUT, "sn-article.tex"), "w", encoding="utf-8").write(tex)

# figures next to the .tex, and one zip for Overleaf (sn-article.tex, bibliography, figures/*.pdf)
keys = [b[1] for b in BLOCKS if b[0] == "fig"]
os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
for k in keys:
    shutil.copy(os.path.join(HERE, "figures", k + ".pdf"), os.path.join(OUT, "figures", k + ".pdf"))
old = os.path.join(OUT, "fig_framework.png")
if os.path.exists(old):
    os.remove(old)
with zipfile.ZipFile(os.path.join(HERE, "Springer_Overleaf_upload.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(OUT, "sn-article.tex"), "sn-article.tex")
    z.write(os.path.join(OUT, "sn-bibliography.bib"), "sn-bibliography.bib")
    # official template files (Version 3.1): the class looks for the style in the project root
    for f in ("sn-jnl.cls", "sn-mathphys-num.bst"):
        if os.path.exists(os.path.join(OUT, f)):
            z.write(os.path.join(OUT, f), f)
    for k in keys:
        z.write(os.path.join(OUT, "figures", k + ".pdf"), "figures/%s.pdf" % k)
print("wrote", os.path.join(OUT, "sn-article.tex"), "|", len(keys), "figures | non-ASCII characters left:", bad or "none")
