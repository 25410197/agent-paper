# Tổng hợp đọc hiểu bảo vệ đồ án ChiliEdgeNet (IE501)

Tài liệu này đối chiếu từ bản nộp Đồ án IE501 (`25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx`), bản thảo bài báo trong `build_conference`, các notebook trong `notebooks`, mã nguồn trong `NopBai_SourceCode` và dữ liệu gốc trong `05_SoLieu`.

## 1. Tổng quan đề tài và bản đồ thư mục

Đề tài là "Xây dựng web nhận diện và phân loại bệnh lý cho cây ớt" (tên tiếng Anh: *Developing a web application for chili plant disease detection and classification*), thuộc học phần Đồ án tốt nghiệp (IE501) tại Trường Đại học Công nghệ Thông tin, ĐHQG TP.HCM, do ThS. Đỗ Minh Tiến hướng dẫn.

| Sinh viên | MSSV | Phần phụ trách chính |
|---|---|---|
| Tô Minh Hải | 25410197 | Dữ liệu ChiliEdge-DS, kiến trúc ChiliEdgeNet, huấn luyện, thực nghiệm, XAI, đối chiếu Gemini |
| Nguyễn Hoài Tiến | 25410316 | Phân tích thiết kế hệ thống (UML/DFD), ứng dụng web (FastAPI, Next.js), demo webcam, đóng gói Docker, đo độ trễ, khảo sát nén mô hình |

Bốn thư mục chính phục vụ đồ án và bài báo:

1. `_DUNG_TRONG_BAI/`: bản đồng bộ ngày 21/11/2026 và cập nhật ngày 06/12/2026 để nộp bài. `1_ban_nop/` chứa bản Word và PDF của Đồ án IE501. `2_paper_latex/` chứa bài báo tiếng Anh theo mẫu Elsevier `elsarticle` gửi *Pattern Recognition*. `3_hinh_goc/` chứa ảnh và tệp `.drawio` của Hình 3.1 đến 6.11. `4_so_lieu_do_an/` chứa dữ liệu gốc và bảng tra `BANG_SO_LIEU.md`. `5_ma_nguon/` là bản sao của `NopBai_SourceCode/`. `6_tai_lieu_ho_tro/` chứa `BangKiemTra_TaiLieuThamKhao.xlsx` kiểm tra 44 tài liệu tham khảo.
2. `build_conference/`: bản thảo bài báo khoa học song ngữ (`en/`, `vn/`), các tệp LaTeX (`latex/`, `latex_overleaf_v14/`) và 6 bài mẫu Elsevier trong `en/template/`. So với bài báo, Đồ án IE501 có thêm Chương 1 (Cơ sở lý thuyết), Mục 4.8 (Khảo sát nén mô hình: pruning, INT8, FP16) và Chương 6 (Ứng dụng web, 4 sơ đồ thiết kế, demo webcam).
3. `notebooks/`: nơi lưu các notebook huấn luyện và thử nghiệm. Ba notebook chính là `C14_1_Train.ipynb` (huấn luyện S1 và S2), `C14_2_Eval_XAI.ipynb` (đánh giá nhiễu, XAI, đo độ trễ) và `C14_3_Ablation_Compress.ipynb` (ablation, McNemar, pruning, quantization). Thư mục còn có `cstest/cutsweep_report.md` (quét điểm cắt từ 11 đến 15), `RTR_Lite_MobileNet_Experiment.ipynb` (baseline nền tảng, output đã xóa) và các bản thử nghiệm cũ (`chili.ipynb`, `RTR_LiteFormer_C14.ipynb`, `RTR_LiteFormer_Tiny.ipynb`).
4. `NopBai_SourceCode/`: gói mã nguồn nộp kèm đồ án đã xóa rác (`.venv`, `node_modules`, `.env` chứa key thật), gồm `01_Model_DeXuat/`, `02_Demo_Camera/`, `03_WebApp/`, `04_XAI_Gemini/` và `05_SoLieu/`.

Trong `01_Model_DeXuat/model đề xuất/`, `cay-ot-1.ipynb` có nhánh ghép few-shot và `cay-ot-3.ipynb` từng nạp `c14_s2_seed123.pth` (đạt 99,20% trên ảnh sạch). Mọi số liệu chính thức trong đồ án và bài báo đều lấy từ bộ `C14_1..3` ở seed 42 (`c14_s2_seed42.pth`, đạt 98,93% trên ảnh sạch).

## 2. Bài toán và bộ dữ liệu ChiliEdge-DS

Đề tài phân loại ảnh lá và quả ớt thành 5 lớp bệnh/trạng thái, hướng tới mô hình đủ nhẹ để suy luận ngoại tuyến trên CPU khi dùng ở vùng trồng trọt thiếu Internet.

Tô Minh Hải tự chụp ảnh thực địa tại Củ Chi, TP.HCM bằng camera điện thoại trên phông nền trắng có kiểm soát (không ghi lại model máy). Ảnh gốc khoảng 12.000×9.000 pixel được cắt về 300×300 pixel, rồi resize về 224×224 pixel khi vào mô hình. Tập 2.461 ảnh được chia một lần cố định theo tỷ lệ xấp xỉ 65:20:15 và giữ nguyên cho mọi thí nghiệm:

| Lớp | Biểu hiện gán nhãn | Train | Val | Test | Tổng |
|---|---|---:|---:|---:|---:|
| `anthracnose` (thán thư) | Vết hoại tử sẫm màu trên bề mặt quả | 264 | 81 | 62 | 407 |
| `healthy` (khỏe) | Không có triệu chứng quan sát rõ | 334 | 102 | 78 | 514 |
| `leaf_curl` (xoăn lá) | Lá bị cong hoặc xoăn | 328 | 104 | 82 | 514 |
| `leaf_spot` (đốm lá) | Đốm tổn thương rời rạc trên bề mặt lá | 326 | 101 | 76 | 503 |
| `yellow_leaf` (vàng lá) | Lá úa vàng trên diện rộng | 345 | 103 | 75 | 523 |
| **Tổng** | | **1.597** | **491** | **373** | **2.461** |

Bốn quy ước của bộ dữ liệu:
- Nhãn gán thủ công theo hình thái quan sát bằng mắt (phenotype-based), không xét nghiệm vi sinh.
- Tỷ lệ lớp lớn nhất trên lớp nhỏ nhất là 523/407 = 1,29 trên toàn bộ dữ liệu (345/264 = 1,31 trên tập train theo log notebook). Vì gần cân bằng, đồ án không dùng class weighting cho cross-entropy và báo cáo thêm macro-F1 để 5 lớp có trọng số ngang nhau.
- Ảnh chụp trên nền trắng để tách rõ triệu chứng lá và quả, nên độ chính xác cao trong miền chưa bảo đảm hiệu năng trên nền ruộng phức tạp. Khoảng cách này được kiểm tra qua stress test (Mục 4.4) và tập Bangladesh (Mục 4.6).
- Bản đồ án tiếng Việt dẫn nguồn Google Drive của tác giả (tài liệu [13]), còn bài báo tiếng Anh dẫn tập Kaggle `tminhhi/ot-21-06/versions/2` ở trạng thái license "Unknown" để giữ quyền ảnh gốc.

## 3. Kiến trúc ChiliEdgeNet và lý do thiết kế

ChiliEdgeNet kế thừa từ RTR_Lite_MobileNet (Duhan et al., 2025). Mô hình gốc ghép MobileNetV2 với Triplet Attention và `RES_Block` (ECA + SENet). ChiliEdgeNet giữ phần đầu của MobileNetV2, bỏ hai khối chú ý phụ của bài gốc và gắn một khối Tiny Transformer ở cuối.

### Luồng xử lý tensor trong mã nguồn (`model.py`)

Từ ảnh đầu vào `(B, 3, 224, 224)`, dữ liệu đi qua bốn chặng:

1. Backbone cắt ngắn (`first_conv` + `backbone`) từ `MobileNetV2` tiền huấn luyện `IMAGENET1K_V1`, giữ `features[0]` đến `features[13]` (tức `features[0:14]`), xuất tensor `(B, 96, 14, 14)`.
2. Chặng chiếu kênh (`reduce` + `emb_drop`) gồm `Conv2d(96, 128, kernel_size=1, bias=False)`, `BatchNorm2d(128)`, `GELU` và `Dropout(0.1)`, sau đó làm phẳng thành 196 token `(B, 196, 128)`.
3. Khối Tiny Transformer (`TinyLLMBlock`, depth = 1) dùng cấu trúc pre-norm với hai nhánh residual. Nhánh chú ý tính `x = x + attn(RMSNorm(x), rope)` qua Grouped-Query Attention (4 query head `nh=4`, 2 key/value head `nkv=2`, `hd=32`, `2D-RoPE` trục với `base=100.0`, không dùng bias cho `q, k, v, o`). Nhánh MLP tính `x = x + mlp(RMSNorm(x))` với tỷ lệ mở rộng `2.0` (`128 -> 256 -> 128`), `GELU` và `Dropout(0.1)`.
4. Đầu ra phân loại (`norm` + pooling + `fc`) chuẩn hóa bằng `RMSNorm(128)`, lấy trung bình theo 196 token (`mean(dim=1)`), qua `Dropout(0.2)` và `Linear(128, 5)`.

Tổng số tham số là 671.173 (khoảng 2,7 MB ở FP32; tệp `.pth` trên đĩa 2,838 MB), giảm khoảng 35,0% so với bản phục dựng năm lớp của RTR_Lite_MobileNet (1.032.568 tham số).

### Vì sao chọn cắt tại `features[0:14]`

Kết quả quét điểm cắt trong `notebooks/cstest/cutsweep_report.md` (thử từ điểm cắt 11 đến 15 qua 3 seed 1, 2, 42 trên phiên bản cũ còn Triplet Attention và `RES_Block`, 671.732 tham số ở `cut = 14`) cho thấy sự khác biệt rõ giữa hai độ phân giải lưới. Trước `features[14]` (cut 11 đến 14), lưới đặc trưng giữ kích thước 14×14 (196 token). Qua `features[14]` (cut 15), stride tăng lên 32 làm lưới thu về 7×7 (49 token), số kênh tăng lên 160 và tổng tham số lên 835.188.

Ở lưới 7×7, tích chập đã gom ngữ cảnh gần toàn ảnh vào mỗi ô nên khối Transformer phía sau chỉ thêm +0,32 pp (`p = 0,147`). Điểm cắt 14 giữ lưới 14×14 (giúp Attention Rollout có độ phân giải gấp 4 lần lưới 7×7), đạt accuracy cao nhất trong dải giữ lưới 14×14 (98,93%, gần mức 98,96% của cut 15 nhưng nhẹ hơn khoảng 163 nghìn tham số) và giữ tổng tham số dưới 700 nghìn.

### Ba kỹ thuật tiết kiệm tham số vay từ LLM

ChiliEdgeNet là mô hình thị giác thuần túy, không có text encoder hay tokenizer, chỉ áp dụng ba kỹ thuật từ LLM vào khối Transformer:

| Kỹ thuật | Cơ chế thay thế | Tham số tiết kiệm | Lưu ý khi trình bày |
|---|---|---:|---|
| 2D-RoPE (axial) | Quay từng cặp thành phần của Q, K theo tọa độ hàng `y` (nửa đầu) và cột `x` (nửa sau) trên lưới 14×14; thay bảng positional embedding học được | 25.088 (`196 × 128`) | Lưu buffer `rcy, rsy, rcx, rsx` (`persistent=False`), không cần tham số học |
| Grouped-Query Attention (GQA) | 4 query head chia sẻ 2 cặp key/value head (`groups = 2`); thay MHA chuẩn 4 cặp K/V | 16.384 | Trong `model.py`, K và V được `repeat_interleave` trước khi nhân `q @ k^T`, nên lợi ích đã kiểm chứng là giảm tham số chiếu, không suy ra tăng tốc suy luận |
| RMSNorm | Chuẩn hóa theo căn trung bình bình phương, bỏ bước trừ trung bình và bỏ bias; thay 3 lớp LayerNorm chiều 128 | 384 (`3 × 128`) | |
| **Tổng cộng** | | **41.856** (~6,2% của ChiliEdgeNet) | |

### Lý do bỏ Triplet Attention và `RES_Block`

RTR_Lite_MobileNet đặt Triplet Attention (Z-pool + conv 7×7 trên 3 cặp chiều) và `RES_Block` (`ModifiedSENet` + `ECA`) ngay sau `first_conv`. Thử nghiệm thêm lại kiểu 2×2 ở Mục 4.3 (seed 42) cho thấy không cấu hình nào thêm hai khối này đạt cao hơn bản bỏ cả hai. Triplet Attention kéo accuracy sạch từ 98,93% xuống 98,12% (hoặc 97,59% khi đi cùng `RES_Block`). Vì vậy ChiliEdgeNet bỏ cả hai khối.

## 4. Thực nghiệm, số liệu chuẩn và cách diễn giải

Mọi thí nghiệm ở Chương 4 chạy trên Kaggle (GPU NVIDIA Tesla T4) với cấu hình cố định: ảnh 224×224, `batch_size=32`, 30 epoch, Cross-Entropy với `label_smoothing=0.05`, optimizer Adam (`1e-4` cho backbone, `1e-3` cho lớp mới), warmup tuyến tính 10% (3 epoch đầu) rồi cosine decay về 0, seed 42. Luôn nạp checkpoint có val tốt nhất để chấm trên 373 ảnh test không tăng cường.

### So sánh với 17 baseline từ 15 công trình (Bảng 4.3)

Trên ChiliEdge-DS, ChiliEdgeNet đạt 97,86% ở kịch bản baseline (không augmentation) và 98,93% ở kịch bản augmented (macro-F1 = 0,9897, khoảng Wilson 95% là `[97,28%; 99,58%]`). Ở kịch bản augmented, mô hình chỉ đoán nhầm 4/373 ảnh: 1 ảnh `leaf_spot` thành `healthy` và 3 ảnh `yellow_leaf` thành `leaf_curl`.

| Mô hình | Acc Baseline (%) | Acc Augmented (%) | F1-macro (Aug) | Tham số | Ghi chú |
|---|---:|---:|---:|---:|---|
| ChiliEdgeNet (đề xuất) | 97,86 | 98,93 | 0,9897 | 671.173 | Wilson 95%: [97,28%; 99,58%] |
| RTR_Lite_MobileNet [7] | 97,32 | 98,12 | 0,9821 | 1.032.568 | Chênh −0,80 pp (3 ảnh), Wilson [96,18%; 99,09%] |
| GrapeLeafNet [22] | 91,15 | 97,59 | 0,9769 | 5.308.035 | Nặng gấp ~7,9 lần |
| PMVT-XS [23] | 82,31 | 96,25 | 0,9644 | 2.367.515 | |
| ResNet-50 [27] | 95,98 | 95,71 | 0,9586 | 23.597.957 | |
| ULEN [37] | 93,03 | 85,52 | 0,8603 | 28.069 | Nhẹ nhất nhưng tụt accuracy khi augment |
| ViT [4] | 72,39 | 73,99 | 0,7472 | 50.013.061 | Nặng nhất, thiếu thiên kiến cục bộ |

Khi đọc Bảng 4.3 cần nhớ 4 kiến trúc có đầu ra khác bài toán gốc (đã tổng hợp ở Bảng 4.2): PDLC-ViT bỏ nhánh segmentation, LDI-NET thay bộ giải mã đa nhãn, InceptionV3 + SVM thêm StandardScaler và PCA 95%, Meta-Ensemble chỉnh đầu ra 5 lớp và patch embedding. Hai lựa chọn RTR_Lite_MobileNet làm baseline chính và InceptionV3 + SVM làm đại diện cho Sujatha et al. (2025) được chọn sau khi xem kết quả test, nên đồ án xem đây là phân tích khám phá chứ không xếp hạng thống kê tuyệt đối.

### Đối chứng bổ sung 5 seed (`[42, 1, 2, 3, 4]`) với RTR_Lite_MobileNet

Để kiểm tra độ ổn định ngoài lần chạy seed 42, nhóm đã chạy bổ sung 5 seed `[42, 1, 2, 3, 4]` cho hai mô hình trên cùng bộ ChiliEdge-DS (`chili_multiseed_summary.csv` và `orig_multiseed_summary.csv`, độ lệch chuẩn tính với `ddof = 1`):

| Kịch bản | Mô hình | Tham số | Accuracy (`mean ± std`, min–max) | Macro-F1 (`mean ± std`) | Chênh lệch ghép cặp (`Chili − RTR`) |
|---|---|---:|---|---|---|
| S1 (Baseline) | ChiliEdgeNet | 671.173 | 98,93 ± 0,19% (98,66–99,20%) | 0,9897 ± 0,0018 | +0,59 ± 0,29 pp (`t = 4,491`, `p = 0,0109`; cao hơn cả 5/5 seed) |
| S1 (Baseline) | RTR_Lite_MobileNet | 1.032.568 | 98,34 ± 0,22% (98,12–98,66%) | 0,9839 ± 0,0020 | |
| S2 (Augmented) | ChiliEdgeNet | 671.173 | 98,93 ± 0,33% (98,39–99,20%) | 0,9896 ± 0,0033 | +0,16 ± 0,56 pp (`t = 0,647`, `p = 0,5529`) |
| S2 (Augmented) | RTR_Lite_MobileNet | 1.032.568 | 98,77 ± 0,45% (98,39–99,46%) | 0,9882 ± 0,0043 | |

Kết quả 5 seed cho thấy ChiliEdgeNet giữ accuracy trung bình ở mức 98,93% với độ lệch chuẩn thấp hơn RTR_Lite_MobileNet ở cả hai kịch bản, đồng thời giảm 35% số tham số.

### Ablation cấp khối, stress test và ablation kỹ thuật LLM

Mọi biến thể đều huấn luyện lại từ đầu ở seed 42 và kiểm định ghép cặp từng ảnh bằng McNemar exact binomial test, hiệu chỉnh nhiều giả thuyết theo Holm-Bonferroni (`pHolm < 0,05`).

Kết quả chính theo từng nhóm:
- Ablation trên ảnh sạch (Bảng 4.4 đến 4.6): tắt kết nối tắt (`skip connection`) của `InvertedResidual` trong MobileNetV2 làm accuracy giảm từ 98,93% xuống 96,51% (`Delta = +2,41 pp`, `b/c = 10/1`, `p = 0,0117`, `pHolm = 0,0234`). Ở mức tối 0,4 (`c14_ablation_mcnemar.csv`), biến thể tắt skip connection cũng kém hơn 2,95 pp (`b/c = 1/12`, `p = 0,0034`). Ngược lại, bỏ Tiny Transformer (555.845 tham số) đạt 99,20% trên ảnh sạch, hơn bản đầy đủ 1 ảnh (`b/c = 0/1`, `pHolm = 1,0000`). Ba biến thể thêm Triplet Attention + `RES_Block` (671.732 tham số, 97,59%), chỉ Triplet (671.473 tham số, 98,12%) và chỉ `RES_Block` (671.432 tham số, 98,93%) đều cho tương phản loại bỏ không có ý nghĩa (`pHolm = 0,375` đến `0,625`).
- Stress test Tiny Transformer (Bảng 4.7): đo trên 373 ảnh test dưới 8 điều kiện (Gaussian blur `cv2.GaussianBlur`, `sigmaX=0` ở kernel 3, 5, 7, 9; giảm sáng nhân 0,8; 0,6; 0,4; 0,2). Trên ảnh sạch và suy giảm nhẹ (kernel 3; sáng ×0,8 và ×0,6), hai mô hình ngang nhau. Từ kernel 5 đến 9, bản có Transformer nhỉnh hơn dần (+1,07 pp ở kernel 5; +2,14 pp ở kernel 7; +2,95 pp ở kernel 9, từ 89,28% lên 92,23%), nhưng từng mức chưa đạt ngưỡng sau hiệu chỉnh Holm cho 8 phép thử (`pHolm = 0,5610` ở kernel 9). Riêng ở mức tối nặng nhất (sáng ×0,2), ChiliEdgeNet đạt 97,05% so với 93,30% của bản bỏ Transformer (+3,75 pp, giảm lỗi từ 25 xuống 11 ảnh, `b/c = 16/2`, `pHolm = 0,0105`). Đây là phép so sánh duy nhất giữ ý nghĩa sau hiệu chỉnh Holm, với chi phí 115.328 tham số.
- Ablation từng kỹ thuật LLM (Bảng 4.8 và `c14_tech_mcnemar.csv`): thay 2D-RoPE bằng `learned_pe` (696.261 tham số, +25.088) hoặc thay GQA bằng `mha` (687.557 tham số, +16.384) đều đạt 98,93% và khớp 100% dự đoán đúng/sai trên ảnh sạch (`b/c = 0/0`, `p = 1,0`). Thay RMSNorm bằng `layernorm` (671.557 tham số, +384) đạt 98,39% (kém 2 ảnh, `p = 0,5`). Riêng dưới nhiễu `blur2` (kernel 7) trong file `c14_tech_mcnemar.csv`, `layernorm` đạt 94,37% so với 91,69% của ChiliEdgeNet ở lần chạy seed 42 (`b/c = 2/12`, `p = 0,0129`).

### Đánh giá liên bộ dữ liệu (cross-dataset) và thích nghi few-shot (Bảng 4.9 và 4.10)

Để đo khoảng cách miền ảnh ruộng thật, đồ án dùng bộ dữ liệu Bangladesh (Nirob et al., 2025, Mendeley Data CC BY 4.0, 1.856 ảnh thuộc 6 nhãn). Bốn lớp khớp trực tiếp được giữ lại (`Healthy Leaf -> healthy`, `Curl Virus -> leaf_curl`, `Cercospora Leaf Spot -> leaf_spot`, `Nutrition Deficiency -> yellow_leaf`), loại `Bacterial Spot` (156 ảnh) và `White spot` (195 ảnh). Vì nguồn không có `anthracnose`, không có ground-truth cho lớp này nhưng dự đoán nhầm sang `anthracnose` vẫn bị tính sai.

Tổng 1.505 ảnh của 4 lớp được tách bằng kiểm tra mã băm SHA-256 (giao bằng 0) thành 42 ảnh support (8 `healthy`, 9 `leaf_curl`, 16 `leaf_spot`, 9 `yellow_leaf`, ghép vào tập train ChiliEdge-DS để tạo checkpoint thích nghi riêng ở seed 42; val/test của ChiliEdge-DS giữ nguyên) và 1.463 ảnh query sạch.

| Cấu hình | Accuracy | Precision-macro | Recall-macro | F1-macro | Số ảnh đúng |
|---|---:|---:|---:|---:|---:|
| Checkpoint gốc (không few-shot) | 30,96% | 0,4337 | 0,2843 | 0,1766 | 453/1.463 |
| Checkpoint sau few-shot | 89,75% | 0,8837 | 0,8683 | 0,8744 | 1.313/1.463 |
| Chênh lệch | +58,78 pp | +0,4500 | +0,5840 | +0,6978 | +860 |

Ở checkpoint gốc, mô hình dồn gần hết dự đoán về `leaf_curl` (recall 1,0000, precision 0,3013) và mất hẳn `yellow_leaf` (recall 0,0000). Sau khi thêm 42 ảnh support, F1 từng lớp tăng lên: `healthy` 0,9168, `leaf_curl` 0,9619, `leaf_spot` 0,7557 và `yellow_leaf` 0,8633. Kiểm định McNemar ghi nhận 870 ảnh chuyển từ sai sang đúng và 10 ảnh ngược lại (`p = 1,83 × 10^-242`).

### Độ trễ và khảo sát mở rộng về nén mô hình (Bảng 4.11 đến 4.13)

Trên Kaggle (PyTorch FP32, batch size 1, 10 vòng warmup và 50 vòng đo), ChiliEdgeNet đạt 20,24 ms/ảnh (49,41 ảnh/giây) trên CPU Intel Xeon 2,00 GHz (4 lõi logic), và trên GPU Tesla T4 đạt 5,46 ms/ảnh (batch 1) hoặc 0,82 ms/ảnh (batch 32).

Mục 4.8 khảo sát nén từ checkpoint gốc (671.173 tham số, 2,838 MB trên đĩa):
- Cắt tỉa không cấu trúc toàn cục (L1 magnitude pruning + fine-tune): độ thưa 20% (540.370 tham số khác 0) đạt 98,66%; độ thưa 40% (409.567 tham số khác 0) giữ nguyên 98,93% và F1 0,9897; độ thưa 60% (278.763 tham số khác 0) giảm xuống 97,05% (-1,88 pp). Dung lượng tệp `.pth` vẫn là 2,838 MB vì PyTorch lưu tensor đặc chứa cả số 0.
- Lượng tử hóa động INT8 (chỉ tác động các lớp `nn.Linear`): giảm tệp xuống 2,494 MB (-12%), giữ 98,93% accuracy nhưng chậm hơn nhẹ trên CPU x86 (22,13 ms so với 21,37 ms trong phiên đo của Bảng 4.13) do chi phí đổi kiểu động vượt lợi ích của mạng nhỏ.
- FP16: giảm tệp xuống 1,462 MB (-48,5%), nhưng chỉ chạy trên GPU trong môi trường PyTorch này và độ trễ GPU (6,27 ms) nhỉnh hơn FP32 (5,23 ms). Vì thế FP32 vẫn thực dụng nhất trên CPU x86 hiện tại cho tới khi đo trên phần cứng biên chuyên dụng (ARM NEON, NPU).

### Bốn lưu ý đối chiếu số liệu từ `BANG_SO_LIEU.md`

1. Bảng 4.13 khớp dung lượng, độ thưa, accuracy và F1 với `c14_compression_summary.csv`; hai cột độ trễ lấy từ phiên đo riêng (trong bảng là 21,37 ms / 5,23 ms cho FP32, trong CSV là 20,76 ms / 5,28 ms; riêng Cắt tỉa 40% CPU khớp 20,91 ms).
2. Bảng 5.1 dùng tệp `full_test_progress__gemini-3.1-flash-lite.jsonl` gồm 374 dòng vì ảnh `IMG_20260207_164930.jpg` nằm ở cả thư mục `leaf_curl` và `yellow_leaf`. Bỏ dòng thừa thuộc `leaf_curl` sẽ ra đúng 373 ảnh: Gemini đúng 293/373 = 78,55%, trung vị 2.123 ms. Không dùng tệp `full_test_summary...json` cũ (370 ảnh, 78,38%).
3. Thư mục `results/final/` cũ (bản 671.432 tham số) không dùng cho bảng nào trong đồ án.
4. Trong Bảng 4.3, 16 baseline còn tệp `*_results_summary.xlsx` đối chiếu; riêng `RTR_Lite_MobileNet_Experiment.ipynb` đã bị xóa output nên 4 số (97,32 / 98,12 / 0,9821 / 1.032.568) chỉ còn lưu trong văn bản bài viết.

## 5. Diễn giải mô hình (XAI) và đối chiếu Gemini

Chương 5 kiểm tra checkpoint gốc (không dùng checkpoint thích nghi few-shot) qua hai kênh độc lập.

### Ba phương pháp XAI thuộc ba nhóm cơ chế khác nhau

Đồ án bỏ Grad-CAM khỏi pipeline chính thức và chọn ba kỹ thuật dùng giả định khác nhau để tránh cùng sai theo một kiểu:
1. Occlusion Sensitivity (nhiễu loạn hộp đen): che từng ô 32×32 pixel với `strides=(3, 16, 16)` và `baselines=0` để đo mức sụt xác suất lớp đích.
2. Gradient SHAP / Expected Gradients (gradient tiên đề): lấy kỳ vọng gradient qua 20 mẫu (`stdevs=0.1`) giữa tensor đầu vào và hai baseline hằng 0 và 1 trong không gian chuẩn hóa.
3. Attention Rollout (đọc nội tại Transformer): gắn `forward_pre_hook` vào lớp `attn` của `TinyLLMBlock`, lấy trung bình attention qua 4 head, cộng ma trận đơn vị `I`, chuẩn hóa hàng rồi nhân dồn. Vì mô hình dùng `mean pooling` qua 196 token và không có token `CLS`, hàm lấy trung bình theo cột `R.mean(0).reshape(14, 14)` rồi nội suy bilinear lên 224×224.

Khảo sát thực hiện trên 5 ảnh đại diện (1 ảnh mỗi lớp). Vùng phản hồi cao giao với lá, quả và vết bệnh, nhưng chưa có ground-truth mask nên đây mới là quan sát định tính, chưa khẳng định mô hình loại trừ hết phông nền.

### Đối chiếu zero-shot với Gemini 3.1 Flash Lite (`04_XAI_Gemini/`)

Thí nghiệm chạy ngày 08/07/2026 trên 373 ảnh test qua model ID `gemini-3.1-flash-lite` (cấu hình mặc định, nghỉ 5 giây giữa hai request, retry tối đa 3 lần khi gặp 429, fallback regex nếu lỗi JSON). Cả 373 lượt gọi đều trả nhãn hợp lệ.

ChiliEdgeNet đạt 98,93% (369/373) với độ trễ 20,24 ms trên CPU cục bộ; Gemini đạt 78,55% (293/373) với trung vị thời gian khứ hồi API 2.123 ms (chênh khoảng 105 lần). Ba ảnh `yellow_leaf` mà ChiliEdgeNet đoán nhầm sang `leaf_curl` đều được Gemini đoán đúng `yellow_leaf`. Phép đo 105 lần phản ánh khác biệt giữa suy luận cục bộ và gọi API đám mây (gồm mạng, hàng đợi, batching), và mức chênh accuracy là đối chiếu giữa bộ phân loại chuyên biệt có giám sát với mô hình tổng quát zero-shot.

## 6. Triển khai ứng dụng web, đóng gói Docker và demo camera

Chương 6 cùng `NopBai_SourceCode/02_Demo_Camera/` và `03_WebApp/` đưa mô hình vào ứng dụng web và demo camera chạy được, dùng chung thư mục `model/` (`model.py` và `best_model.pth`).

### Ứng dụng web (`03_WebApp/`)

Backend FastAPI (`backend/server.py`, cổng 8000) nạp checkpoint FP32 một lần lúc khởi động và mở 4 endpoint `/health`, `/info`, `/predict`, `/chat`. Ngoài nhãn và xác suất 5 lớp, `/predict` tính `margin = top1 - top2` và gắn 2 cờ cảnh báo theo ngưỡng kinh nghiệm (chưa hiệu chuẩn xác suất): `uncertain` bật khi `margin < 0.15` hoặc `top_p < 0.60`, `ood` bật khi `top_p < 0.45`.

Ba bản đồ XAI và bản đồ đồng thuận nằm trong `backend/xai.py`, gồm Attention Rollout, Gradient SHAP, Occlusion Sensitivity và `consensus_map()`. Độ đồng thuận `agreement` (0 đến 100%) là trung bình hệ số tương quan Pearson từng cặp bản đồ đã chuẩn hóa. Hàm `describe_focus_region()` quy tâm trọng số về lưới 3×3 (như `"trung tâm ảnh"`, `"phía trên-trái của ảnh"`) và đo độ tập trung theo tỷ trọng top 10% pixel cao nhất (`>0.5` là cao, `>0.3` là trung bình, còn lại là thấp).

Khối kiểm tra độ bền (`backend/corrupt.py`) nhận `blur`, `dark`, `noise` qua `/predict` và áp nhiễu sau khi resize về 224×224. Trên giao diện (`frontend/app/page.tsx`), khi kéo thanh trượt, Next.js dùng debounce 350 ms và gửi `/predict` với `rollout=false&shap=false&occ=false&explain=false` để tránh tính lại XAI gây giật.

Trong `backend/llm_explain.py`, Gemini không nhìn thấy ảnh. Backend chỉ gửi văn bản (nhãn dự đoán, xác suất xếp hạng, mô tả vùng từ `describe_focus_region()`) để viết đoạn giải thích 150 đến 250 chữ tiếng Việt và trả lời `/chat` (lưu lịch sử ở trình duyệt, ghép tối đa 6 tin nhắn gần nhất nên không cần cơ sở dữ liệu). Khi thiếu `GEMINI_API_KEY`, phần chẩn đoán và XAI vẫn chạy ngoại tuyến.

Hệ thống đóng gói bằng `docker-compose.yml` gồm 2 service: `backend` (dùng PyTorch CPU và đóng gói thẳng `model/best_model.pth` vào image để chạy được trên Cloud Run hay Hugging Face Spaces) và `frontend` (Next.js 14 + React 18 + TypeScript + Tailwind + Recharts, đọc `NEXT_PUBLIC_API_URL` lúc build). `backend/app_gradio.py` cung cấp thêm giao diện Gradio trên cổng 7860.

Mục 6.2 gồm 4 sơ đồ vẽ bằng draw.io bám theo mã nguồn: Use case, Sequence cho `/predict` và `/chat`, DFD mức 1 (2 thực thể ngoài, 6 tiến trình, 2 kho dữ liệu `D1`/`D2` tách rõ phần ảnh xử lý cục bộ và phần text gửi ra Gemini) và Activity diagram. Đồ án không vẽ Class diagram vì backend viết theo các mô-đun hàm.

### Chương trình demo camera laptop (`02_Demo_Camera/realtime_webcam_demo.py`)

Chương trình mở webcam bằng `cv2.CAP_DSHOW` (ổn định hơn trên Windows), vẽ khung ROI ở giữa màn hình (cạnh bằng 1/3 chiều rộng và chiều cao khung hình) và warmup 5 lượt. Mô hình chỉ dự đoán khi người dùng bấm phím `SPACE`, để nhãn không nhảy loạn theo rung tay hoặc ánh sáng và khớp chính xác với nhãn thật gán bằng phím `1` đến `5`.

Phiên đo ngày 03/08/2026 trên CPU Intel Core i7-13650HX (checkpoint `c14_s2_seed44.pth`, 62 lượt bấm phím cách) đo thời gian tiền xử lý + suy luận + softmax (chưa tính đọc frame camera, cắt ROI, đổi BGR sang RGB, vẽ overlay và ghi CSV). Kết quả: trung bình 32,18 ms, trung vị 29,70 ms, bách phân vị 95 là 46,49 ms, nhỏ nhất 17,33 ms, lớn nhất 122,76 ms (ở lượt đầu tiên). Log `session_20260803_100648_summary.md` có ghi accuracy 56,45% (độ tin cậy trung bình 67,47%), nhưng số này bị bỏ khỏi Bảng 4.11 và 6.1 vì 56/62 lượt rơi vào một lớp `yellow_leaf` (5 `healthy`, 1 `leaf_spot`, 0 `anthracnose`, 0 `leaf_curl`) từ nhiều frame lặp của cùng một lá.

## 7. Bộ câu hỏi phản biện thường gặp và hướng trả lời

### Câu 1: Tại sao toàn bộ thí nghiệm chính và ablation chỉ chạy 1 seed (seed 42) mà không báo cáo trung bình và độ lệch chuẩn qua nhiều seed?
Trong báo cáo nộp, các bảng 17 baseline và ablation chạy cố định ở seed 42 do giới hạn tài nguyên khi phải huấn luyện lại nhiều kiến trúc và biến thể, đi kèm kiểm định McNemar có hiệu chỉnh Holm trên 373 ảnh test. Để kiểm chứng thêm độ ổn định khi bảo vệ, nhóm đã chạy đối chứng 5 seed `[42, 1, 2, 3, 4]` giữa ChiliEdgeNet và mô hình nền tảng RTR_Lite_MobileNet: ở kịch bản S1 ChiliEdgeNet đạt 98,93 ± 0,19% (cao hơn mức 98,34 ± 0,22% của RTR_Lite_MobileNet trên cả 5/5 seed, `p = 0,0109`), còn ở kịch bản S2 ChiliEdgeNet đạt 98,93 ± 0,33% so với 98,77 ± 0,45% (`p = 0,5529`). Với phần ablation, việc mở rộng chạy đa seed vẫn được giữ ở mục 1 của Hướng phát triển (Chương 7).

### Câu 2: Chênh lệch với RTR_Lite_MobileNet [7] chỉ là 0,80 pp (3 ảnh trên 373 ảnh) và khoảng Wilson chồng lấn, vậy có đủ kết luận ChiliEdgeNet chính xác hơn không?
Không. Mức +0,80 pp chỉ là xu hướng ở seed 42 vì hai khoảng Wilson 95% (`[97,28%; 99,58%]` và `[96,18%; 99,09%]`) chồng lấn nhau, và RTR_Lite_MobileNet được chọn làm baseline chính sau khi đã thấy kết quả test. Đóng góp chắc chắn về kiến trúc là giảm khoảng 35% số tham số (671.173 so với 1.032.568), con số này không phụ thuộc nhiễu tập test.

### Câu 3: Trên ảnh sạch, biến thể bỏ Tiny Transformer đạt 99,20% (hơn bản đề xuất 1 ảnh). Vậy thêm khối Tiny Transformer để làm gì?
Trên 373 ảnh sạch, độ chính xác đã gần bão hòa nên chênh 1 ảnh là nhiễu ngẫu nhiên (`pHolm = 1,0`). Vai trò của Tiny Transformer thể hiện khi ảnh suy giảm nặng: ở mức giảm sáng ×0,2, bản đầy đủ đạt 97,05% so với 93,30% của bản bỏ Transformer (+3,75 pp, giảm lỗi từ 25 xuống 11 ảnh, `pHolm = 0,0105`). Khối Transformer học tương tác toàn cục trên lưới 14×14 nên giữ thông tin phân bố rộng trên lá khi chi tiết cục bộ bị tối làm mờ.

### Câu 4: Tại sao chọn điểm cắt backbone ở `features[0:14]` thay vì cắt sớm hơn (11) hay muộn hơn (15)?
Theo `cutsweep_report.md`, qua `features[14]` (cut 15) lưới giảm xuống 7×7 (49 token) và tham số tăng lên 835 nghìn. Ở lưới 7×7, tích chập đã gom thông tin gần toàn ảnh nên Transformer ít tạo khác biệt (`p = 0,147`) và bản đồ Attention Rollout bị thô đi 4 lần. Trong nhóm giữ lưới 14×14 (cut 11 đến 14), cut 14 đạt accuracy cao nhất (98,93%, gần mức 98,96% của cut 15 nhưng ít hơn khoảng 163 nghìn tham số) và giữ tổng tham số ở 671.173.

### Câu 5: Đưa 2D-RoPE, GQA và RMSNorm vào mô hình ảnh nhưng ablation không làm tăng accuracy, vậy có thừa không?
Ba kỹ thuật này dùng để giảm tham số khối Transformer mà giữ nguyên accuracy, với mục tiêu tiết kiệm tham số thay vì tăng accuracy. Bảng 4.8 chứng minh 2D-RoPE, GQA và RMSNorm tiết kiệm tổng cộng 41.856 tham số (~6,2% mô hình) so với learned PE, MHA và LayerNorm; trên ảnh sạch learned PE và MHA cho tập dự đoán đúng/sai trùng khớp 100% (`b/c = 0/0`). Hai điểm cần thừa nhận: bản thay đồng thời cả ba kỹ thuật chưa chạy riêng, và dưới nhiễu `blur2` biến thể LayerNorm đạt cao hơn ở lần chạy seed 42 (`p = 0,0129`).

### Câu 6: Tại sao bỏ Triplet Attention và `RES_Block` khỏi kiến trúc nền tảng RTR_Lite_MobileNet?
Thiết kế thử lại 2×2 ở Bảng 4.4 và 4.6 (cùng seed 42) cho thấy giữ Triplet Attention làm giảm accuracy sạch từ 98,93% xuống 98,12% (hoặc 97,59% khi ghép với `RES_Block`), còn riêng `RES_Block` chỉ đạt ngang 98,93%. Không phép tương phản nào có ý nghĩa sau hiệu chỉnh Holm, nên bỏ cả hai để bớt phức tạp.

### Câu 7: Bộ dữ liệu chụp trên phông trắng có quá dễ không? Checkpoint gốc chỉ đạt 30,96% trên tập Bangladesh.
Đề tài đã chủ động đo khoảng cách miền này ở Mục 4.6. Nền trắng giúp thu thập sạch nhưng làm mô hình dồn dự đoán về `leaf_curl` khi gặp ảnh đồng ruộng ở Bangladesh. Tuy vậy, Bảng 4.10 cho thấy chỉ cần thêm 42 ảnh support từ miền đích (không trùng SHA-256 với 1.463 ảnh query), độ chính xác tăng từ 30,96% lên 89,75% (+58,78 pp, `p = 1,83 × 10^-242`).

### Câu 8: Thí nghiệm 42 ảnh support gọi là few-shot nhưng số ảnh mỗi lớp không đều (8, 9, 16, 9). Có đúng chuẩn N-way K-shot không?
Đây là thích nghi miền có giám sát bằng tập support ít mẫu (`D_adapt = D_s ∪ S_t`), không phải N-way K-shot cân bằng hay episodic meta-learning (như Prototypical Networks), như đồ án đã nêu ở Mục 2.7 và 4.6. Mô hình tối ưu cross-entropy trực tiếp và giữ nguyên tập test gốc của ChiliEdge-DS. Ngoài ra phép thử chỉ đo trên 4 lớp chung vì tập Bangladesh không có lớp `anthracnose`.

### Câu 9: Vì sao trong Mục 4.8, cắt tỉa 40% không giảm dung lượng MB và INT8 lại chậm hơn FP32 trên CPU?
Cắt tỉa không cấu trúc (global L1) chỉ gán trọng số nhỏ về `0.0` mà không đổi kích thước tensor hay dùng định dạng thưa (CSR/COO), nên tệp `.pth` vẫn nặng 2,838 MB. Với INT8 động, PyTorch chỉ lượng tử hóa các lớp `nn.Linear`, còn các lớp `Conv2d` của MobileNetV2 vẫn chạy FP32; với mạng 671 nghìn tham số, chi phí đổi kiểu qua lại trên CPU x86 làm độ trễ nhích từ 21,37 ms lên 22,13 ms. Muốn giảm dung lượng và tăng tốc thực tế cần cắt tỉa có cấu trúc hoặc chạy trên phần cứng có nhân INT8 (ARM NEON, NPU).

### Câu 10: Tại sao XAI không dùng Grad-CAM, không có chỉ số định lượng và Attention Rollout tính thế nào khi thiếu token `CLS`?
Pipeline chính thức dùng ba phương pháp đại diện cho ba cơ chế độc lập (Occlusion, Gradient SHAP, Attention Rollout) thay cho Grad-CAM. Vì ChiliEdge-DS không có nhãn vùng (bounding box hay segmentation mask), Mục 5.1 chỉ khảo sát định tính trên 5 ảnh; riêng `04_XAI_Gemini/` có tính thêm IoU/Containment với box do Gemini sinh trên 373 ảnh để tham khảo. Do mô hình dùng `mean pooling` thay cho token `CLS`, Attention Rollout cộng ma trận đơn vị `I`, chuẩn hóa hàng và lấy trung bình theo cột qua cả 196 token để tạo lưới 14×14.

### Câu 11: So sánh với Gemini 3.1 Flash Lite có công bằng không? Trên Web App, Gemini có xem được ảnh lá ớt không?
Đây là đối chiếu tham khảo ở Mục 5.2, vì ChiliEdgeNet huấn luyện có giám sát đúng 5 lớp trên ChiliEdge-DS, còn Gemini chạy zero-shot qua API đám mây (2.123 ms gồm cả mạng và hàng đợi). Trên Web App, Gemini không nhận ảnh; backend chỉ gửi văn bản gồm nhãn, xác suất và mô tả vùng XAI để viết giải thích và trả lời `/chat`. Khi tắt hoặc thiếu API key, phần chẩn đoán và XAI vẫn chạy cục bộ bình thường.

### Câu 12: Vì sao có chương trình demo camera riêng nhưng bỏ độ chính xác 56,45% khỏi bảng tổng hợp?
Demo camera (`realtime_webcam_demo.py`) dùng phím `SPACE` để đo độ trễ tiền xử lý + suy luận trên CPU laptop (trung vị 29,70 ms qua 62 lượt trên Intel Core i7-13650HX). Con số 56,45% trong log ngày 03/08/2026 không đại diện cho chất lượng mô hình vì 56/62 lượt chụp lặp cùng một lớp `yellow_leaf` với ánh sáng và góc máy thay đổi tự do. Đồ án chỉ dùng phiên này làm bằng chứng sơ bộ về độ trễ tích hợp trên CPU tiêu dùng.

## 8. Checklist kỹ thuật trước giờ bảo vệ

1. Mở sẵn bản PDF nộp `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.pdf`, thư mục `3_hinh_goc/` (Hình 3.3 kiến trúc, Hình 4.1 ma trận nhầm lẫn, Hình 4.2 stress test, Hình 4.3 và 4.4 cross-dataset, Hình 6.1 đến 6.6 sơ đồ hệ thống) và `BANG_SO_LIEU.md`.
2. Chuẩn bị demo Web App (`03_WebApp/`): tạo `backend/.env` từ `backend/.env.example` và điền `GEMINI_API_KEY` nếu muốn bật giải thích và chat (thiếu key thì chẩn đoán và XAI vẫn chạy bình thường). Chạy `docker compose up --build` trong `03_WebApp/`, mở `http://localhost:3000` và kiểm tra `http://localhost:8000/health`; hoặc chạy trực tiếp `uvicorn server:app --port 8000` trong `backend/` và `npm run dev` trong `frontend/`. Kiểm tra sẵn 5 ảnh mẫu trong `frontend/public/samples/`.
3. Chuẩn bị demo webcam (`02_Demo_Camera/`): chạy `python realtime_webcam_demo.py` với checkpoint `c14_s2_seed44.pth`. Chú ý biến `WEBAPP_ROOT` trong file này đang trỏ `os.path.join(os.path.dirname(HERE), "webapp")` trong khi thư mục nộp tên `03_WebApp`, nên khi chạy trực tiếp từ `NopBai_SourceCode/` cần sửa `"webapp"` thành `"03_WebApp"` hoặc sao chép `model/` đúng vị trí.
4. Ghi nhớ 3 cụm số liệu hay bị hỏi chéo:
   - Tham số: `671.173` tổng tham số (giảm 35% so với `1.032.568` của RTR_Lite_MobileNet; 3 kỹ thuật LLM tiết kiệm `41.856` tham số).
   - Độ chính xác test ChiliEdge-DS (373 ảnh, seed 42): `98,93%` (Aug) và `97,86%` (Baseline), F1-macro `0,9897`, Wilson 95% `[97,28%; 99,58%]`.
   - Độ trễ: `20,24 ms` trên CPU Kaggle Xeon (suy luận thuần), `29,70 ms` trung vị trên CPU laptop i7-13650HX (tiền xử lý + suy luận) và `2.123 ms` trung vị round-trip API Gemini.

## 9. Cơ sở lý thuyết thống kê và cách tính trên số liệu đồ án

Trên tập test 373 ảnh, mỗi ảnh ứng với 0,268 điểm phần trăm, nên chênh lệch 1 đến 3 ảnh có thể là nhiễu ngẫu nhiên của lần chia dữ liệu. Chương 4 dùng ba công cụ thống kê để kiểm tra sự khác biệt thật.

### Khoảng tin cậy Wilson 95%

Khoảng Wald chuẩn (`p̂ ± z√(p̂(1 - p̂)/n)`) dễ méo và có thể vượt quá 100% khi `p̂` sát 0 hoặc 1 (mức 98% đến 99% trong đồ án). Khoảng Wilson giữ hai biên nằm gọn trong `[0, 1]` và chính xác hơn ở cỡ mẫu vừa:

```text
[center - half, center + half]
center = (p̂ + z² / (2n)) / (1 + z² / n)
half   = (z / (1 + z² / n)) × √(p̂(1 - p̂)/n + z² / (4n²))
```

Với độ tin cậy 95% (`z = 1,96`) và `n = 373`:
- ChiliEdgeNet S2 đạt `369/373 = 98,93%`, khoảng Wilson 95% là `[97,28%; 99,58%]`.
- RTR_Lite_MobileNet [7] đạt `366/373 = 98,12%`, khoảng Wilson 95% là `[96,18%; 99,09%]`.

Hai khoảng chồng lấn phần lớn, nên mức chênh +0,80 pp (3 ảnh) chỉ là xu hướng ở seed 42, chưa đủ kết luận hơn về độ chính xác.

### Kiểm định McNemar ghép cặp (exact binomial test)

Khi hai mô hình A và B chấm trên cùng tập ảnh, hai ô đồng thuận (`a`: cả hai đúng; `d`: cả hai sai) không phân biệt được mô hình nào hơn. Chỉ hai ô bất đồng mang thông tin: `b` (A đúng, B sai) và `c` (A sai, B đúng). Khi `b + c` nhỏ, phép xấp xỉ chi bình phương dễ sai lệch, nên đồ án dùng kiểm định nhị thức chính xác hai phía (`scipy.stats.binomtest`) trên `b` thành công trong `b + c` phép thử với xác suất kỳ vọng `0,5`.

Hai ví dụ tính trên số liệu đồ án:
1. Bảng 4.5 (tắt skip connection của MobileNetV2 trên ảnh sạch): mô hình đầy đủ đúng 10 ảnh mà biến thể tắt skip connection sai (`b = 10`), ngược lại 1 ảnh (`c = 1`), tổng bất đồng `n = 11`. Xác suất hai phía bằng `2 × (C(11,0) + C(11,1)) / 2^11 = 2 × (1 + 11) / 2048 = 24 / 2048 = 0,0117`.
2. Bảng 4.10 (cross-dataset trên 1.463 ảnh query): `b = 870` ảnh chuyển từ sai sang đúng sau few-shot và `c = 10` ảnh ngược lại, cho `p = 1,83 × 10^-242`.

### Hiệu chỉnh Holm (Holm-Bonferroni step-down)

Khi chạy liên tiếp `m` phép kiểm định McNemar trên cùng dữ liệu, xác suất gặp ít nhất một dương tính giả (`p < 0,05` do ngẫu nhiên) tăng theo `m`. Hiệu chỉnh Bonferroni chia đều `α/m` thường quá bảo thủ. Phương pháp Holm giữ kiểm soát sai lầm loại I toàn họ nhưng bớt bảo thủ hơn qua 3 bước:

1. Sắp xếp `m` giá trị `p` thô tăng dần: `p_(1) <= p_(2) <= ... <= p_(m)`.
2. Tính `p_Holm` tại hạng `k` (`1` đến `m`) theo quy tắc không giảm: `p_Holm(k) = min(1, max(p_Holm(k-1), (m - k + 1) × p_(k)))`, với `p_Holm(0) = 0`.
3. Bác bỏ giả thuyết không khi `p_Holm(k) < 0,05`. Từ hạng `k` đầu tiên không đạt ngưỡng trở đi, mọi hạng sau đều không có ý nghĩa.

Áp dụng trên hai bảng kết quả:
- Bảng 4.5 (`m = 2` phép cắt trên ảnh sạch): phép tắt skip connection có `p_(1) = 0,0117` nên `p_Holm = 2 × 0,0117 = 0,0234 < 0,05` (đạt ý nghĩa); phép bỏ Tiny Transformer có `p_(2) = 1,0000` nên `p_Holm = 1 × 1,0000 = 1,0000`.
- Bảng 4.7 (`m = 8` điều kiện stress test): xếp `p` tăng dần gồm `dark_x020` (`0,001312`), `blur_k09` (`0,080143`), `blur_k07` (`0,133801`), `blur_k05` (`0,289063`), `dark_x080` (`0,5000`), `dark_x040` (`0,6250`), `blur_k03` (`1,0000`), `dark_x060` (`1,0000`). Nhân lần lượt cho 8, 7, 6, 5... ta được `dark_x020` có `p_Holm = 8 × 0,001312 = 0,0105 < 0,05` (duy nhất đạt ý nghĩa), `blur_k09` có `p_Holm = 7 × 0,080143 = 0,5610`, `blur_k07` có `p_Holm = 6 × 0,133801 = 0,8028`, các mức còn lại bằng `1,0000`.

## 10. Giải phẫu chi tiết kiến trúc ChiliEdgeNet và vị trí gắn 3 kỹ thuật XAI trong mã nguồn

### Giải phẫu từng tầng và vị trí cắt MobileNetV2 (`model.py`)

Kiến trúc trong `03_WebApp/model/model.py` khớp từng tầng với bảng `torchinfo` lưu trong `CrossDataset_Local.ipynb` (đầu vào `[1, 3, 224, 224]`, tổng `212,40 M` phép nhân cộng, `2,68 MB` trọng số FP32):

| Thành phần trong `ChiliEdgeNet` | Nguồn / cấu tạo | Kích thước đầu ra | Số tham số | Vai trò trong kiến trúc |
|---|---|---|---:|---|
| `first_conv` | `MobileNetV2.features[0]` (`Conv2dNormActivation`) | `[1, 32, 112, 112]` | 928 | Trích đặc trưng cấp thấp, giảm kích thước không gian 2 lần. Trong RTR_Lite_MobileNet [7], đây là vị trí gắn Triplet Attention + `RES_Block`; ChiliEdgeNet bỏ cả hai |
| `backbone` | `MobileNetV2.features[1:14]` (13 khối `InvertedResidual`) | `[1, 96, 14, 14]` | 541.600 | Gồm `features[1]` (16 kênh, 112×112), `features[2..3]` (24 kênh, 56×56), `features[4..6]` (32 kênh, 28×28), `features[7..10]` (64 kênh, 14×14) và `features[11..13]` (96 kênh, 14×14) |
| Phần bị cắt bỏ | `MobileNetV2.features[14:19]` | Không dùng | 0 | `features[14]` có stride 2 làm lưới giảm xuống 7×7 và tăng kênh lên 160→320→1280; cắt trước tầng này để giữ lưới 14×14 |
| `reduce` + `emb_drop` | `Conv2d(96, 128, 1, bias=False)` + `BN` + `GELU` + `flatten(2).transpose(1,2)` + `Dropout(0.1)` | `[1, 196, 128]` | 12.544 | Chiếu 96 kênh về embedding 128 chiều và trải lưới 14×14 thành chuỗi 196 token ảnh |
| `encoder[0]` (`TinyLLMBlock`) | `RMSNorm` + `GQA(4Q, 2KV, 2D-RoPE)` + residual; `RMSNorm` + `MLP(128→256→128)` + residual | `[1, 196, 128]` | 115.328 | Đặt ngay sau `emb_drop` để mô hình hóa quan hệ toàn cục giữa mọi cặp trong 196 vị trí không gian |
| `norm` + `mean` + `drop` | `RMSNorm(128)` + `mean(dim=1)` + `Dropout(0.2)` | `[1, 128]` | 128 | Gom 196 token thành 1 vector đại diện duy nhất (không dùng token `CLS`) |
| `fc` | `Linear(128, 5)` | `[1, 5]` | 645 | Xuất logit 5 lớp bệnh/trạng thái |
| **Tổng cộng** | | | **671.173** | `928 + 541.600 + 12.544 + 115.328 + 128 + 645 = 671.173` |

Chi tiết 115.328 tham số bên trong `TinyLLMBlock` (`encoder[0]`):
1. Hai lớp `RMSNorm(128)` (`n1`, `n2`): `128 + 128 = 256` tham số (không bias).
2. `GroupedQueryAttention` (`49.152` tham số): `q` (`Linear(128, 128, bias=False)` = `16.384`), `k` (`Linear(128, 64, bias=False)` = `8.192`), `v` (`Linear(128, 64, bias=False)` = `8.192`), `o` (`Linear(128, 128, bias=False)` = `16.384`). Khi forward, `q` và `k` được xoay theo `2D-RoPE` trục (`base = 100.0`, lưu trong buffer `rcy, rsy, rcx, rsx`), rồi `k` và `v` được `repeat_interleave(2, dim=1)` từ 2 lên 4 head trước khi nhân `q @ k^T`.
3. Mạng `MLP` (`65.920` tham số): `Linear(128, 256)` (`128 × 256 + 256 = 33.024`) + `GELU` + `Dropout(0.1)` + `Linear(256, 128)` (`256 × 128 + 128 = 32.896`) + `Dropout(0.1)`.

### Vị trí gắn và cơ chế hoạt động của 3 biện pháp XAI (`xai.py`, `C14_2_Eval_XAI.ipynb`, `xai_boxutils.py`)

Cả ba kỹ thuật XAI dùng chung tensor đầu vào `x` kích thước `(1, 3, 224, 224)` đã chuẩn hóa ImageNet, nhưng đọc thông tin ở ba vị trí khác nhau của `ChiliEdgeNet`:

| Kỹ thuật XAI | Vị trí gắn vào `ChiliEdgeNet` | Kiểu lan truyền | Cơ chế tìm vùng bệnh | Bản đồ gốc |
|---|---|---|---|---|
| Attention Rollout | Gắn `register_forward_pre_hook` trực tiếp vào `model.encoder[0].attn` (`GroupedQueryAttention`) | Chỉ forward | Đọc ma trận tương tác cặp giữa 196 token ở lớp chú ý của Tiny Transformer | Lưới `14×14` nội suy bilinear lên `224×224` |
| Gradient SHAP | Bọc toàn bộ `model` từ ảnh vào `x` tới logit mục tiêu ở `model.fc` | Forward + Backward | Tính kỳ vọng gradient theo đường nối giữa ảnh thật và baseline 0/1 | Cấp pixel `224×224` |
| Occlusion Sensitivity | Bọc toàn bộ `model` như hộp đen (không hook, không gradient) | Chỉ forward nhiều lần | Che từng ô `32×32` trên ảnh `x` và đo mức sụt xác suất lớp đích | Cấp vùng `224×224` |

Cách vận hành từng hàm trong `03_WebApp/backend/xai.py`:

1. `attention_rollout(model, x, img_rgb)`: đăng ký `forward_pre_hook` trên mỗi khối `blk.attn` trong `model.encoder`. Khi `model(x)` chạy qua `encoder[0].attn`, hook đọc đầu vào `xin` `(1, 196, 128)` (đã qua `blk.n1`), tính `module.q(xin)` và `module.k(xin)`, áp `apply_rope2d`, lặp `k` từ 2 lên 4 head, tính `a = softmax((q @ k^T) * scale)` và lấy trung bình theo 4 head thành `(196, 196)`. Tiếp đó hàm cộng ma trận đơn vị `I` (nhánh residual), chuẩn hóa từng hàng và nhân dồn `R = a0 @ R`. Vì mô hình dùng `mean(dim=1)` thay vì token `CLS`, hàm lấy trung bình theo cột `R.mean(0)` để đo tổng lượng chú ý vào từng vị trí, reshape về `14×14`, chuẩn hóa `[0, 1]` và phóng lên `224×224` bằng nội suy `BILINEAR`.
2. `gradient_shap(model, x, target_idx, img_rgb)`: dùng `GradientShap(model)` của Captum với `target=target_idx` (lớp top-1 ở `model.fc`), tạo 2 baseline hằng `0` và `1`, lấy `n_samples=20` mẫu nhiễu Gaussian `stdevs=0.1` rồi lan truyền ngược gradient từ `model.fc` xuyên qua `TinyLLMBlock` và `MobileNetV2` về ảnh `x`. Cường độ đóng góp tại mỗi pixel bằng `attr.abs().sum(1)[0]` (cộng trị tuyệt đối 3 kênh RGB) và chuẩn hóa `[0, 1]`.
3. `occlusion(model, x, target_idx, img_rgb)`: dùng `Occlusion(model)` của Captum như hộp đen hoàn toàn. Hàm trượt ô che màu 0 (`baselines=0`) kích thước `(3, 32, 32)` với bước `(3, 16, 16)` qua ảnh `(1, 3, 224, 224)` (169 vị trí), chạy forward ở từng vị trí để đo mức đổi điểm ở `model.fc`, rồi cộng trị tuyệt đối qua 3 kênh màu thành bản đồ `224×224`.

Trên Web App, `consensus_map(maps, img_rgb)` tính trung bình các bản đồ đã chuẩn hóa `[0, 1]` và đo độ đồng thuận (`agreement`, 0 đến 100%) bằng trung bình tương quan Pearson từng cặp bản đồ. Hàm `describe_focus_region(cam_map)` quy tâm trọng số `(cx, cy)` về lưới 3×3 vùng (như `"trung tâm ảnh"`, `"phía trên-trái của ảnh"`) và tính tỷ trọng khối lượng trong top 10% pixel cao nhất (`> 0,5` là tập trung cao, `> 0,3` là trung bình, còn lại là thấp) để gửi sang Gemini API dưới dạng văn bản.
