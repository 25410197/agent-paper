# -*- coding: utf-8 -*-
"""
Chuyen BaoCao_ChuyenDe_ChiliEdgeNet_UIT_VN.md -> .docx dung dung template
UIT chinh thuc "Report_Template (Team).docx" (bia + trang tom tat + Heading 1/2).

Khac voi build_conference_docx_vn.py (template Springer LNCS 2 cot, dung de
nop hoi nghi): script nay danh cho BAO CAO CHUYEN DE TOT NGHIEP UIT, 1 cot,
co bia, muc luc, danh muc bang/hinh/tu viet tat, chuong duoc danh so
CHUONG 1..7 + KET LUAN + TAI LIEU THAM KHAO + PHU LUC.

CACH DUNG: sua noi dung trong BaoCao_ChuyenDe_ChiliEdgeNet_UIT_VN.md roi chay
lai `python build_thesis_docx_vn.py`.
"""
import copy
import os
import re
import sys as _sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Cm, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
# figs/ va mathomml.py nam o thu muc CHA (outputs/), luan-van/ la con cua no.
ASSET_DIR = os.path.dirname(HERE)
if ASSET_DIR not in _sys.path:
    _sys.path.insert(0, ASSET_DIR)

try:
    from mathomml import latex_to_omath
    from mathomml import available as _omath_available

    HAS_OMATH = _omath_available()
except Exception:
    HAS_OMATH = False

MD = os.path.join(HERE, "BaoCao_ChuyenDe_ChiliEdgeNet_UIT_VN.md")
TEMPLATE = os.path.join(HERE, "Report_Template (Team).docx")
OUT = os.path.join(HERE, "BaoCao_ChuyenDe_ChiliEdgeNet_UIT_VN.docx")

FONT_NAME = "Times New Roman"
BODY_PT = 13

# ==== THONG TIN CA NHAN (placeholder - dien sau) =============================
STUDENT_LINE = "<Họ và tên sinh viên> - <MSSV>"
ADVISOR_LINE = "<Học hàm/học vị> <Họ và tên giảng viên hướng dẫn>"
FACULTY_LINE = "<TÊN KHOA / BỘ MÔN>"
DATE_LINE_1 = "Thành phố Hồ Chí Minh, tháng "
DATE_LINE_2 = " năm "
TITLE_VN = ("ChiliEdgeNet: Mô hình lai CNN-Transformer nhẹ cho nhận diện "
            "bệnh cây ớt trên thiết bị biên")

if not os.path.exists(TEMPLATE):
    raise SystemExit(f"Khong tim thay template: {TEMPLATE}")
if not os.path.exists(MD):
    raise SystemExit(f"Khong tim thay MD: {MD}")

doc = docx.Document(TEMPLATE)
body = doc.element.body

# Template co 2 section: section bia (giu w:footerReference tro toi footer co so trang)
# va section noi dung (KHONG tu dinh nghia footer rieng - "Link to Previous" ke thua tu
# section bia). Vong lap ben duoi xoa moi doan van, ke ca doan chua sectPr an cua section
# bia -> mat luon tham chieu ke thua do, Word tu sinh footer rong khi luu (mat so trang).
# Sao chep truoc footerReference/headerReference cua section dau de gan lai cho section
# con lai sau khi don dep.
_orig_first_sectPr = doc.sections[0]._sectPr
_saved_hf_refs = [copy.deepcopy(el) for el in
                  _orig_first_sectPr.findall(qn("w:headerReference"))
                  + _orig_first_sectPr.findall(qn("w:footerReference"))]

for child in list(body):
    if child.tag != qn("w:sectPr"):
        body.remove(child)

# Giu 1 section duy nhat voi margin/kich thuoc trang giong template (1 inch deu).
sec = doc.sections[0]
_final_sectPr = sec._sectPr
_existing_hf = {(el.tag, el.get(qn("w:type"))) for el in
                _final_sectPr.findall(qn("w:headerReference"))
                + _final_sectPr.findall(qn("w:footerReference"))}
for _el in reversed(_saved_hf_refs):
    if (_el.tag, _el.get(qn("w:type"))) not in _existing_hf:
        _final_sectPr.insert(0, _el)
CONTENT_WIDTH_EMU = sec.page_width - sec.left_margin - sec.right_margin
CONTENT_WIDTH_IN = CONTENT_WIDTH_EMU / 914400
CONTENT_WIDTH_DXA = int(CONTENT_WIDTH_EMU / 635)  # EMU -> dxa (1 dxa = 635 EMU)
MIN_COL_DXA = 500

# Them style Heading 3 (template goc khong co) cho tieu muc con vd "2.4.1".
styles = doc.styles
if "Heading 3" not in [s.name for s in styles]:
    from docx.enum.style import WD_STYLE_TYPE

    h3 = styles.add_style("Heading 3", WD_STYLE_TYPE.PARAGRAPH)
    h3.base_style = styles["Heading 2"]
    h3.font.italic = True


def set_font(run, size=BODY_PT, bold=False, italic=False, color=RGBColor(0, 0, 0)):
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), FONT_NAME)


def base_para(align=None, line_spacing=1.5, first_line_indent=None,
              space_after=6, style=None):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    return p


def add_field_run(paragraph, field_instr, cached_text="", bold=False, size=BODY_PT):
    def _r():
        r = OxmlElement("w:r")
        return r

    def _rpr(r):
        rpr = OxmlElement("w:rPr")
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), FONT_NAME)
        rFonts.set(qn("w:eastAsia"), FONT_NAME)
        rFonts.set(qn("w:hAnsi"), FONT_NAME)
        rpr.append(rFonts)
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rpr.append(sz)
        if bold:
            rpr.append(OxmlElement("w:b"))
        r.append(rpr)

    r1 = _r(); _rpr(r1); fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin"); r1.append(fld1)
    r2 = _r(); _rpr(r2); instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve"); instr.text = f" {field_instr} "
    r2.append(instr)
    r3 = _r(); _rpr(r3); fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "separate"); r3.append(fld3)
    r4 = _r(); _rpr(r4); t4 = OxmlElement("w:t"); t4.text = cached_text
    r4.append(t4)
    r5 = _r(); _rpr(r5); fld5 = OxmlElement("w:fldChar")
    fld5.set(qn("w:fldCharType"), "end"); r5.append(fld5)
    for r in (r1, r2, r3, r4, r5):
        paragraph._p.append(r)


def add_hyperlink(par, url, text, size=BODY_PT):
    r_id = par.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_NAME); rFonts.set(qn("w:eastAsia"), FONT_NAME)
    rFonts.set(qn("w:hAnsi"), FONT_NAME)
    rpr.append(rFonts)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rpr.append(sz)
    col = OxmlElement("w:color"); col.set(qn("w:val"), "0563C1"); rpr.append(col)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    run.append(rpr)
    t = OxmlElement("w:t"); t.text = text; run.append(t)
    hl.append(run)
    par._p.append(hl)


def simplify_math(s):
    s = s.strip().strip("$")
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\mathbb\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\widetilde\{([^{}]*)\}", r"~\1", s)
    s = re.sub(r"\\dfrac", r"\\frac", s)
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    syms = {r"\left[": "[", r"\right]": "]", r"\left(": "(", r"\right)": ")",
            r"\lbrack": "[", r"\rbrack": "]", r"\approx": "≈", r"\cdot": "·",
            r"\times": "×", r"\sum": "Σ", r"\arg\min": "argmin", r"\alpha": "α",
            r"\phi": "φ", r"\pi": "π", r"\xi": "ξ", r"\Omega": "Ω", r"\mu": "μ",
            r"\sigma": "σ", r"\gamma": "γ", r"\beta": "β", r"\epsilon": "ε",
            r"\chi": "χ", r"\odot": "⊙", r"\langle": "〈", r"\rangle": "〉",
            r"\mathcal{L}": "L", r"\partial": "∂", r"\quad": "  ", r"\,": " "}
    for k, v in syms.items():
        s = s.replace(k, v)
    s = s.replace("_{", "_").replace("^{", "^").replace("}", "")
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    s = s.replace("{", "")
    return re.sub(r"\s+", " ", s).strip()


def clean_plain(t):
    t = t.replace("---", "-").replace("—", "-").replace("–", "-").replace("--", "-")
    t = t.replace("\\[", "[").replace("\\]", "]").replace("\\#", "#").replace("\\_", "_")
    return t


_INLINE = re.compile(r"(\*\*.+?\*\*)|(`[^`]+`)|(\$[^$]+\$)|(\*[^*\n]+?\*)")


def add_runs(par, text, size=BODY_PT, base_italic=False, base_bold=False):
    pos = 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            r = par.add_run(clean_plain(text[pos:m.start()]))
            set_font(r, size=size, bold=base_bold, italic=base_italic)
        tok = m.group(0)
        if tok.startswith("**"):
            r = par.add_run(clean_plain(tok[2:-2]))
            set_font(r, size=size, bold=True, italic=base_italic)
        elif tok.startswith("`"):
            r = par.add_run(tok[1:-1])
            r.font.name = "Consolas"; r.font.size = Pt(size - 1)
        elif tok.startswith("$"):
            _ltx = tok.strip("$").strip()
            _done = False
            if HAS_OMATH:
                try:
                    par._p.append(latex_to_omath(_ltx)); _done = True
                except Exception:
                    _done = False
            if not _done:
                r = par.add_run(simplify_math(tok))
                set_font(r, size=size, bold=base_bold, italic=True)
        elif tok.startswith("*"):
            r = par.add_run(clean_plain(tok[1:-1]))
            set_font(r, size=size, bold=base_bold, italic=True)
        pos = m.end()
    if pos < len(text):
        r = par.add_run(clean_plain(text[pos:]))
        set_font(r, size=size, bold=base_bold, italic=base_italic)


def add_ref_with_doi(par, text, size=BODY_PT):
    m = re.search(r"^(.*DOI:\s*)(\S+)\s*$", text)
    if m:
        add_runs(par, m.group(1), size=size)
        doi = m.group(2).rstrip(".")
        add_hyperlink(par, f"https://doi.org/{doi}", doi, size=size)
        r = par.add_run("."); set_font(r, size=size)
        return
    m2 = re.search(r"^(.*Available:\s*)(\S+)\s*$", text)
    if m2:
        add_runs(par, m2.group(1), size=size)
        url = m2.group(2).rstrip(".")
        add_hyperlink(par, url, url, size=size)
        r = par.add_run("."); set_font(r, size=size)
        return
    add_runs(par, text, size=size)


def parse_img_width(attr):
    if attr:
        m = re.search(r"(\d+)\s*%", attr)
        if m:
            return Cm(CONTENT_WIDTH_IN * 2.54 * int(m.group(1)) / 100.0)
    return Cm(CONTENT_WIDTH_IN * 2.54)


_FONT_CACHE = {}
_FONT_SCALE = 200
try:
    from PIL import ImageFont

    def _get_font(bold):
        key = "bold" if bold else "regular"
        if key not in _FONT_CACHE:
            path = "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf"
            _FONT_CACHE[key] = ImageFont.truetype(path, _FONT_SCALE)
        return _FONT_CACHE[key]

    def text_width_pt(text, size_pt, bold=False):
        if not text:
            return 0.0
        font = _get_font(bold)
        bbox = font.getbbox(text)
        return (bbox[2] - bbox[0]) / _FONT_SCALE * size_pt
except Exception:
    def text_width_pt(text, size_pt, bold=False):
        mult = 0.58 if bold else 0.5
        return len(text) * size_pt * mult


def cell_longest_word_width_pt(raw_md_text, size_pt):
    is_bold_cell = "**" in raw_md_text
    plain = re.sub(r"[*`$]", "", raw_md_text)
    best = 0.0
    for tok in re.split(r"\s+", plain.strip()):
        if not tok:
            continue
        w = text_width_pt(tok, size_pt, bold=is_bold_cell)
        best = max(best, w)
    return best


IMG = re.compile(r"^!\[(.*?)\]\((.*?)\)(\{.*\})?\s*$")
TABLE_CAP = re.compile(r"^\*\*Bảng\s+\d+\.\s*(.*?)\*\*\s*(.*)$")
FIG_CAP_PREFIX = re.compile(r"^Hình\s+\d+\.\s*(.*)$")
CHAP_RE = re.compile(r"^CHƯƠNG\s+(\d+)")

raw_text = open(MD, encoding="utf-8").read()
raw = raw_text.split("\n")

# ---------------------------------------------------------------------------
# PASS 1: thu thap danh sach Hinh/Bang theo tung chuong (danh so N.M) truoc
# khi render, de dung cho DANH MUC BANG / DANH MUC HINH VE.
# ---------------------------------------------------------------------------
def collect_captions(lines):
    figs, tabs = [], []
    chap = None
    fig_ctr, tab_ctr = {}, {}
    for line in lines:
        s = line.strip()
        mh = re.match(r"^#\s+(.*)$", s)
        if mh:
            txt = mh.group(1).strip()
            mc = CHAP_RE.match(txt)
            if mc:
                chap = mc.group(1)
            elif txt.startswith("PHỤ LỤC"):
                chap = "PL"
            continue
        mimg = IMG.match(s)
        if mimg and chap is not None:
            fig_ctr[chap] = fig_ctr.get(chap, 0) + 1
            mfig = FIG_CAP_PREFIX.match(mimg.group(1))
            desc = mfig.group(1) if mfig else mimg.group(1)
            figs.append((chap, fig_ctr[chap], desc))
            continue
        mtc = TABLE_CAP.match(s)
        if mtc and chap is not None:
            tab_ctr[chap] = tab_ctr.get(chap, 0) + 1
            desc = mtc.group(1) + (" " + mtc.group(2).strip() if mtc.group(2).strip() else "")
            tabs.append((chap, tab_ctr[chap], desc))
    return figs, tabs


chap1_idx = next(i for i, l in enumerate(raw) if re.match(r"^#\s+CHƯƠNG\s+1\s*:", l.strip()))
FIGS, TABS = collect_captions(raw[chap1_idx:])

# ---------------------------------------------------------------------------
# Trich xuat front matter: title / keywords / abstract / summary outline.
# ---------------------------------------------------------------------------
title_line = raw[0].lstrip("#").strip()

abs_start = next(i for i, l in enumerate(raw) if l.strip() == "## Tóm tắt")
sum_marker = next(i for i in range(abs_start + 1, len(raw))
                   if raw[i].strip() == "<!-- SUMMARY_CONTENT -->")
abstract_lines = [l for l in raw[abs_start + 1:sum_marker] if l.strip()]

sum_end = next(i for i in range(sum_marker + 1, len(raw))
                if raw[i].strip() == "<!-- /SUMMARY_CONTENT -->")
summary_lines = raw[sum_marker + 1:sum_end]

rest_lines = raw[chap1_idx:]

# =============================================================================
# TRANG BIA
# =============================================================================
for txt in ["ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH",
            "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN",
            FACULTY_LINE]:
    p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    r = p.add_run(txt); set_font(r, size=BODY_PT, bold=True)

p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
r = p.add_run("-" * 12); set_font(r, size=BODY_PT, bold=True)

for _ in range(7):
    base_para(space_after=0)

p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
r = p.add_run("BÁO CÁO CHUYÊN ĐỀ TỐT NGHIỆP"); set_font(r, size=16, bold=True)

p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
r = p.add_run(TITLE_VN.upper()); set_font(r, size=18, bold=True)

for _ in range(6):
    base_para(space_after=0)

p = base_para(space_after=0)
r = p.add_run("Sinh viên thực hiện:"); set_font(r, size=BODY_PT, bold=True)
p = base_para(space_after=0)
r = p.add_run(STUDENT_LINE); set_font(r, size=BODY_PT)

base_para(space_after=0)
p = base_para(space_after=0)
r = p.add_run("Giảng viên hướng dẫn:"); set_font(r, size=BODY_PT, bold=True)
p = base_para(space_after=0)
r = p.add_run(ADVISOR_LINE); set_font(r, size=BODY_PT)

for _ in range(8):
    base_para(space_after=0)

p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
r = p.add_run(DATE_LINE_1); set_font(r, size=BODY_PT)
r = p.add_run("...."); set_font(r, size=BODY_PT)
r = p.add_run(DATE_LINE_2); set_font(r, size=BODY_PT)
r = p.add_run("...."); set_font(r, size=BODY_PT)

doc.add_page_break()

# =============================================================================
# BAO CAO TOM TAT
# =============================================================================
p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
r = p.add_run("BÁO CÁO TÓM TẮT"); set_font(r, size=19, bold=True)

p = base_para()
r = p.add_run("1. Tiêu đề báo cáo: "); set_font(r, size=BODY_PT, bold=True)
r = p.add_run(TITLE_VN.upper()); set_font(r, size=BODY_PT, bold=True)

p = base_para()
r = p.add_run("Tóm tắt nội dung: "); set_font(r, size=BODY_PT, bold=True)
first_para_lines = []
i = 0
while i < len(abstract_lines) and not abstract_lines[i].strip().startswith(("-", "*")):
    first_para_lines.append(abstract_lines[i]); i += 1
add_runs(p, " ".join(x.strip() for x in first_para_lines))

p = base_para()
r = p.add_run("2. Danh sách thành viên"); set_font(r, size=BODY_PT, bold=True)

t = doc.add_table(rows=2, cols=3)
t.style = "Table Grid"
hdr = ["MSSV", "Họ tên", "Ghi chú"]
row1 = ["<MSSV>", "<Họ và tên sinh viên>", "Chuyên đề tốt nghiệp cá nhân"]
for ci, val in enumerate(hdr):
    cell = t.cell(0, ci); cell.paragraphs[0].text = ""
    r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT, bold=True)
for ci, val in enumerate(row1):
    cell = t.cell(1, ci); cell.paragraphs[0].text = ""
    r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT)
base_para(space_after=6)

p = base_para()
r = p.add_run("3. Nội dung chi tiết"); set_font(r, size=BODY_PT, bold=True)

for line in summary_lines:
    s = line.strip()
    if not s:
        continue
    if s.startswith("Nội dung"):
        p = base_para(space_after=2)
        r = p.add_run(s); set_font(r, size=BODY_PT, bold=True)
    elif s.startswith("+"):
        p = base_para(first_line_indent=None, space_after=2)
        p.paragraph_format.left_indent = Cm(1)
        add_runs(p, s)

p = base_para()
r = p.add_run("4. Phân công công việc"); set_font(r, size=BODY_PT, bold=True)

t = doc.add_table(rows=2, cols=3)
t.style = "Table Grid"
hdr = ["MSSV", "Họ tên", "Nội dung được phân công"]
row1 = ["<MSSV>", "<Họ và tên sinh viên>", "Toàn bộ nội dung (báo cáo cá nhân)"]
for ci, val in enumerate(hdr):
    cell = t.cell(0, ci); cell.paragraphs[0].text = ""
    r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT, bold=True)
for ci, val in enumerate(row1):
    cell = t.cell(1, ci); cell.paragraphs[0].text = ""
    r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT)

doc.add_page_break()

# =============================================================================
# MUC LUC (TOC field - can F9 / Update Field trong Word de hien day du)
# =============================================================================
p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
r = p.add_run("MỤC LỤC"); set_font(r, size=16, bold=True)

p = base_para(space_after=6)
add_field_run(p, r'TOC \o "1-3" \h \z \u',
              "Nhấn chuột phải > Update Field (hoặc Ctrl+A rồi F9) trong Word để tạo mục lục.")

doc.add_page_break()

# =============================================================================
# DANH MUC BANG / HINH (danh sach tinh, danh so theo chuong da tinh o PASS 1)
# =============================================================================
p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
r = p.add_run("DANH MỤC BẢNG"); set_font(r, size=16, bold=True)
for chap, seq, desc in TABS:
    p = base_para(space_after=3, first_line_indent=None)
    r = p.add_run(f"Bảng {chap}.{seq}. "); set_font(r, size=BODY_PT, bold=True)
    add_runs(p, desc)

doc.add_page_break()

p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
r = p.add_run("DANH MỤC HÌNH VẼ"); set_font(r, size=16, bold=True)
for chap, seq, desc in FIGS:
    p = base_para(space_after=3, first_line_indent=None)
    r = p.add_run(f"Hình {chap}.{seq}. "); set_font(r, size=BODY_PT, bold=True)
    add_runs(p, desc)

doc.add_page_break()

# =============================================================================
# DANH MUC TU VIET TAT
# =============================================================================
ABBR = [
    ("CNN", "Convolutional Neural Network", "Mạng nơ-ron tích chập"),
    ("ViT", "Vision Transformer", "Bộ biến đổi thị giác"),
    ("LLM", "Large Language Model", "Mô hình ngôn ngữ lớn"),
    ("RoPE", "Rotary Position Embedding", "Mã hóa vị trí quay"),
    ("GQA", "Grouped-Query Attention", "Chú ý truy vấn theo nhóm"),
    ("RMSNorm", "Root Mean Square Normalization", "Chuẩn hóa theo căn bậc hai trung bình bình phương"),
    ("XAI", "Explainable AI", "AI giải thích được"),
    ("SOTA", "State Of The Art", "Hiện đại nhất / dẫn đầu"),
    ("CI", "Confidence Interval", "Khoảng tin cậy"),
    ("PSNR", "Peak Signal-to-Noise Ratio", "Tỉ số tín hiệu đỉnh trên nhiễu"),
    ("CPU", "Central Processing Unit", "Bộ xử lý trung tâm"),
    ("GPU", "Graphics Processing Unit", "Bộ xử lý đồ họa"),
    ("API", "Application Programming Interface", "Giao diện lập trình ứng dụng"),
    ("pp", "percentage point", "Điểm phần trăm"),
    ("F1", "F1-score", "Điểm F1 (trung bình điều hòa Precision/Recall)"),
    ("MLP", "Multi-Layer Perceptron", "Mạng perceptron đa lớp"),
    ("DS", "Dataset", "Bộ dữ liệu"),
]
p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
r = p.add_run("DANH MỤC TỪ VIẾT TẮT"); set_font(r, size=16, bold=True)

t = doc.add_table(rows=len(ABBR) + 1, cols=3)
t.style = "Table Grid"
for ci, val in enumerate(["Từ viết tắt", "Tiếng Anh", "Giải thích (tiếng Việt)"]):
    cell = t.cell(0, ci); cell.paragraphs[0].text = ""
    r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT, bold=True)
for ri, (ab, en, vi) in enumerate(ABBR, start=1):
    for ci, val in enumerate([ab, en, vi]):
        cell = t.cell(ri, ci); cell.paragraphs[0].text = ""
        r = cell.paragraphs[0].add_run(val); set_font(r, size=BODY_PT)

doc.add_page_break()

# =============================================================================
# NOI DUNG CHINH: CHUONG 1..7, KET LUAN, TAI LIEU THAM KHAO, PHU LUC
# =============================================================================
lines = rest_lines
n = len(lines)
i = 0
prev_is_block_boundary = True
first_chapter = True
_fig_ctr, _tab_ctr = {}, {}
_cur_chap = None

while i < n:
    line = lines[i]
    s = line.strip()

    if not s:
        i += 1
        continue

    if re.fullmatch(r"-{3,}", s):
        i += 1
        continue

    if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
        p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=None)
        _ltx = s.strip("$").strip()
        if HAS_OMATH:
            try:
                p._p.append(latex_to_omath(_ltx))
            except Exception:
                r = p.add_run(simplify_math(_ltx)); set_font(r, italic=True)
        else:
            r = p.add_run(simplify_math(_ltx)); set_font(r, italic=True)
        prev_is_block_boundary = True
        i += 1
        continue

    mimg = IMG.match(line)
    if mimg:
        caption_raw, path, attr = mimg.group(1), mimg.group(2), mimg.group(3)
        abspath = os.path.normpath(os.path.join(HERE, path))
        p = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=None, space_after=2)
        if os.path.exists(abspath):
            p.add_run().add_picture(abspath, width=parse_img_width(attr))
        else:
            r = p.add_run(f"[THIẾU ẢNH: {path}]"); set_font(r, color=RGBColor(0xC0, 0, 0))

        mfig = FIG_CAP_PREFIX.match(caption_raw)
        desc = mfig.group(1) if mfig else caption_raw
        _fig_ctr[_cur_chap] = _fig_ctr.get(_cur_chap, 0) + 1
        cap = base_para(align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=None, space_after=10)
        r = cap.add_run(f"Hình {_cur_chap}.{_fig_ctr[_cur_chap]}. ")
        set_font(r, size=BODY_PT - 1, bold=True)
        add_runs(cap, desc, size=BODY_PT - 1)
        prev_is_block_boundary = True
        i += 1
        continue

    mtc = TABLE_CAP.match(s)
    if mtc:
        desc, trailing = mtc.group(1), mtc.group(2)
        _tab_ctr[_cur_chap] = _tab_ctr.get(_cur_chap, 0) + 1
        cap = base_para(first_line_indent=None, space_after=4)
        r = cap.add_run(f"Bảng {_cur_chap}.{_tab_ctr[_cur_chap]}. ")
        set_font(r, bold=True)
        add_runs(cap, desc)
        if trailing.strip():
            add_runs(cap, " " + trailing.strip())
        i += 1
        continue

    mh = re.match(r"^(#{1,3})\s+(.*)$", line)
    if mh:
        level, txt = len(mh.group(1)), mh.group(2).strip()
        if level == 1:
            mc = CHAP_RE.match(txt)
            is_chapter = bool(mc)
            is_section_divider = txt in ("KẾT LUẬN", "TÀI LIỆU THAM KHẢO", "PHỤ LỤC")
            if is_chapter:
                _cur_chap = mc.group(1)
            elif txt == "PHỤ LỤC":
                _cur_chap = "PL"
            if not first_chapter:
                doc.add_page_break()
            first_chapter = False
            if is_chapter:
                h = doc.add_paragraph(style="Heading 1")
                h.alignment = WD_ALIGN_PARAGRAPH.CENTER
                h.paragraph_format.line_spacing = 1.5
                r = h.add_run(txt); set_font(r, size=16, bold=True)
            else:
                h = base_para(align=WD_ALIGN_PARAGRAPH.CENTER)
                r = h.add_run(txt); set_font(r, size=16, bold=True)
        elif level == 2:
            h = doc.add_paragraph(style="Heading 2")
            h.paragraph_format.line_spacing = 1.5
            r = h.add_run(txt); set_font(r, size=BODY_PT, bold=True)
        else:
            h = doc.add_paragraph(style="Heading 3")
            h.paragraph_format.line_spacing = 1.5
            r = h.add_run(txt); set_font(r, size=BODY_PT, bold=True, italic=True)
        prev_is_block_boundary = True
        i += 1
        continue

    if s.startswith("|"):
        tbl_lines = []
        while i < n and lines[i].strip().startswith("|"):
            tbl_lines.append(lines[i].strip())
            i += 1
        sep_row = None
        rows = []
        for row in tbl_lines:
            if re.fullmatch(r"\|[\s:|-]+\|", row):
                sep_row = row
                continue
            rows.append(row)
        aligns = []
        if sep_row:
            for c in sep_row.strip("|").split("|"):
                c = c.strip()
                if c.startswith(":") and c.endswith(":"):
                    aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
                elif c.endswith(":"):
                    aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
                else:
                    aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
        cells = [[c.strip() for c in row.strip("|").split("|")] for row in rows]
        ncol = max(len(r) for r in cells)
        while len(aligns) < ncol:
            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)

        table_font_pt = 11 if ncol <= 5 else (10 if ncol == 6 else 9)

        CELL_MARGIN_PT = 14.0
        min_dxa = []
        for ci in range(ncol):
            vals = [row[ci] if ci < len(row) else "" for row in cells]
            max_w_pt = max((cell_longest_word_width_pt(v, table_font_pt) for v in vals), default=20.0)
            need = int((max_w_pt + CELL_MARGIN_PT) * 20)
            min_dxa.append(max(need, MIN_COL_DXA))

        total_min = sum(min_dxa)
        if total_min <= CONTENT_WIDTH_DXA:
            leftover = CONTENT_WIDTH_DXA - total_min
            col_widths_dxa = [d + int(leftover * d / total_min) for d in min_dxa]
        else:
            col_widths_dxa = [max(int(d * CONTENT_WIDTH_DXA / total_min), 300) for d in min_dxa]
        diff = CONTENT_WIDTH_DXA - sum(col_widths_dxa)
        col_widths_dxa[-1] += diff

        t = doc.add_table(rows=len(cells), cols=ncol)
        t.style = "Table Grid"
        t.autofit = False
        tbl_pr = t._tbl.tblPr
        jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "center")
        tbl_pr.append(jc)
        layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed")
        tbl_pr.append(layout)
        tblw = tbl_pr.find(qn("w:tblW"))
        if tblw is None:
            tblw = OxmlElement("w:tblW"); tbl_pr.append(tblw)
        tblw.set(qn("w:type"), "dxa"); tblw.set(qn("w:w"), str(CONTENT_WIDTH_DXA))

        grid = t._tbl.find(qn("w:tblGrid"))
        for gc, w in zip(grid.findall(qn("w:gridCol")), col_widths_dxa):
            gc.set(qn("w:w"), str(w))

        for ri, row in enumerate(cells):
            if ri == 0 and len(cells) > 15:
                trPr = t.rows[0]._tr.get_or_add_trPr()
                th = OxmlElement("w:tblHeader"); trPr.append(th)
            for ci in range(ncol):
                cell = t.cell(ri, ci)
                cell.paragraphs[0].text = ""
                val = row[ci] if ci < len(row) else ""
                val_wrap = re.sub(r"([_-])(?=[^\s])", "\\1" + "​", val)
                cp = cell.paragraphs[0]
                cp.alignment = aligns[ci]
                cp.paragraph_format.space_after = Pt(2)
                cp.paragraph_format.line_spacing = 1.0
                add_runs(cp, val_wrap, size=table_font_pt, base_bold=(ri == 0))
                cell.width = Pt(col_widths_dxa[ci] / 20)
        doc.add_paragraph()
        prev_is_block_boundary = True
        continue

    mb = re.match(r"^\s*[-*]\s+(.*)$", line)
    if mb:
        p = base_para(first_line_indent=None, space_after=2)
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        r = p.add_run("• "); set_font(r)
        add_runs(p, mb.group(1))
        prev_is_block_boundary = True
        i += 1
        continue

    mn = re.match(r"^\s*(\d+)\.\s+(.*)$", line)
    if mn:
        p = base_para(first_line_indent=None, space_after=4)
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        r = p.add_run(f"{mn.group(1)}. "); set_font(r, bold=True)
        add_runs(p, mn.group(2))
        prev_is_block_boundary = True
        i += 1
        continue

    mref = re.match(r"^\[(\d+)\]\s*(.*)$", s)
    if mref:
        p = base_para(first_line_indent=None, space_after=4)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        r = p.add_run(f"[{mref.group(1)}] "); set_font(r)
        add_ref_with_doi(p, mref.group(2))
        i += 1
        continue

    buf = [line]
    i += 1
    while i < n and lines[i].strip() and not lines[i].strip().startswith(("|", "#", "!", "-", "*", "[")) \
            and not re.match(r"^\s*\d+\.\s", lines[i]):
        buf.append(lines[i]); i += 1
    p = base_para(align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                   first_line_indent=1.0 if prev_is_block_boundary else 1.0)
    add_runs(p, " ".join(x.strip() for x in buf))
    prev_is_block_boundary = False

doc.save(OUT)
print(f"Saved: {OUT}")
print(f"Paragraphs: {len(doc.paragraphs)} | Tables: {len(doc.tables)} | "
      f"Images: {sum(1 for _ in doc.inline_shapes)}")
print(f"Figures collected: {len(FIGS)} | Tables collected: {len(TABS)}")
print("\n>>> Mo file trong Word: Ctrl+A roi F9 de sinh Muc luc (TOC field).")
print(">>> Dien cac truong <...> (sinh vien, MSSV, GVHD, khoa, ngay thang) o trang bia/tom tat.")
