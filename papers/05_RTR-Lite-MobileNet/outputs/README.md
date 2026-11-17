# ChiliEdgeNet — outputs/

Thư mục làm việc của bài báo **ChiliEdgeNet** (ICEBA 2026). Dọn & tái cấu trúc ngày 15/07/2026.

> ⚠️ **Thư mục này KHÔNG được git track** (nằm trong `.gitignore`). Xóa gì là **mất vĩnh viễn**.
> Các file trong `results/` là **bằng chứng thực nghiệm gốc** — đừng xóa, mọi con số trong bài báo truy về đây.

---

## 🚦 Đang làm gì

Đang phản hồi **9 điểm nhận xét của TS. Phùng Thị Bảo**.

| File | Vai trò |
|---|---|
| `build_conference/PhanHoi_NhanXet_Thay_TS_PhungThiBao.md` | **ĐỌC FILE NÀY TRƯỚC** — đối chiếu từng điểm + 4 phát hiện quan trọng |
| `build_conference/BaoCao_..._EN.md` / `_VN.md` | Bản thảo đang sửa (bản nộp là EN) |
| `notebooks/RTR_LiteFormer_ReviewerResponse.ipynb` | **Cần chạy trên Kaggle** — 3 step trả lời điểm 2, 4, 8b |

---

## 📁 Cấu trúc

```
outputs/
├── build_conference/      ⚠ ĐANG LÀM — bản thảo + build script Word
├── notebooks/             Notebook thực nghiệm (chạy trên Kaggle)
├── results/               ⭐ BẰNG CHỨNG THỰC NGHIỆM — không xóa
├── xai/                   ⚠ Hình + checkpoint (bài báo tham chiếu)
├── template/              ⚠ Template Word Springer
├── mathomml.py            ⚠ LaTeX→OMML, build_conference import
├── archive/               Bản cũ, giữ để tra cứu
├── docs/                  Ghi chú nội bộ
└── webapp/                App demo (đã bỏ node_modules)
```

### ⚠️ KHÔNG di chuyển 4 thứ này

`build_conference/build_conference_docx*.py` resolve tài nguyên qua `ASSET_DIR = outputs/`:

- `xai/` — bản thảo nhúng ảnh bằng đường dẫn `xai/*.png`
- `template/` — `ASSET_DIR/template/Springer_Template.docm`
- `mathomml.py` — script `import mathomml` từ `ASSET_DIR`
- `build_conference/` — chính các script đó

Di chuyển bất kỳ cái nào → **hỏng build Word**.

---

## ⭐ results/ — bằng chứng thực nghiệm

| Đường dẫn | Nội dung | Dùng ở đâu trong bài |
|---|---|---|
| `ablation_retrain/ablation_results.csv` | Ablation **huấn luyện lại từ đầu**, seed 42, 5 biến thể | **Bảng 4** (§4.3 Mức 2) |
| `multiseed_proposed/tiny_results_multiseed*.csv` | ChiliEdgeNet × 3 seed → 98,57±0,41 / 98,93±0,27 | **Bảng 2** dòng 1 |
| `multiseed_original/orig_results_multiseed*.csv` | RTR_Lite × 3 seed → 98,48±0,56 / 98,57±0,15 | **Bảng 2** dòng 2 |
| `latency/kaggle_latency_*.csv` | Latency CPU đo trên Kaggle: 26,18 / 26,82 ms | §4.1, §5.2 |
| `results_summary.xlsx` | Tổng hợp 27 cấu hình SOTA | **Bảng 2** các dòng còn lại |
| `xai/gemini_iou/ablation_knockout__s2.csv` | Ablation **knock-out** (không train lại) | **Bảng 3** (§4.3 Mức 1) |
| `xai/gemini_iou/full_test_results__*.csv` | Gemini trên 373 ảnh: 99,20% vs 78,55% | **Bảng 5**, phân bố lớp **Bảng 1** |

### 🔑 Hai file quan trọng nhất cần hiểu

**`ablation_retrain/ablation_results.csv`** — ablation huấn luyện lại cho thấy bỏ Tiny Transformer rồi train lại **không giảm accuracy** (98,93% vs 98,66% = chênh **1 ảnh**), trong khi knock-out cho −44,77 pp. Hai mức đo hai thứ khác nhau: *phụ thuộc* vs *đóng góp*. Bài báo (§4.3) nay báo cáo **cả hai**.

**`docs/info_ket_qua_3seed.md`** — ghi chú nội bộ, kết luận đúng ngay từ đầu: mức cải thiện nên quy cho *tổng thể thiết kế lại*, không phải khối Transformer; hai mô hình *ngang nhau* về accuracy, ưu thế thật là **−19% tham số**.

---

## 📓 notebooks/

| File | Mục đích |
|---|---|
| `RTR_LiteFormer_ReviewerResponse.ipynb` | **CẦN CHẠY** — STEP 1 lscpu+latency · STEP 2 block ablation ×3 seed · STEP 3 component ablation (RoPE/GQA/RMSNorm) |
| `RTR_LiteFormer_Tiny.ipynb` | Model chính (train + XAI + latency) |
| `RTR_LiteFormer_Ablation.ipynb` | Ablation retrain gốc → sinh `ablation_results.csv` |
| `RTR_Lite_MobileNet_Experiment.ipynb` | Phục dựng mô hình gốc [5] |
| `_build_*.py` | Script sinh notebook (sửa ở đây rồi chạy, đừng sửa .ipynb tay) |

**Chạy ReviewerResponse:** upload Kaggle → attach dataset `ot-21-06` → sửa `DATASET_PATH` cell 3 → GPU T4 → Run All.
Ghi kết quả tăng dần → hết session chạy lại tự bỏ qua phần đã xong. Tải về `reviewer_summary.md`.

---

## 🔧 Build file Word

```bash
cd build_conference
python build_conference_docx.py      # -> ChiliEdgeNet.docx  (EN, bản nộp)
python build_conference_docx_vn.py   # -> ChiliEdgeNet_VN.docx
```

> **Đã sửa bug SEQ field (15/07):** trước đây dùng `SEQ "Table"` (bọc nháy kép) khiến Word đánh
> **mọi** bảng thành "Table 1" và mọi hình thành "Fig. 1" khi refresh field — đúng lỗi thầy nêu ở
> điểm 9. Word yêu cầu identifier **không bọc nháy**: `SEQ Table`. Sau khi build vẫn nên mở Word →
> `Ctrl+A` → `F9` để xác nhận trước khi xuất PDF.

---

## 📦 archive/

Bản cũ, **không dùng để nộp**, giữ để tra cứu:

- `BaoCao_RTR_LiteFormer_v2*.md` — bản dài gốc, **chứa ablation 2 mức đầy đủ** (nguồn khôi phục §4.3)
- `gui_thay_2026-07-12/` — đúng những gì đã gửi thầy ngày 12/07 (bản Springer)
- `ChiliEdgeNet_EN_package/` — gói bản EN trước đó
- `build_docx.py`, `build_springer_docx*.py` — builder cũ (đường dẫn tương đối đã hỏng sau khi archive; chỉ để tham khảo)

---

## 🗑️ Đã xóa ngày 15/07 (~351 MB, không mất thông tin)

| Mục | Dung lượng | Vì sao an toàn |
|---|---|---|
| `webapp/frontend/node_modules` | 285 MB | `npm install` tái tạo (còn `package-lock.json`) |
| 3 file Springer ở root | 30 MB | **md5 trùng byte-for-byte** với `archive/gui_thay_2026-07-12/` |
| `ChiliEdgeNet_EN_package.zip` | 9 MB | 15/15 file đều có trong folder cùng tên |
| `__pycache__/` (5 chỗ) | ~0 | Python tự sinh |

Khôi phục webapp: `cd webapp/frontend && npm install`

**Trước:** 14.749 file / 432 MB → **Sau:** ~160 file / ~108 MB
