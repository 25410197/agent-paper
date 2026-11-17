# NOTES: Chuyển BaoCao_RTR_LiteFormer_v2.md → bài báo khoa học

> Checklist review lần cuối trước khi viết báo. Nguồn: `BaoCao_RTR_LiteFormer_v2.md`.
> Tick `[x]` từng ý khi update xong. Xếp theo mức ưu tiên: 🔴 cốt lõi → 🟡 thiếu thành phần → 🟢 trình bày.

---

## 🔴 Nhóm A — Vấn đề học thuật cốt lõi (reviewer soi nhất)

- [x] **A1. Mâu thuẫn "đóng góp chính" vs ablation.** ✅ ĐÃ CHỌN **HƯỚNG AN TOÀN** — updated 2026-07-10.
  - Vấn đề: tiêu đề + abstract + đóng góp #2 quảng bá kiến trúc lai CNN–Transformer là điểm mới, nhưng mục 6.4 chứng minh khối Transformer KHÔNG đóng góp accuracy tách khỏi nhiễu (bỏ đi còn nhỉnh hơn 1 ảnh).
  - **Hướng đã chọn (an toàn):** reframe đóng góp thật = mô hình cực nhẹ (<1M) đạt SOTA trên bộ dữ liệu ớt + quy trình đánh giá trung thực (ablation 2 mức, 8 XAI, đối chứng LLM). Transformer = "thành phần giữ mô hình gọn mà không giảm chất lượng", KHÔNG phải "chìa khóa độ chính xác".
  - **Đã sửa trong `BaoCao_RTR_LiteFormer_v2.md`:**
    1. **Tiêu đề** → "MÔ HÌNH LAI CNN–TRANSFORMER CỰC NHẸ (DƯỚI MỘT TRIỆU THAM SỐ) ... VÀ QUY TRÌNH ĐÁNH GIÁ TRUNG THỰC" (bỏ "CẢI TIẾN ... BẰNG kiến trúc lai" → bỏ hàm ý nhân quả).
    2. **Tóm tắt, câu mở đầu** → thêm 2 đóng góp cốt lõi: (i) mô hình cực nhẹ đạt SOTA, (ii) quy trình đánh giá trung thực.
    3. **Tóm tắt, bullet "Kiến trúc"** → thêm câu vai trò Transformer = giữ mô hình gọn, không phải nguồn tạo độ chính xác.
    4. **Mục 1, đóng góp #2** → nêu rõ động cơ "đặc trưng toàn cục" là giả thuyết; ablation cho thấy đóng góp riêng nằm trong nhiễu; đóng góp thực = giữ gọn <1M.
    5. **Mục 4 (cuối)** → thêm đoạn chốt: động cơ toàn cục là *giả thuyết thiết kế*, chưa kiểm chứng; vai trò khẳng định = giữ gọn.
  - Mục 6.1 / 8 / 9 đã trung thực sẵn từ trước → GIỮ NGUYÊN, đã nhất quán với thông điệp mới.
  - **TODO còn lại (ngoài file .md, nếu muốn chặt hơn):** rà lại Từ khóa (keywords) khi ánh xạ vào template — cân nhắc thêm "mô hình nhẹ / edge AI / đánh giá trung thực".

- [x] **A2. Kết quả single-seed → chạy multi-seed.** ✅ XONG CẢ HAI MÔ HÌNH (2026-07-11).
  - Báo cáo tự thừa nhận (dòng 187, 331). Dao động run-to-run ~0,5 pp, mà khác biệt giữa các biến thể chỉ 1–2 ảnh → nhiễu > tín hiệu. Điều này cũng làm lung lay chính con số headline **+1,08 pp** so với mô hình gốc.
  - Việc cần làm: chạy ≥ **3 seed** cho (a) mô hình đề xuất và (b) mô hình gốc, báo **mean ± std**. Nếu +1,08 pp vẫn vượt std thì luận điểm mới vững.

  - **ĐÃ LÀM (2026-07-10):** thêm sẵn 1 markdown + 1 code cell "A2 — Multi-seed robustness" vào **cuối** `RTR_LiteFormer_Tiny.ipynb`.
    - Cell code: `for seed in [42, 1, 2]` × `RUN_SCENARIOS=['S1','S2']`, dùng `set_seed()` khác nhau mỗi vòng → train lại thật, có phương sai.
    - Xuất: `tiny_results_multiseed.csv` (thô) + `tiny_results_multiseed_summary.csv` (mean ± std).
    - Dùng checkpoint riêng `tiny_ms_*.pth` → KHÔNG đè lên run seed=42 chính thức / hình / XAI.

  - **⚠️ CÁCH CHẠY ĐÚNG (dễ hiểu nhầm):**
    - KHÔNG phải "Run All rồi bấm lại cell cuối 3 lần" (cuDNN deterministic + cùng seed 42 → 3 lần ra SỐ Y HỆT, std=0, vô nghĩa).
    - ĐÚNG: Run All như bình thường → tới cell A2 ở cuối chạy **ĐÚNG 1 LẦN**; vòng lặp bên trong tự train 3 seed × 2 kịch bản = 6 lần train 40 epoch.
    - Hết giờ GPU: sửa `RUN_SCENARIOS = ['S2']` (chỉ kịch bản augmented headline) → còn 3 lần train.

  - **CHUẨN BỊ TINH THẦN:** mean nhiều khả năng thấp hơn 99,20% chút (~98,8–99,0% ± vài phần mười) — bình thường, report `mean ± std` trung thực hơn số đơn lẻ may mắn.

  - **✅ ĐÃ CÓ KẾT QUẢ MÔ HÌNH ĐỀ XUẤT (2026-07-11)** — `outputs/a2/tiny_results_multiseed_summary.csv` (3 seed: 42,1,2):
    | Kịch bản | Accuracy | F1-macro | Recall-macro |
    |---|---|---|---|
    | S1 Baseline | 98,57% ± 0,41 | 0,9859 ± 0,0040 | 0,9859 ± 0,0040 |
    | S2 Augmented (headline) | **98,93% ± 0,27** | 0,9896 ± 0,0025 | 0,9896 ± 0,0027 |
    - Từng seed S2: 42→98,93% · 1→98,66% · 2→99,20%. Con số **99,20%** trong báo cáo là **lần chạy tốt nhất** (đỉnh dải), nay đóng vai "best run + checkpoint dùng cho XAI/Gemini".
    - **ĐÃ CHỌN (user):** mean±std làm số chính. **ĐÃ ÁP vào `BaoCao_RTR_LiteFormer_v2.md`:** Tóm tắt (Độ chính xác), Bảng 1 (2 dòng đề xuất + đoạn "Cách đọc Bảng 1"), mục 6.1 (đoạn +0,8pp & đoạn baseline-vs-aug), Bảng 2 (dòng 1 + caption), nhận xét 6.2, ablation 6.4 (2 chỗ), Thảo luận mục 8, Kết luận mục 9. Các mục 7/8 (XAI, Gemini, latency) GIỮ 99,20% vì là checkpoint thực đo.

  - **✅ ĐÃ CÓ KẾT QUẢ MÔ HÌNH GỐC (2026-07-11)** — `outputs/a2_origin/orig_results_multiseed_summary.csv` (3 seed: 42,1,2):
    | Kịch bản | Mô hình GỐC | Mô hình ĐỀ XUẤT | Chênh |
    |---|---|---|---|
    | S1 Baseline | 98,48% ± 0,56 | 98,57% ± 0,41 | +0,09 |
    | S2 Augmented | 98,57% ± 0,15 | **98,93% ± 0,27** | **+0,36** |
    - **Phân tích theo cặp (cùng seed):** đề xuất > gốc ở CẢ 3 seed (+0,27 / +0,27 / +0,54 pp). Paired t: **p≈0,03 một phía, ≈0,06 hai phía** → **mức ý nghĩa biên, hai dải chồng lấn**.
    - ⚠️ Con số gốc cũ 98,12% (Bảng 2 / combined_results) là **một lần chạy dưới trung bình**; TB thật của gốc = 98,57%. → Khoảng cách thật **+0,36 pp** (không phải +0,8 hay +1,08).
    - **KẾT LUẬN KHUNG (khớp hướng an toàn A1):** độ chính xác **tương đương, đề xuất nhỉnh hơn nhất quán nhưng nhỏ**; ưu thế CHẮC CHẮN = **−19% tham số** (835k vs 1.033k). Đây là thông điệp chính, không còn dựa vào "+1,08pp".
    - **ĐÃ ÁP vào báo cáo:** Bảng 1 (cả 2 mô hình → mean±std + ghi chú nối số 98,12 vs 98,57), Tóm tắt, 6.1 (đoạn so sánh + paired t), 6.4 ablation, mục 8, mục 9. Bảng 2 giữ nguyên xếp hạng một-lần-chạy (gốc 98,12 / đề xuất 98,93 mean). Mọi "≈ +0,8 pp" → "+0,36 pp".

  - **TODO còn (tùy chọn, nếu reviewer đòi ý nghĩa thống kê mạnh hơn):**
    - [ ] Chạy thêm 2 seed (→ 5 seed mỗi mô hình) để paired t chặt hơn (hiện p hai phía ≈0,06, sát ngưỡng). Không bắt buộc — khung "tương đương + nhẹ hơn 19%" đã vững mà không cần p<0,05.
    - [x] ~~Cập nhật Bảng 1 + Tóm tắt sang mean ± std (cả hai mô hình).~~ ĐÃ XONG.

- [x] **A3. Caveat cho Bảng 2 (27 cấu hình).** ✅ ĐÃ SỬA (2026-07-10).
  - Các con số là kết quả nhóm TỰ PHỤC DỰNG trên bộ dữ liệu ớt, KHÔNG phải số gốc của 15 bài báo.
  - **Đã làm:** thêm đoạn "**Lưu ý quan trọng về cách đọc Bảng 2**" ngay TRƯỚC bảng (mục 6.2, `BaoCao_RTR_LiteFormer_v2.md`): nêu rõ (i) đây là kết quả tái lập, không phải số gốc; (ii) cùng quy trình/ngân sách chung, không tinh chỉnh riêng → mạng lớn (ResNet-50/ViT/VGG19) có thể chưa tối ưu; (iii) bảng là "so sánh công bằng cùng điều kiện tái lập", không phải xếp hạng năng lực tuyệt đối; các nhận xét "vượt X/Y/Z" đọc trong đúng phạm vi này.

- [x] **A4. Baseline và Augmented trùng khít 99,20%.** ✅ ĐÃ SỬA (2026-07-10).
  - **Đã làm:** thêm câu ở mục 6.1: cả hai kịch bản cùng đúng **370/373** (sai 3 ảnh) → acc như nhau; khác nhau ở *chỗ* 3 ảnh sai rơi lớp nào → F1/recall lệch nhẹ (0,9923 vs 0,9922). Nêu rõ "không phải lỗi sao chép".
  - ✅ **ĐÃ RÀ (2026-07-11):** sau khi A2 đổi sang mean±std, câu này đã viết lại ở mục 6.1: qua 3 seed augmented (98,93%) nhỉnh hơn baseline (98,57%) ~0,36pp (trong khoảng nhiễu); riêng "cùng 99,20% / 370/373" nay gắn với **lần chạy tốt nhất (checkpoint được phân tích)**, không còn là phát biểu về trung bình.

---

## 🟡 Nhóm B — Thành phần còn thiếu của một bài báo

- [x] **B1. Thêm mục Related Work.** ✅ (2026-07-11) Đã chèn "## Các nghiên cứu liên quan (Related Work)" ngay sau Mục 1, chia 4 hướng (CNN nhẹ / ViT / lai CNN-Transformer / so sánh diện rộng) + đoạn "Khoảng trống & định vị đóng góp". Trích đủ 15 bài [01]–[15]. ⚠️ Chưa đánh số cứng (để không phá cross-ref "mục 6.4/7.10..."); đánh số khi map template → gộp vào **C1**.
- [x] **B2. Thống kê đầy đủ dataset.** ✅ (2026-07-11) User cấp số liệu → đã thêm **bảng phân bố 5 lớp × {train/val/test} + tổng** vào Mục 2. Train 1.597 · Val 491 · Test 373 = **2.461** (≈65/20/15). Mất cân bằng train 345/264 = 1,31 < 1,5. **(2026-07-11 bổ sung acquisition:** ảnh chụp nền trắng, gốc ~12000×9000 → resize 300×300 khi đóng gói dataset → pipeline resize tiếp 224×224.**)**
- [x] **B3. Bảng hyperparameter tổng hợp.** ✅ (2026-07-11) Thêm "### 5.2" — bảng 2 cột (gốc vs đề xuất): framework, img, batch, epoch, optimizer, LR, scheduler, label smoothing, weight decay, loss, backbone cut, khối Transformer (embed/depth/heads/kv/GQA/RoPE/RMSNorm), dropout, params, seed, cudnn, số seed.
- [x] **B4. Môi trường thực nghiệm.** ✅ (2026-07-11) Đoạn trong "### 5.2": Kaggle Notebook, 2× Tesla T4 16GB, PyTorch + torchvision/torchinfo/captum/grad-cam/lime/sklearn, num_workers=4 pin_memory, **train 1 GPU** (DataParallel không tương thích Triplet permute), 2 GPU chỉ dùng đo latency. ⚠️ Phiên bản PyTorch/CUDA để placeholder "điền khi template yêu cầu" (tránh bịa) — user điền nếu cần.
- [x] **B5. Precision (macro).** ✅ (2026-07-11) User chạy lại multiseed Tiny → có precision từng seed. Đã đưa **precision mean±std của mô hình đề xuất vào text dưới Bảng 1**: baseline **0,9863 ± 0,0036**, augmented **0,9896 ± 0,0022** (gần trùng recall/F1). Vì P≈R≈F1 (bộ cân bằng) → KHÔNG tách cột riêng để tránh trùng lặp (đã ghi rõ lý do trong báo cáo). Cả 2 cell multiseed đã log `precision` cho tương lai. *(Nếu thật sự muốn cột Precision cho CẢ 2 mô hình: cần precision mô hình gốc → chạy lại multiseed gốc, không đáng vì P≈R≈F1.)*

---

## 🟢 Nhóm C — Trình bày & nhất quán (dễ sửa)

- [x] **C1. Đánh số hình + bảng tuần tự.** ✅ (2026-07-11) HÌNH: renumber tuần tự **Hình 1–15** (bỏ kiểu section-based 6.4/7.1a/7.10b...); chỉ 2 ref trong body (Hình 1 giữ, Hình 7.10→13). BẢNG: dồn tuần tự **Bảng 1–7** (dataset=1, hyperparam=2, kết quả=3, 27-config=4, knockout=5, retrain=6, IoU=7) — mọi ref khớp. *(Số MỤC 6.4/7.10... giữ nguyên = số section, không đụng cross-ref.)*
- [x] **C2. Đường dẫn ảnh Word-artifact.** ✅ 3 ảnh `.recover_media/media/rId17/21/24.png` → `xai/tradeoff_scatter.png`, `xai/tiny_curve_s2.png`, `xai/tiny_cm_s2.png` (đều có sẵn trên đĩa). Các hình khác vốn đã sạch.
- [x] **C3. Thống nhất tên mô hình.** ✅ Đề xuất = `RTR-LiteFormer-Tiny` (đã 100% nhất quán, 0 biến thể trần). Gốc = `RTR_Lite_MobileNet` (sửa 2 chỗ body từ V2; giữ V2 chỉ ở reference [05] = đúng tên paper; dòng 19 thêm chú "tên đầy đủ: RTR_Lite_MobileNetV2").
- [x] **C4. Danh mục tài liệu.** ✅ Body chỉ trích [01]–[15] (danh mục A); danh mục B không trích inline → bỏ trùng Duhan [1] khỏi B (đã là [05]), renumber B **[1]–[13]**, sửa chú thích [05]. *(Thống nhất format quotes/italic/DOI để lúc map template vì template quy định style.)*
- [x] **C5. Gemini (7.10–7.12).** ✅ Đã thêm **caveat "zero-shot vs fine-tune"** ngay đầu 7.10 (khung so sánh = bối cảnh triển khai, không phải head-to-head khoa học). ⏳ Phần NÉN (optional): đề xuất chuyển đoạn đối chứng chéo gemini-2.5 (cuối 7.10) + phần justify latency chi tiết xuống Phụ lục — CHỜ user quyết, chưa cắt để không mất nội dung bảo vệ đồ án.

### Ngoài checklist (user yêu cầu 2026-07-11)
- [x] **Title:** bỏ "BÁO CÁO THỰC NGHIỆM"; đổi thành "*Mô hình lai CNN–Transformer cực nhẹ (dưới một triệu tham số) cho chẩn đoán bệnh trên cây ớt*" (Option B súc tích). Có thể đổi sang bản nhấn edge/hook nếu muốn.
- [x] **Bỏ chữ "trung thực"** toàn bài (10 chỗ): nhãn "quy trình đánh giá trung thực"→"nghiêm ngặt" (×3); "được báo cáo trung thực"→"đầy đủ" (×3); "phát biểu trung thực nhất"→"chính xác nhất"; "kết luận trung thực"→"kết luận"; "Nhận xét trung thực"→"Nhận xét"; title.
- [x] **Phụ lục số liệu** (liệt kê file nội bộ) → rút thành 1 câu **Data & Code Availability** (chuẩn paper).
- [x] **Dataset acquisition** (Mục 2): thêm nền trắng, gốc 12000×9000 → resize 300×300 → pipeline 224×224.

---

## Ghi chú sửa notebook (ngoài checklist báo cáo)

- [x] **Bug cell latency `lat9001cd` (notebook Tiny).** ✅ (2026-07-11) Lỗi KHÔNG ở phần CPU — CPU/1-GPU chạy tốt (~25/6,7 ms). Lỗi ở nhánh **T4×2 DataParallel**: `RuntimeError: GET was unable to find an engine` → rồi `AcceleratorError: CUDA error: misaligned address`. **BẢN CHẤT NGHIÊM TRỌNG:** chỉ cần THỬ DataParallel một lần là **HỎNG CUDA context cả phiên** → mọi thao tác GPU sau đó (kể cả train A2) đều chết; `try/except` KHÔNG cứu được (lỗi tầng cuDNN/CUDA). Vì vậy **không thể "test trước" DP an toàn**. **Fix cuối:** bỏ hẳn nhánh DataParallel, thêm cờ `TRY_DATAPARALLEL=False` (mặc định TẮT, có cảnh báo + hướng dẫn nếu ai thật sự muốn thử → phải để cuối notebook + restart kernel). Giờ cell chỉ đo CPU + 1-GPU (batch 1 & 32), an toàn tuyệt đối, không đụng A2. Báo cáo 5.2 (dòng ~133) đã sửa: train + latency đều 1 GPU, DP không đo được; Mục 7.11 chỉ báo CPU+1GPU nên chuẩn sẵn.
  - ⚠️ **Hệ quả:** phiên chạy bị lỗi trước đó đã hỏng CUDA → user PHẢI **restart kernel + Run All lại** (mất công train lại) mới lấy được `tiny_results_multiseed_summary.csv` (bản có precision). Với cell đã fix, lần Run All này chạy trọn không crash.

## Tổng kết

| Câu hỏi | Trả lời |
|---|---|
| Nội dung đã đủ để viết báo chưa? | **Đủ** — dữ liệu, thực nghiệm, phân tích rất dày. |
| Có nộp được ngay không? | **Chưa nên** — cần xử lý Nhóm A (nhất là A1 reframe và A2 multi-seed). |
| Việc nặng nhất | Multi-seed (A2) + thống nhất thông điệp đóng góp (A1). |

**Bước tiếp theo:** khi có template Word → ánh xạ nội dung vào cấu trúc mục chuẩn (Abstract → Intro → Related Work → Method → Experiments → Results → Discussion → Conclusion), áp các chỉnh sửa A/B/C, thống nhất đánh số hình/bảng + định dạng trích dẫn theo template.
