# ChiliEdgeNet — Gói build bài hội nghị (EN + VN) cho ICEBA 2026

Gói này tự chứa mọi thứ để build file Word từ nội dung Markdown, có **cả bản tiếng Anh và tiếng Việt**.
- **Bản EN** = bản NỘP hội nghị (ICEBA yêu cầu tiếng Anh).
- **Bản VN** = chỉ để REVIEW song song (nội dung/số liệu/bảng/hình tương ứng bản EN).

Copy nguyên cả folder này đi đâu cũng chạy được (đường dẫn trong script là tương đối theo vị trí file).

## Cấu trúc

```
ChiliEdgeNet_EN_package/
├── build/
│   ├── build_conference_docx.py                  ← build bản EN (chạy file này)
│   ├── BaoCao_RTR_LiteFormer_Conference_EN.md     ← NỘI DUNG EN (nguồn chân lý, sửa ở đây)
│   ├── build_conference_docx_vn.py               ← build bản VN
│   └── BaoCao_RTR_LiteFormer_Conference_VN.md     ← NỘI DUNG VN
├── assets/                                        ← ảnh cho các Hình 1–3 (dùng chung EN+VN)
│   ├── tiny_cm_s2.png
│   ├── xai_gradcam.png
│   └── xai_attn_rollout.png
├── template/
│   ├── Springer_Template.docm                    ← template Springer gốc (official)
│   └── _Springer_Template_readable.docx          ← bản .docx script thực sự đọc để lấy style
├── mathomml.py                                    ← phụ trợ (công thức LaTeX→Word); optional
├── YeuCau_Nop_Bai_ICEBA2026.md                    ← tóm tắt yêu cầu nộp bài ICEBA
└── README.md
```

## Yêu cầu môi trường

- Python 3.9+ (Windows nên có, để bước F9/xuất PDF dùng được MS Word).
- Thư viện: chỉ cần **python-docx**
  ```
  pip install python-docx
  ```
  (`mathomml.py` là optional — bản EN đã bỏ công thức hiển thị nên không bắt buộc `latex2mathml`. Nếu thiếu, script tự bỏ qua.)

## Cách build

```
cd build
python build_conference_docx.py       # bản EN  -> build/ChiliEdgeNet.docx
python build_conference_docx_vn.py    # bản VN  -> build/ChiliEdgeNet_VN.docx
```

## Bước sau khi build (BẮT BUỘC, làm trong MS Word)

1. Mở `ChiliEdgeNet.docx`.
2. Bấm **Ctrl+A** rồi **F9** để Word tính lại số Table/Figure (các field SEQ).
3. **Điền khối tác giả**: thay `Anonymous Author(s)` / `Affiliation withheld for double-blind review`
   bằng tên tác giả + đơn vị thật (chỉ khi nộp bản không ẩn danh; bản phản biện double-blind giữ ẩn danh).
4. Xuất **PDF** (Save As → PDF) để nộp qua Microsoft CMT.
5. Kiểm tra lại đúng **≤ 8 trang** sau khi lên trang thật.

> Trong `build/` có sẵn PDF tham chiếu: `ChiliEdgeNet.pdf` (EN) và `ChiliEdgeNet_VN.pdf` (VN), đều **8 trang** — dùng để đối chiếu.

## Muốn sửa nội dung

Sửa trực tiếp trong file `.md` tương ứng (`..._EN.md` hoặc `..._VN.md`) rồi chạy lại script.
KHÔNG sửa thẳng trong file .docx (chạy lại script sẽ ghi đè).
Nếu sửa số liệu/nội dung: nhớ sửa **cả hai bản EN và VN** cho khớp nhau.

## Ràng buộc ICEBA cần nhớ (chi tiết ở `YeuCau_Nop_Bai_ICEBA2026.md`)

- Template **Springer** (đã dùng), citation **IEEE** (đã dùng), hình **≥ 300 dpi**.
- Độ dài **4–8 trang** (bản này đang 8 — kịch trần; nếu thêm nội dung phải cắt chỗ khác).
- **Không đổi** margin/font/spacing của template.
- Bản phản biện **ẩn danh** (double-blind); khai báo dùng AI trong form CMT.
