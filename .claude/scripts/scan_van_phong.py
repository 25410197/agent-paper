"""Quét cơ học văn bản tiếng Việt cho lệnh /humanize-review. CHỈ ĐỌC, không sửa file nguồn.

Dùng: python .claude/scripts/scan_van_phong.py <file .docx|.md|.txt> [--text ra.txt]
In ra: ký tự đặc biệt, câu quá dài, cụm từ lặp, câu gần giống nhau ở các mục khác nhau.
Kết quả là ứng viên để người đọc xem lại, KHÔNG phải bằng chứng hay phần trăm AI.
"""
import argparse, collections, re, statistics, sys, unicodedata

CHAT = [r"oaicite", r"contentReference", r"turn\d+(?:search|view|news)\d+", r"utm_source=(?:chatgpt|openai|perplexity)", r"\[cite_start\]", r"\[cite:"]
MARKDOWN = [r"\*\*[^*\n]+\*\*", r"^#{1,6} ", r"```", r"\\\(|\\\)|\\\[|\\\]"]
CUM = ["thay vì", "không phải", "chứ không", "không chỉ", "cho thấy", "vì vậy", "vì thế", "tuy nhiên", "ngoài ra", "bên cạnh đó",
       "đồng thời", "đóng vai trò", "góp phần", "nâng cao", "toàn diện", "cốt lõi", "đáng chú ý", "cần lưu ý", "về bản chất",
       "một cách", "minh bạch", "xuyên suốt", "hoàn toàn", "đáng kể"]


def doc(path):
    """Trả về [(vị trí, loại, chữ)], loại: van | bang | tieude."""
    if not path.lower().endswith(".docx"):
        out, muc, code = [], "", False
        for i, l in enumerate(open(path, encoding="utf-8-sig"), 1):
            l = l.rstrip("\n")
            if l.startswith("```"):
                code = not code
            if code or not l.strip():
                continue
            h = re.match(r"#{1,6} (.*)", l)
            if h:
                muc = h[1]
            out.append((f"dòng {i} ({muc})" if muc else f"dòng {i}", "tieude" if h else "bang" if l.startswith("|") else "van", l))
        return out
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(path)
    out, muc = [], "đầu tài liệu"
    for el in d.element.body.iterchildren():
        if el.tag.endswith("}p"):
            p = Paragraph(el, d)
            st, t = (p.style.name if p.style is not None else ""), p.text.strip()
            if not t or st.lower().startswith(("toc", "table of figures")):
                continue
            h = st.startswith(("Heading", "Title"))
            if h:
                muc = t
            if t.upper().startswith("TÀI LIỆU THAM KHẢO"):
                muc = "TÀI LIỆU THAM KHẢO"
            out.append((muc, "tieude" if h else "van", t))
        elif el.tag.endswith("}tbl"):
            for r in Table(el, d).rows:
                for t in dict.fromkeys(c.text.strip() for c in r.cells):
                    if t:
                        out.append((muc + " / bảng", "bang", t))
    return out


def nhom(c):
    o = ord(c)
    if o in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD, 0x200E, 0x200F) or 0x202A <= o <= 0x202E or 0xE0000 <= o <= 0xE007F:
        return "1. Ký tự ẩn"
    if o in (0x00A0, 0x202F, 0x3000) or 0x2000 <= o <= 0x200A:
        return "2. Khoảng trắng lạ"
    if o == 0x2014:
        return "3. Gạch dài (—)"
    if c in "“”‘’":
        return "4. Ngoặc cong"
    if o == 0x2026:
        return "5. Dấu ba chấm liền (…)"
    if 0x2190 <= o <= 0x21FF:
        return "6. Mũi tên"
    if 0x1F000 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF:
        return "7. Emoji, ký hiệu trang trí"
    if 0x1D400 <= o <= 0x1D7FF:
        return "8. Chữ toán Unicode"
    if unicodedata.category(c) == "Co":
        return "9. Ký tự vùng riêng"
    return None


def quet(D):
    kq = collections.defaultdict(list)
    for v, _, t in D:
        for i, c in enumerate(t):
            g = nhom(c)
            if g:
                kq[g].append((v, t[max(0, i - 25):i + 25], f"U+{ord(c):04X}"))
        for m in re.finditer(r"(?<=[^\W\d]) – (?=[^\W\d])", t):
            kq["3b. Gạch vừa nối chữ (–)"].append((v, t[max(0, m.start() - 25):m.end() + 25], "U+2013"))
        if unicodedata.normalize("NFC", t) != t:
            kq["10. Dấu tiếng Việt dạng tổ hợp (NFD)"].append((v, t[:50], "NFD"))
        for w in re.findall(r"\w+", t):
            if re.search(r"[a-zA-Z]", w) and re.search(r"[\u0400-\u04FF]", w):
                kq["11. Chữ Kirin lẫn trong từ Latin"].append((v, w, "Cyrillic"))
        for p in CHAT:
            kq["12. Dấu vết chép từ chatbot"] += [(v, m[0], "chatbot") for m in re.finditer(p, t)]
        for p in MARKDOWN:
            kq["13. Markdown/LaTeX còn sót"] += [(v, m[0][:50], "markdown") for m in re.finditer(p, t)]
    return kq


def cau(D):
    for v, k, t in D:
        if k == "van" and not re.match(r"\[\d+\] ", t):
            for s in re.split(r"(?<=[.!?])\s+(?=[^\W\d_])", t):
                if len(s.split()) > 2:
                    yield v, s


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser()
    a.add_argument("file"); a.add_argument("--text"); a.add_argument("--dai", type=int, default=40)
    a = a.parse_args()
    D = doc(a.file)
    if a.text:
        open(a.text, "w", encoding="utf-8").write("\n\n".join(f"[{v}] {t}" for v, k, t in D if k != "bang"))
    print("== KÝ TỰ ĐẶC BIỆT (gồm cả bảng, tài liệu tham khảo)")
    K = quet(D)
    for g in sorted(K, key=lambda x: float(re.match(r"\d+", x)[0])):
        if K[g]:
            print(f"{g}: {len(K[g])} {dict(collections.Counter(x[2] for x in K[g]))}")
            for v, n, _ in K[g][:6]:
                print(f"    [{v[:45]}] …{n!r}…")
    if not any(K.values()):
        print("Không có.")
    TL = {v for v, *_ in D if v.startswith("TÀI LIỆU THAM KHẢO")}
    C = [(v, s) for v, s in cau(D) if v not in TL]
    n = [len(s.split()) for _, s in C]
    if not n:
        return
    dai = sorted(((len(s.split()), v, s) for v, s in C if len(s.split()) >= a.dai), reverse=True)
    print(f"\n== ĐỘ DÀI CÂU: {len(n)} câu, trung bình {statistics.mean(n):.1f} từ, độ lệch {statistics.pstdev(n):.1f}; {len(dai)} câu từ {a.dai} từ trở lên")
    for l, v, s in dai[:15]:
        print(f"    {l} từ [{v[:45]}] {s[:90]}…")
    txt = "\n".join(s for _, s in C).lower(); tu = len(re.findall(r"\w+", txt))
    print(f"\n== CỤM TỪ LẶP ({tu} từ)")
    print("   ", ", ".join(f"{k} {txt.count(k)}" for k in sorted(CUM, key=lambda k: -txt.count(k)) if txt.count(k) > 2))
    print("\n== CÂU GẦN GIỐNG NHAU Ở HAI MỤC KHÁC NHAU")
    S = []
    for v, s in C:
        w = re.findall(r"\w+", s.lower())
        if len(w) >= 12 and v != "đầu tài liệu":
            S.append((v, s, {tuple(w[i:i + 3]) for i in range(len(w) - 2)}))
    cap = []
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            if S[i][0] == S[j][0]:
                continue
            g = len(S[i][2] & S[j][2])
            if g and g / min(len(S[i][2]), len(S[j][2])) >= 0.4:
                cap.append((g / min(len(S[i][2]), len(S[j][2])), S[i], S[j]))
    cap.sort(key=lambda x: -x[0])
    print(f"    {len(cap)} cặp")
    for p, x, y in cap[:12]:
        print(f"    {p:.0%} [{x[0][:35]}] {x[1][:80]}…\n         [{y[0][:35]}] {y[1][:80]}…")


if __name__ == "__main__":
    main()
