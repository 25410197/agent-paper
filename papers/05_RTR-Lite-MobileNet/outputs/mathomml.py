# -*- coding: utf-8 -*-
"""
Chuyen LaTeX -> OMML (Office Math) de Word render thanh CONG THUC THAT, thay vi
text tho kieu simplify_math. Toolchain:
  LaTeX --latex2mathml--> MathML --MML2OMML.XSL (cua MS Office)--> OMML <m:oMath>

Dung chung boi build_springer_docx.py (EN) va build_springer_docx_vn.py (VN).
Neu khong tim thay latex2mathml hoac MML2OMML.XSL -> available()=False, build
script se tu dong fallback ve simplify_math (van chay duoc, chi la text tho).
"""
import os

from lxml import etree

try:
    from latex2mathml.converter import convert as _latex2mathml
except Exception:  # pragma: no cover
    _latex2mathml = None

from docx.oxml import parse_xml

# MML2OMML.XSL di kem MS Office (Word phai da cai). Do vai vi tri pho bien.
_XSL_CANDIDATES = [
    r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL",
    r"C:\Program Files\Microsoft Office\Office16\MML2OMML.XSL",
    r"C:\Program Files (x86)\Microsoft Office\Office16\MML2OMML.XSL",
    r"C:\Program Files\Microsoft Office\Office15\MML2OMML.XSL",
]

_xsl_path = next((p for p in _XSL_CANDIDATES if os.path.exists(p)), None)
_transform = etree.XSLT(etree.parse(_xsl_path)) if _xsl_path else None

# ---------------------------------------------------------------------------
# CO CHU CONG THUC (chinh o DAY neu thay cong thuc to/nho qua trong Word).
# Don vi: point (pt). Than bai Springer ~10pt, caption 9pt. Dat 10.0 de cong
# thuc ngang chu than bai; muon nho hon thi giam (vd 9.0), to hon thi tang.
# ---------------------------------------------------------------------------
MATH_SIZE_PT = 10.0

_M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def available():
    """True neu du dieu kien LaTeX->OMML (co latex2mathml va MML2OMML.XSL)."""
    return _latex2mathml is not None and _transform is not None


def _stamp_size(root, size_pt):
    """Dong dau co chu (w:sz/w:szCs, don vi half-point) len moi run <m:r> cua
    cong thuc, de Word khong render theo co mac dinh (thuong to hon than bai)."""
    val = str(int(round(size_pt * 2)))
    for r in root.iter(_M + "r"):
        rpr = r.find(_W + "rPr")
        if rpr is None:
            rpr = etree.Element(_W + "rPr")
            mrpr = r.find(_M + "rPr")
            if mrpr is not None:
                mrpr.addnext(rpr)  # w:rPr phai dung sau m:rPr, truoc m:t
            else:
                r.insert(0, rpr)
        for tag in (_W + "sz", _W + "szCs"):
            e = rpr.find(tag)
            if e is None:
                e = etree.SubElement(rpr, tag)
            e.set(_W + "val", val)


def latex_to_omath(latex, size_pt=None):
    """LaTeX (khong gom dau $) -> element <m:oMath> (python-docx oxml).

    size_pt: co chu cong thuc (pt); None -> dung MATH_SIZE_PT.
    Nem loi neu available()=False; goi latex_to_omath phai kem kiem tra available()
    o phia build script de biet co fallback hay khong.
    """
    if not available():
        raise RuntimeError("latex2mathml hoac MML2OMML.XSL khong san sang")
    mml = _latex2mathml(latex)
    omml_root = _transform(etree.fromstring(mml)).getroot()
    if size_pt is None:
        size_pt = MATH_SIZE_PT
    if size_pt:
        _stamp_size(omml_root, size_pt)
    return parse_xml(etree.tostring(omml_root))
