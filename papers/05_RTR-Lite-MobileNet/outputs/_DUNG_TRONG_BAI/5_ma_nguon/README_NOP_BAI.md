# Mã nguồn nộp kèm Đồ án tốt nghiệp — ChiliEdgeNet

Đồ án: "Xây dựng web nhận diện và phân loại bệnh lý cho cây ớt"
Sinh viên: Tô Minh Hải – MSSV 25410197

Thư mục này là **bản sao** (copy) các file mã nguồn quan trọng nhất, được gom
gọn từ nhiều thư mục làm việc khác nhau trong `outputs/` để tiện đóng gói nộp
bài. File gốc không bị xoá hay di chuyển, vẫn còn nguyên ở vị trí cũ.

## Cấu trúc

- **01_Model_DeXuat/** — Code huấn luyện, đánh giá, ablation cho model đề xuất
  (RTR-Lite-MobileNet / ChiliEdgeNet): các notebook C14_1_Train,
  C14_2_Eval_XAI, C14_3_Ablation_Compress, RTR_Lite_MobileNet_Experiment,
  RTR_LiteFormer_C14/Tiny, cùng notebook tiền xử lý/crop dữ liệu
  (`build_conference_kq/`: cay-ot-1/2/3, crop_batch.py, audit_crop.py,
  CrossDataset_Local.ipynb). Thư mục `model/` chứa các checkpoint qua nhiều
  seed (seed42, seed52, seed123) dùng cho đánh giá độ ổn định/ablation.

  Ngày 31/12/2026 các notebook trong `model đề xuất/` được đổi tên:
  - `cay-ot-1.ipynb` → `ChiliEdgeNet_1_Train.ipynb`
  - `cay-ot-1_multiseed.ipynb` → `ChiliEdgeNet_1b_Train_5Seed.ipynb`
  - `cay-ot-2.ipynb` → `ChiliEdgeNet_2_Eval_XAI.ipynb`
  - `cay-ot-3.ipynb` → `ChiliEdgeNet_3_Ablation_Compress.ipynb`
  - `CrossDataset_Local.ipynb` → `ChiliEdgeNet_4_CrossDataset_Local.ipynb`

- **02_Demo_Camera/** — Demo nhận diện thời gian thực qua webcam laptop
  (`realtime_webcam_demo.py`), checkpoint dùng cho demo, log các phiên chạy
  thử (`logs/`).

- **03_WebApp/** — Web app đầy đủ: `backend/` (Flask/Python: server.py,
  xai.py, llm_explain.py, gemini_bbox.py...), `frontend/` (Next.js/TypeScript),
  `model/` (checkpoint + code load model dùng cho web).
  **Lưu ý bảo mật:** file `.env` thật (chứa API key Gemini) đã được LOẠI BỎ
  khỏi bản nộp này, chỉ giữ `.env.example` làm mẫu. Trước khi chạy lại, cần
  tự tạo file `.env` với API key riêng.

- **04_XAI_Gemini/** — Code gọi Gemini để giải thích/kiểm định XAI
  (gemini_bbox.py, analyze_full.py, run_full_test.py...), kèm một số kết quả
  mẫu (CSV/JSON/PNG) làm minh chứng.

- **05_SoLieu/** — Số liệu (CSV/NPZ/JSONL) đứng sau các bảng trong đồ án:
  huấn luyện, đánh giá + XAI, ablation + nén, stress test, cross-dataset/few-shot,
  phiên demo camera (Bảng 4.11, 6.1) và kết quả so sánh với Gemini (Bảng 5.1).
  Thư mục `baseline/` chứa kết quả của 16 mô hình baseline trong Bảng 4.3
  (file `results_summary.xlsx` chép từ các thư mục phục dựng `papers/01–15`).
  Xem `05_SoLieu/BANG_SO_LIEU.md` để tra bảng nào lấy số liệu từ file nào.

## Đã loại bỏ khi gom bài (không copy vào đây)

- `.venv/`, `.idea/`, `__pycache__/`, `node_modules/` — rác môi trường ảo, IDE
- File `.env` chứa API key thật (chỉ giữ `.env.example`)
- `server.log`, `_c14train_dump.txt` — log chi tiết không cần thiết
  (riêng `full_test_progress__gemini-3.1-flash-lite.jsonl` là nguồn của Bảng 5.1 nên đã được
  đưa vào `05_SoLieu/so_sanh_gemini/`)
- `cay-ot-3 copy.ipynb` — bản trùng của `cay-ot-3.ipynb`
- `best_model_OLD_tiny_cut15.pth.bak`, `tsconfig.tsbuildinfo` — file backup/build cũ
- `import cv2.docx` — file rác

## Ghi chú

Các thư mục baseline khác trong `papers/` (01_MetaEnsemble ... 15_ViT, trừ
05_RTR-Lite-MobileNet) là code phục dựng các bài báo tham khảo dùng để so
sánh, không phải đóng góp chính của đồ án nên không gộp vào đây.
