# -*- coding: utf-8 -*-
"""Render paper_content.py to an IEEE-style Word file (two-column) and an IEEEtran LaTeX source.
Usage: python build_paper.py   (needs python-docx)"""
import re, os
from paper_content import TITLE, AUTHORS, ABSTRACT, INDEX_TERMS, BLOCKS, REFS, REF_ORDER, REF_GROUPS
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
CITE = re.compile(r"\\cite\{([^}]*)\}")
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]

# ---------------------------------------------------------------- citation order
order = []
def _scan(text):
    for m in CITE.finditer(text):
        for k in m.group(1).split(","):
            k = k.strip()
            if k not in order:
                order.append(k)
for b in BLOCKS:
    if b[0] in ("p", "note"): _scan(b[1])
    elif b[0] in ("list", "enum"): [_scan(x) for x in b[1]]
    elif b[0] == "table":
        for row in b[3]: [_scan(c) for c in row]
missing = [k for k in REFS if k not in order]
assert not missing, f"uncited refs: {missing}"
unknown = [k for k in order if k not in REFS]
assert not unknown, f"cited but no entry: {unknown}"
GROUP_START = {}                     # first key of each group -> group title (relevance order only)
if REF_ORDER == "relevance":
    flat = [k for _, ks in REF_GROUPS for k in ks]
    assert sorted(flat) == sorted(REFS) and len(flat) == len(set(flat)), "REF_GROUPS must list every ref once"
    order = flat
    GROUP_START = {ks[0]: g for g, ks in REF_GROUPS}
NUM = {k: i + 1 for i, k in enumerate(order)}

# table numbers by order of appearance; text refers to them as @{key}
TABNUM = {}
for b in BLOCKS:
    if b[0] == "table":
        TABNUM[b[6] if len(b) > 6 else f"_t{len(TABNUM)}"] = len(TABNUM) + 1

def cite_text(keys):
    nums = sorted(NUM[k.strip()] for k in keys.split(","))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
        out.append(f"[{nums[i]}]" if j - i < 2 else f"[{nums[i]}]\u2013[{nums[j]}]")
        if j - i == 1: out.append(f"[{nums[j]}]")
        i = j + 1
    return ", ".join(out)

# figure numbers by order of appearance; text refers to them as !{key}; files are figures/<key>.png / .pdf
FIGNUM = {}
for b in BLOCKS:
    if b[0] == "fig":
        FIGNUM[b[1]] = len(FIGNUM) + 1

def typo(s):  # body-text typography
    s = re.sub(r"@\{(\w+)\}", lambda m: ROMAN[TABNUM[m.group(1)] - 1], s)
    s = re.sub(r"!\{(\w+)\}", lambda m: str(FIGNUM[m.group(1)]), s)
    s = s.replace("<=", "\u2264").replace(">=", "\u2265").replace("VI-VIII", "VI\u2013VIII")
    s = re.sub(r"(?<=[\dK])-(?=\d)(?!\d+B\b)", "\u2013", s)   # ranges, but not model names such as Qwen3-4B
    s = re.sub(r"(?<=\d)-(?=(RQ|G)\d)", "\u2013", s)
    return s

# ================================================================ DOCX
FONT = "Times New Roman"
doc = Document()
st = doc.styles["Normal"]; st.font.name = FONT; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
pf = st.paragraph_format; pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0

sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1.0)
sec.left_margin = sec.right_margin = Inches(0.625)
COLW = (8.5 - 1.25 - 0.25) / 2  # 3.5 in

def set_cols(section, n):
    sp = section._sectPr
    for c in sp.findall(qn("w:cols")): sp.remove(c)
    cols = OxmlElement("w:cols"); cols.set(qn("w:num"), str(n)); cols.set(qn("w:space"), "360")
    sp.append(cols)

def new_section(n):
    s = doc.add_section(WD_SECTION.CONTINUOUS); set_cols(s, n); return s

def add_runs(p, text, size=None, italic=False, bold=False):
    text = CITE.sub(lambda m: "\x00" + cite_text(m.group(1)) + "\x00", text)
    for chunk in re.split(r"(\*\*.+?\*\*|\$.+?\$)", text):
        if not chunk: continue
        if chunk.startswith("**"):
            r = p.add_run(chunk[2:-2].replace("\x00", "")); r.bold = True; r.italic = italic
            if size: r.font.size = Pt(size)
        elif chunk.startswith("$"):
            add_math(p, chunk[1:-1], size)
        else:
            r = p.add_run(chunk.replace("\x00", "")); r.italic = italic; r.bold = bold
            if size: r.font.size = Pt(size)

MATHMAP = {r"\mathbf{x}": "x", r"\hat{y}": "\u0177", r"\notin": "\u2209", r"\in": "\u2208", r"\geq": "\u2265", r"\leq": "\u2264",
           r"\tau": "\u03c4", r"\Delta ": "\u0394", r"\Delta": "\u0394", r"\lambda": "\u03bb", r"\beta": "\u03b2", r"\sigma": "\u03c3"}
def add_math(p, m, size=None):
    for k, v in MATHMAP.items(): m = m.replace(k, v)
    for part in re.split(r"(_\{[^}]*\}|_\w|\^\{[^}]*\})", m):
        if not part: continue
        if part.startswith("_"):
            r = p.add_run(part.strip("_{}")); r.font.subscript = True; r.italic = True
        elif part.startswith("^"):
            r = p.add_run(part.strip("^{}")); r.font.superscript = True; r.italic = True
        else:
            r = p.add_run(part); r.italic = True
        if size: r.font.size = Pt(size)

def para(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, size=10, italic=False, before=0, after=0):
    p = doc.add_paragraph(); p.alignment = align
    p.paragraph_format.first_line_indent = Inches(0.14) if indent else None
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    if text: add_runs(p, typo(text), size=size, italic=italic)
    return p

def smallcaps(run): run.font.small_caps = True; run.font.size = run.font.size or Pt(10)

# --- title block (single column)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run(TITLE); r.font.size = Pt(22)
atab = doc.add_table(rows=1, cols=len(AUTHORS)); atab.alignment = WD_TABLE_ALIGNMENT.CENTER
for cell, (name, dept, inst, mail) in zip(atab.rows[0].cells, AUTHORS):
    cell.width = Inches(7.25 / len(AUTHORS))
    cp = cell.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.add_run(name).font.size = Pt(11)
    for line in (dept, inst, mail):
        q = cell.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = q.add_run(line); rr.font.size = Pt(10); rr.italic = line is dept or line is inst
para("", after=8)
new_section(2)

# --- abstract + index terms
p = para(indent=False, after=4)
r = p.add_run("Abstract\u2014"); r.bold = True; r.italic = True; r.font.size = Pt(9)
add_runs(p, typo(ABSTRACT), size=9, bold=True)
for rr in p.runs[1:]: rr.bold = True
p = para(indent=False, after=8)
r = p.add_run("Index Terms\u2014"); r.bold = True; r.italic = True; r.font.size = Pt(9)
r = p.add_run(INDEX_TERMS + "."); r.bold = True; r.font.size = Pt(9)

h1n, h2n, eqn, tabn = 0, 0, 0, 0
first_after_heading = False
for b in BLOCKS:
    kind = b[0]
    if kind == "h1":
        h1n += 1; h2n = 0
        p = para(indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f"{ROMAN[h1n-1]}. {b[1]}"); smallcaps(r)
        first_after_heading = True
    elif kind == "h2":
        h2n += 1
        p = para(indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(f"{chr(64+h2n)}. {b[1]}"); r.italic = True
        first_after_heading = True
    elif kind == "p":
        para(b[1])
    elif kind == "note":
        para(b[1], italic=True, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    elif kind in ("list", "enum"):
        for i, item in enumerate(b[1]):
            p = para(indent=False)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.17)
            p.paragraph_format.space_after = Pt(1)
            p.add_run(("\u2022\t" if kind == "list" else f"{i+1})\t"))
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.25))
            add_runs(p, typo(item))
    elif kind == "eq":
        eqn += 1
        p = para(indent=False, align=WD_ALIGN_PARAGRAPH.LEFT, before=3, after=3)
        ts = p.paragraph_format.tab_stops
        ts.add_tab_stop(Inches(COLW / 2), WD_TAB_ALIGNMENT.CENTER)
        ts.add_tab_stop(Inches(COLW), WD_TAB_ALIGNMENT.RIGHT)
        p.add_run("\t")
        add_math(p, b[2], 9.5 if len(b[2]) > 40 else 10)
        p.add_run(f"\t({eqn})")
    elif kind == "fig":
        _, key, caption, wide = b
        if wide: new_section(1)
        fp = para(indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=6)
        fp.add_run().add_picture(os.path.join(HERE, "figures", key + ".png"), width=Inches(6.2 if wide else COLW))
        figp = para(indent=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6)
        figp.add_run(f"Fig. {FIGNUM[key]}. ").font.size = Pt(8)
        add_runs(figp, typo(caption), size=8)
        if wide: new_section(2)
    elif kind == "table":
        tabn += 1
        caption, headers, rows, widths, wide = b[1:6]
        if wide: new_section(1)
        cp = para(indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, size=8)
        cp.paragraph_format.keep_with_next = True
        r = cp.add_run(f"TABLE {ROMAN[tabn-1]}"); r.font.size = Pt(8)
        cp2 = para(indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, after=3)
        cp2.paragraph_format.keep_with_next = True
        r = cp2.add_run(caption); r.font.size = Pt(8); smallcaps(r)
        t = doc.add_table(rows=1 + len(rows), cols=len(headers)); t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for ri, row in enumerate([headers] + rows):
            for ci, txt in enumerate(row):
                c = t.rows[ri].cells[ci]; c.width = Inches(widths[ci])
                cp = c.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
                add_runs(cp, typo(txt), size=7.5, bold=(ri == 0))
                cp.paragraph_format.keep_with_next = ri < len(rows)  # keep the table on one page
                if ri == 0:
                    for rr in cp.runs: rr.bold = True
        para("", after=4)
        if wide: new_section(2)

# --- references
p = para(indent=False, align=WD_ALIGN_PARAGRAPH.CENTER, before=8, after=4)
r = p.add_run("References"); smallcaps(r)
for k in order:
    if k in GROUP_START:
        p = para(indent=False, before=4, after=1)
        r = p.add_run(GROUP_START[k]); r.italic = True; r.font.size = Pt(8)
        p.paragraph_format.keep_with_next = True
    p = para(indent=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(f"[{NUM[k]}]\t{typo(REFS[k])}"); r.font.size = Pt(8)

for p in doc.paragraphs[1:]:  # any run without an explicit size -> 10 pt body text
    for r in p.runs:
        if r.font.size is None: r.font.size = Pt(10)
docx_path = os.path.join(HERE, "IEEE_Paper_Memory_Hallucination.docx")
doc.save(docx_path)

# ================================================================ LaTeX (IEEEtran)
def tex_esc(s):
    s = typo(s)
    out = []
    for chunk in re.split(r"(\\cite\{[^}]*\}|\$.+?\$)", s):
        if chunk.startswith("\\cite") or chunk.startswith("$"):
            out.append(chunk); continue
        c = chunk.replace("\\", r"\textbackslash{}")
        for a, bb in [("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")]:
            c = c.replace(a, bb)
        c = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", c)
        c = (c.replace("\u2013", "--").replace("\u2014", "---").replace("\u2264", r"$\leq$").replace("\u2265", r"$\geq$")
               .replace("\u0177", r"$\hat{y}$").replace("~", r"$\sim$")
               .replace("\u00fc", r'\"{u}').replace("\u00e9", r"\'{e}"))
        c = re.sub(r'"([^"]*)"', r"``\1''", c)
        out.append(c)
    return "".join(out)

L = [r"\documentclass[conference]{IEEEtran}",
     r"\IEEEoverridecommandlockouts",
     r"\usepackage{cite}", r"\usepackage{amsmath,amssymb,amsfonts}", r"\usepackage{bbm}",
     r"\usepackage{array}", r"\usepackage{graphicx}",r"\usepackage{tabularx}", r"\usepackage[hidelinks]{hyperref}",
     r"\renewcommand{\mathbb}[1]{\mathbbm{#1}}",
     r"\begin{document}",
     r"\title{" + TITLE + "}",
     r"\author{" + "\n\\and\n".join(
        r"\IEEEauthorblockN{%s}\IEEEauthorblockA{\textit{%s}\\ \textit{%s}\\ %s}" % (n, d, i, e)
        for n, d, i, e in AUTHORS) + "}",
     r"\maketitle",
     r"\begin{abstract}" + tex_esc(ABSTRACT) + r"\end{abstract}",
     r"\begin{IEEEkeywords}" + INDEX_TERMS + r"\end{IEEEkeywords}"]
for b in BLOCKS:
    k = b[0]
    if k == "h1": L.append(r"\section{" + b[1] + "}")
    elif k == "h2": L.append(r"\subsection{" + b[1] + "}")
    elif k == "p": L.append(tex_esc(b[1]) + "\n")
    elif k == "note": L.append(r"\textit{" + tex_esc(b[1]) + "}\n")
    elif k in ("list", "enum"):
        env = "itemize" if k == "list" else "enumerate"
        L.append(r"\begin{%s}" % env)
        L += [r"\item " + tex_esc(x) for x in b[1]]
        L.append(r"\end{%s}" % env)
    elif k == "eq": L.append(r"\begin{equation}" + b[1] + r"\end{equation}")
    elif k == "fig":
        L += [r"\begin{figure*}[!t]", r"\centering", r"\includegraphics[width=0.92\textwidth]{figures/%s.pdf}" % b[1],
              r"\caption{%s}" % tex_esc(b[2]), r"\label{fig:%s}" % b[1], r"\end{figure*}"]
    elif k == "table":
        caption, headers, rows, widths, wide = b[1:6]
        env = "table*" if wide else "table"
        tw = r"\textwidth" if wide else r"\columnwidth"
        tot = sum(widths)
        spec = "|".join(r">{\raggedright\arraybackslash\hsize=%.3f\hsize}X" % (w * len(widths) / tot) for w in widths)
        L += [r"\begin{%s}[!t]" % env, r"\caption{%s}" % tex_esc(caption), r"\centering\scriptsize",
              r"\begin{tabularx}{%s}{|%s|}\hline" % (tw, spec),
              " & ".join(r"\textbf{%s}" % tex_esc(h) for h in headers) + r" \\ \hline"]
        L += [" & ".join(tex_esc(c) for c in row) + r" \\ \hline" for row in rows]
        L += [r"\end{tabularx}", r"\end{%s}" % env]
L.append(r"\begin{thebibliography}{99}")
for k in order:
    if k in GROUP_START:
        L.append(r"\item[] \hspace{-\labelwidth}\textit{%s}" % tex_esc(GROUP_START[k]))
    L.append(r"\bibitem{%s} %s" % (k, tex_esc(REFS[k]).replace("$\\sim$", "~")))
L += [r"\end{thebibliography}", r"\end{document}"]
tex_path = os.path.join(HERE, "IEEE_Paper_Memory_Hallucination.tex")
open(tex_path, "w", encoding="utf-8").write("\n".join(L))
print("wrote", docx_path, "and", tex_path, "| refs:", len(order))
