"""Convert the small Markdown subset used by report/limitation_data_leakage.md into a Word file.

Supported: # / ## headings, paragraphs, '- ' bullets, pipe tables, ![caption](image), **bold**, `code`.
Skipped on purpose: '>' notes (internal) and the section titled 'Gợi ý trả lời khi bảo vệ' (defence prep, not report text).

Run:  .venv/Scripts/python scripts/md_to_docx.py report/limitation_data_leakage.md report/limitation_data_leakage.docx
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
SKIP_SECTIONS = ("Gợi ý trả lời khi bảo vệ",)
INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def set_font(run, size=None, bold=None, italic=None, mono=False):
    name = "Courier New" if mono else FONT
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts"); rpr.append(fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_inline(par, text, size=13, bold=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            set_font(par.add_run(part[2:-2]), size, bold=True)
        elif part.startswith("`") and part.endswith("`"):
            set_font(par.add_run(part[1:-1]), size - 1, bold=bold, mono=True)
        else:
            set_font(par.add_run(part), size, bold=bold)


def shade(cell, hex_fill):
    tcpr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = table.rows[0].cells[i]
        c.text = ""
        add_inline(c.paragraphs[0], h, size=11, bold=True)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(c, "D9E2F3")
    for r in body:
        cells = table.add_row().cells
        for i, v in enumerate(r):
            cells[i].text = ""
            add_inline(cells[i].paragraphs[0], v, size=11)
            if i > 0:
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def convert(md_path: Path, out_path: Path) -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(3); sec.top_margin = sec.bottom_margin = Cm(2.5)
    normal = doc.styles["Normal"]; normal.font.name = FONT; normal.font.size = Pt(13)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    skipping = False
    table: list[list[str]] = []

    def flush_table():
        nonlocal table
        if table:
            add_table(doc, table); table = []

    buf: list[str] = []          # hard-wrapped Markdown lines that belong to one paragraph

    def flush_par():
        nonlocal buf
        if buf:
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_inline(p, " ".join(buf)); buf = []

    for raw in lines:
        line = raw.rstrip()
        if line.startswith("## "):
            flush_par(); flush_table()
            skipping = any(line[3:].startswith(s) for s in SKIP_SECTIONS)
        if skipping:
            continue
        if line.startswith("|"):
            flush_par()
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            table.append(cells); continue
        flush_table()
        if not line or line.startswith(">"):
            flush_par()
            continue
        if line.startswith(("# ", "## ", "![", "- ")):
            flush_par()
        if line.startswith("# "):
            p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(8)
            p.style = doc.styles["Heading 1"]; p.clear(); r = p.add_run(line[2:]); set_font(r, 16, bold=True)
            r.font.color.rgb = RGBColor(0, 0, 0)
        elif line.startswith("## "):
            p = doc.add_paragraph(); p.style = doc.styles["Heading 2"]; p.clear()
            r = p.add_run(line[3:]); set_font(r, 14, bold=True); r.font.color.rgb = RGBColor(0, 0, 0)
        elif line.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            cap, rel = m.group(1), m.group(2)
            img = (md_path.parent / rel).resolve()
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.add_run().add_picture(str(img), width=Cm(15.5))
            c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_font(c.add_run(cap), 12, italic=True)
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, line[2:])
        elif line.startswith("  ") and not buf and doc.paragraphs and doc.paragraphs[-1].style.name == "List Bullet":
            add_inline(doc.paragraphs[-1], " " + line.strip())          # continuation of a bullet
        else:
            buf.append(line.strip())
    flush_par()
    flush_table()
    doc.save(out_path)


if __name__ == "__main__":
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
    print("wrote", sys.argv[2])
