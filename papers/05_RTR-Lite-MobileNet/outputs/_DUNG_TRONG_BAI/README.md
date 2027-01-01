# Các file dùng trong đồ án và paper ChiliEdgeNet

Tạo ngày 21/11/2026, đồng bộ bản Đồ án IE501 ngày 06/12/2026. Đây là **bản chép**: file gốc vẫn nằm nguyên ở chỗ cũ trong `outputs/`.
Đã kiểm tra: file Word và PDF trong `1_ban_nop/` giống hệt bản gốc trong `khoa luận/kết quả/`.

## 1_ban_nop/
Đồ án tốt nghiệp (IE501) bản nộp: `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx` và `.pdf`.
Gốc: `khoa luận/kết quả/`.

## 2_paper_latex/
Paper gửi Pattern Recognition (Elsevier, `elsarticle`): `main.tex`, `body.tex`, `refs.tex`, `figs/`
và bản PDF xem trước. Upload thẳng 4 mục này lên Overleaf là biên dịch được.
Gốc: `build_conference/en/latex/ChiliEdgeNet/`.

## 3_hinh_goc/
File gốc của từng hình trong đồ án, đặt tên theo số hình.

| Hình | Lấy từ (gốc) | Hình tương ứng trong paper |
|---|---|---|
| 3.1 | `khoa luận/đề cướng/results/so_do/Hinh3_QuyTrinhThucHien.png` (trích từ docx) | |
| 3.2 | `results/notebook_c2/c14_class_distribution.png` | |
| 3.3 | `build_conference/en/latex/ChiliEdgeNet/figs/fig1_new.png` | fig1_new |
| 4.1 | `results/notebook_c1/c14_cm_s2.png` | fig2 |
| 4.2 | vẽ lại ngày 01/01/2027 từ `4_so_lieu_do_an/stress_test/` (6 phép suy giảm nặng) | |
| 4.3 | `results/Cross check default/cross_dataset_local_cm.png` | fig7 |
| 4.4 | `results/cross check them data/cross_dataset_local_cm.png` | fig8 |
| 4.5 | `results/notebook_c3/c14_compression_summary.png` | |
| 5.1 – 5.3 | `results/notebook_c2/xai_occlusion.png`, `xai_shap.png`, `xai_attn_rollout.png` | fig4, fig5, fig6 |
| 6.1 | `khoa luận/kết quả/Hinh_7_1_Kien_truc_ung_dung.pptx`; bản PNG đã chỉnh nhãn ngày 31/12/2026, file PowerPoint chưa sửa theo | |
| 6.2 | `khoa luận/đề cướng/results/so_do/Hinh1_KienTrucTongThe.png` (trích từ docx), đã chỉnh chữ ngày 31/12/2026 | |
| 6.3 – 6.5 | `khoa luận/kết quả/so_do_drawio/` (kèm file `.drawio` để sửa); PNG Hình 6.5 đã chỉnh ngày 31/12/2026, file `.drawio` chưa sửa theo | |
| 6.6 | `khoa luận/đề cướng/results/so_do/Hinh5_SoDoHoatDong.png` (trích từ docx) | |
| 6.7 – 6.11 | `slide_assets/web1.png` … `web5_chat.png`; Hình 6.7 chụp lại từ web ngày 31/12/2026 | |

Logo trang bìa lấy từ file Word bài mẫu (`khoa luận/bài mẫu/`), không chép vào đây.

## 4_so_lieu_do_an/
Số liệu (csv/npz/jsonl) đứng sau các bảng và con số trong bài. **Xem `BANG_SO_LIEU.md` để tra bảng nào lấy từ file nào.**
- `baseline/`: kết quả của 16 baseline trong Bảng 4.3 (`*_results_summary.xlsx` và `bang_4.3_tong_hop.csv`).
- `c1_huan_luyen/`: kết quả S1/S2 (671.173 tham số, 98,93%). Gốc: `results/notebook_c1/`, tạo bởi `C14_1_Train.ipynb`.
- `c2_danh_gia_xai/`: benchmark, phân bố lớp, mức suy giảm. Gốc: `results/notebook_c2/`, tạo bởi `C14_2_Eval_XAI.ipynb`.
- `c3_ablation_nen/`: ablation, McNemar, kỹ thuật thay thế, nén/pruning. Gốc: `results/notebook_c3/`, tạo bởi `C14_3_Ablation_Compress.ipynb`.
- `stress_test/`: Hình 4.2. Gốc: `results/stress/`, tạo bởi `ChiliEdgeNet_3_Ablation_Compress.ipynb` (tên cũ `cay-ot-3.ipynb`).
- `cross_dataset/`: kết quả trước thích nghi (30,96%) và sau few-shot (89,75%), cùng manifest v2.
  Gốc: `results/Cross check default/`, `results/cross check them data/`, `results/cross_dataset_manifests_v2/`, tạo bởi `ChiliEdgeNet_4_CrossDataset_Local.ipynb` (tên cũ `CrossDataset_Local.ipynb`).

- `demo_camera/`: phiên demo camera ngày 3/8/2026 (62 lượt), nguồn của Bảng 4.11 và 6.1. Gốc: `edge_demo/logs/`.
- `danh_gia_dien_giai_gemini/`: điểm chấm 25 (+4) đoạn diễn giải của Gemini, nguồn của số liệu ở mục 6.3.
- `thu_ood/`: kết quả từng ảnh của phép thử cờ cảnh báo ảnh lạ, kèm script đo, nguồn của số liệu ở mục 6.1.2 và 7.1.
- `so_sanh_gemini/`: kết quả chạy Gemini 3.1 Flash Lite trên ảnh test, nguồn của Bảng 5.1. Gốc: `xai/gemini_iou/`.

Không chép checkpoint ablation/pruning trong `results/notebook_c3/` (40 MB), vì kết quả của chúng đã có trong csv/npz.

## 5_ma_nguon/
Bản chép của `NopBai_SourceCode/` (mô hình, demo camera, web app, XAI + Gemini, checkpoint `c14_s1/s2_seed42.pth`).
Có thêm 3 notebook trong `01_Model_DeXuat/notebooks/` (ngày 21/11/2026 cũng đã chép bổ sung vào `NopBai_SourceCode` gốc):
`C14_1_Train.ipynb`, `C14_2_Eval_XAI.ipynb`, `C14_3_Ablation_Compress.ipynb`.
File `.env` chứa API key Gemini không có trong thư mục này, chỉ có `.env.example`.

## 6_tai_lieu_ho_tro/
`BangKiemTra_TaiLieuThamKhao.xlsx`: bảng kiểm tra 46 tài liệu tham khảo.
