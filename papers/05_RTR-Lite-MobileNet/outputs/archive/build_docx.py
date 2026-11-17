# -*- coding: utf-8 -*-
"""Chuyen BaoCao_RTR_LiteFormer_v2.md -> BaoCao_RTR_LiteFormer_v3.docx (python-docx).
Ho tro: heading, bold/italic/code/math inline, bullet/numbered list, pipe table,
image + caption, blockquote, horizontal rule."""
import os
import re

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(HERE, "BaoCao_RTR_LiteFormer_v2.md")
OUT = os.path.join(HERE, "BaoCao_RTR_LiteFormer_v4.docx")
CONTENT_WIDTH_IN = 6.3

doc = docx.Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)


def simplify_math(s):
    s = s.strip()
    if s.startswith("$"):
        s = s.strip("$")
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbb\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\widetilde\{([^{}]*)\}", r"~\1", s)
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    syms = {r"\left[": "[", r"\right]": "]", r"\left(": "(", r"\right)": ")",
            r"\lbrack": "[", r"\rbrack": "]", r"\approx": "≈", r"\cdot": "·",
            r"\times": "×", r"\sum": "Σ", r"\arg\min": "argmin", r"\alpha": "α",
            r"\phi": "φ", r"\pi": "π", r"\xi": "ξ", r"\Omega": "Ω",
            r"\mathcal{L}": "L", r"\partial": "∂", r"\quad": "  ", r"\,": " "}
    for k, v in syms.items():
        s = s.replace(k, v)
    s = s.replace("_{", "_").replace("^{", "^").replace("}", "")
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = s.replace("{", "")
    return re.sub(r"\s+", " ", s).strip()


def clean_plain(t):
    t = t.replace("---", "—").replace("--", "–")
    t = t.replace("\\[", "[").replace("\\]", "]").replace("\\#", "#").replace("\\_", "_")
    return t


_INLINE = re.compile(r"(\*\*.+?\*\*)|(`[^`]+`)|(\$[^$]+\$)|(\*[^*\n]+?\*)")


def add_runs(par, text):
    pos = 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            r = par.add_run(clean_plain(text[pos:m.start()]))
        tok = m.group(0)
        if tok.startswith("**"):
            r = par.add_run(clean_plain(tok[2:-2])); r.bold = True
        elif tok.startswith("`"):
            r = par.add_run(tok[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(10.5)
        elif tok.startswith("$"):
            r = par.add_run(simplify_math(tok)); r.italic = True
        elif tok.startswith("*"):
            r = par.add_run(clean_plain(tok[1:-1])); r.italic = True
        pos = m.end()
    if pos < len(text):
        par.add_run(clean_plain(text[pos:]))


def parse_img_width(attr):
    if not attr:
        return Inches(CONTENT_WIDTH_IN)
    m = re.search(r'width\s*=\s*"?([0-9.]+)in"?', attr)
    if m:
        return Inches(float(m.group(1)))
    if "100%" in attr:
        return Inches(CONTENT_WIDTH_IN)
    return Inches(CONTENT_WIDTH_IN)


lines = open(MD, encoding="utf-8").read().split("\n")
i = 0
IMG = re.compile(r"^!\[(.*?)\]\((.*?)\)(\{.*\})?\s*$")
n = len(lines)

while i < n:
    line = lines[i]
    s = line.strip()

    if not s:
        i += 1
        continue

    # horizontal rule (dong toan dau '-', >= 3)
    if re.fullmatch(r"-{3,}", s):
        i += 1
        continue

    # block math ($$...$$) -> can giua, in nghieng, bo $$
    if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(simplify_math(s.strip("$"))); r.italic = True
        i += 1
        continue

    # image
    mimg = IMG.match(line)
    if mimg:
        caption, path, attr = mimg.group(1), mimg.group(2), mimg.group(3)
        abspath = os.path.join(HERE, path.replace("/", os.sep))
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if os.path.exists(abspath):
            p.add_run().add_picture(abspath, width=parse_img_width(attr))
        else:
            r = p.add_run(f"[THIẾU ẢNH: {path}]"); r.font.color.rgb = RGBColor(0xC0, 0, 0)
        cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(cap, caption)
        for run in cap.runs:
            run.italic = True
            run.font.size = Pt(10.5)
        i += 1
        continue

    # heading
    mh = re.match(r"^(#{1,6})\s+(.*)$", line)
    if mh:
        level, txt = len(mh.group(1)), mh.group(2)
        if level == 1:
            h = doc.add_heading("", level=0)
        else:
            h = doc.add_heading("", level=min(level - 1, 4))
        add_runs(h, txt)
        i += 1
        continue

    # table (pipe)
    if s.startswith("|"):
        tbl_lines = []
        while i < n and lines[i].strip().startswith("|"):
            tbl_lines.append(lines[i].strip())
            i += 1
        # bo dong separator |---|
        rows = [row for row in tbl_lines if not re.fullmatch(r"\|[\s:|-]+\|", row)]
        cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
        ncol = max(len(r) for r in cells)
        t = doc.add_table(rows=len(cells), cols=ncol)
        try:
            t.style = "Table Grid"
        except KeyError:
            pass
        for ri, row in enumerate(cells):
            for ci in range(ncol):
                cell = t.cell(ri, ci)
                cell.paragraphs[0].text = ""
                val = row[ci] if ci < len(row) else ""
                add_runs(cell.paragraphs[0], val)
                if ri == 0:
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
        doc.add_paragraph()
        continue

    # blockquote
    if s.startswith(">"):
        buf = []
        while i < n and lines[i].strip().startswith(">"):
            buf.append(lines[i].strip()[1:].strip())
            i += 1
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.3)
        add_runs(p, " ".join(buf))
        for run in p.runs:
            run.italic = True
        continue

    # bullet list
    mb = re.match(r"^\s*[-*]\s+(.*)$", line)
    if mb:
        p = doc.add_paragraph(style="List Bullet")
        add_runs(p, mb.group(1))
        i += 1
        continue

    # numbered list
    mn = re.match(r"^\s*\d+\.\s+(.*)$", line)
    if mn:
        p = doc.add_paragraph(style="List Number")
        add_runs(p, mn.group(1))
        i += 1
        continue

    # normal paragraph (gom den dong trong)
    buf = [line]
    i += 1
    while i < n and lines[i].strip() and not lines[i].strip().startswith(("|", ">", "#", "!", "-", "*")) \
            and not re.match(r"^\s*\d+\.\s", lines[i]):
        buf.append(lines[i]); i += 1
    p = doc.add_paragraph()
    add_runs(p, " ".join(x.strip() for x in buf))

doc.save(OUT)
print(f"Saved {OUT}")
print(f"Paragraphs: {len(doc.paragraphs)}, Tables: {len(doc.tables)}, "
      f"Images: {sum(1 for s in doc.inline_shapes)}")
