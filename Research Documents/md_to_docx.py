# -*- coding: utf-8 -*-
"""Convert the Markdown files in this folder to Word (.docx). Needs python-docx.
Supports: # / ## / ### headings, paragraphs, - and 1. lists, pipe tables, ``` code blocks, images ![](file),
**bold**, *italic* and `code`. Usage: python md_to_docx.py   (run from any directory)"""
import glob
import os
import re

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))")


def runs(par, text, size=None, bold=False):
    text = text.replace("\\|", "|")
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = par.add_run(part[1:-1]); r.italic = True
        else:
            r = par.add_run(part)
        if bold:
            r.bold = True
        if size:
            r.font.size = Pt(size)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def add_table(doc, rows):
    cells = [[c.strip() for c in re.split(r"(?<!\\)\|", r.strip()[1:-1])] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
    ncol = len(cells[0])
    t = doc.add_table(rows=0, cols=ncol)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    size = 8 if ncol >= 5 else 9
    for i, r in enumerate(cells):
        r = (r + [""] * ncol)[:ncol]
        row = t.add_row()
        for j, c in enumerate(r):
            p = row.cells[j].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            runs(p, c, size=size, bold=(i == 0))
            if i == 0:
                shade(row.cells[j], "D9E2F3")
    doc.add_paragraph()


def convert(md_path):
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(0.8); sec.top_margin = sec.bottom_margin = Inches(0.8)
    lines = open(md_path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            i += 1; buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            p = doc.add_paragraph()
            r = p.add_run("\n".join(buf)); r.font.name = "Consolas"; r.font.size = Pt(8.5)
            p.paragraph_format.left_indent = Inches(0.2)
            i += 1; continue
        if s.startswith("|"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                buf.append(lines[i]); i += 1
            add_table(doc, buf); continue
        m = re.match(r"^(#{1,3})\s+(.*)", s)
        if m:
            h = doc.add_heading(level=len(m.group(1)) - 1 if len(m.group(1)) > 1 else 0)
            runs(h, m.group(2))
            for r in h.runs: r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
            i += 1; continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", s)
        if m:
            img = os.path.join(os.path.dirname(md_path), m.group(2))
            if os.path.exists(img):
                doc.add_picture(img, width=Inches(6.5))
            i += 1; continue
        if s == "---":
            i += 1; continue
        m = re.match(r"^(\s*)[-*]\s+(.*)", line)
        if m:
            p = doc.add_paragraph(style="List Bullet" if not m.group(1) else "List Bullet 2")
            runs(p, m.group(2)); i += 1; continue
        m = re.match(r"^(\s*)(\d+)\.\s+(.*)", line)
        if m:  # keep the source number: Word's List Number style continues across lists
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(2)
            p.add_run(m.group(2) + ".  ")
            runs(p, m.group(3)); i += 1; continue
        if not s:
            i += 1; continue
        buf = [s]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^\s*(#|\||[-*]\s|\d+\.\s|```|!\[)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        p = doc.add_paragraph(); runs(p, " ".join(buf))
    out = md_path[:-3] + ".docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    for f in sorted(glob.glob(os.path.join(HERE, "*.md"))):
        print(os.path.basename(convert(f)))
