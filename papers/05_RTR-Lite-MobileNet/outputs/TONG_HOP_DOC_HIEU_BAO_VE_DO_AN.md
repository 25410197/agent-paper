# Tổng hợp đọc hiểu bảo vệ đồ án ChiliEdgeNet (IE501)

Nguồn đối chiếu gồm bản nộp Đồ án IE501 (`25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx`), bản thảo bài báo trong `build_conference`, các notebook trong `notebooks`, mã nguồn trong `NopBai_SourceCode` và dữ liệu gốc trong `05_SoLieu`.

## 1. Bức tranh tổng thể và bản đồ tài liệu, mã nguồn

Đề tài có tên tiếng Việt là **Xây dựng web nhận diện và phân loại bệnh lý cho cây ớt** (tên tiếng Anh: *Developing a web application for chili plant disease detection and classification*), thuộc học phần Đồ án tốt nghiệp (IE501), Trường Đại học Công nghệ Thông tin, ĐHQG TP.HCM, giảng viên hướng dẫn ThS. Đỗ Minh Tiến. Hai sinh viên thực hiện chia rõ phần việc như sau:

| Sinh viên | MSSV | Phần phụ trách chính |
|---|---|---|
| Tô Minh Hải | 25410197 | Dữ liệu ChiliEdge-DS, kiến trúc mô hình ChiliEdgeNet, huấn luyện, thực nghiệm, XAI và đối chiếu Gemini |
| Nguyễn Hoài Tiến | 25410316 | Phân tích thiết kế hệ thống (UML/DFD), ứng dụng web (FastAPI, Next.js), demo camera webcam, đóng gói Docker, đo độ trễ và khảo sát nén mô hình |

Bốn thư mục được giao phục vụ hai đầu ra song song nhưng khác phạm vi:

1. `_DUNG_TRONG_BAI/`: bản đồng bộ ngày 21/11/2026 và cập nhật 06/12/2026 để nộp đồ án và bài báo. Trong đó `1_ban_nop/` chứa bản Word và PDF của Đồ án IE501; `2_paper_latex/` chứa bài báo tiếng Anh theo mẫu Elsevier `elsarticle` gửi *Pattern Recognition*; `3_hinh_goc/` chứa ảnh và file `.drawio` của Hình 3.1 đến 6.11; `4_so_lieu_do_an/` chứa dữ liệu gốc và bảng tra `BANG_SO_LIEU.md`; `5_ma_nguon/` là bản sao của `NopBai_SourceCode/`; `6_tai_lieu_ho_tro/` chứa `BangKiemTra_TaiLieuThamKhao.xlsx` rà soát 44 tài liệu tham khảo.
2. `build_conference/`: bản thảo bài báo khoa học song ngữ (`en/` và `vn/`), các tệp LaTeX (`latex/`, `latex_overleaf_v14/`) và 6 bài mẫu Elsevier trong `en/template/`. So với bài báo trong `build_conference/`, Đồ án IE501 bổ sung thêm Chương 1 (Cơ sở lý thuyết), Mục 4.8 (Khảo sát mở rộng về nén mô hình: pruning, INT8, FP16) và Chương 6 (Ứng dụng web, 4 sơ đồ thiết kế, demo webcam).
3. `notebooks/`: nơi lưu các notebook huấn luyện và thử nghiệm gốc. Ba notebook chính là `C14_1_Train.ipynb` (huấn luyện S1/S2), `C14_2_Eval_XAI.ipynb` (đánh giá nhiễu, XAI, đo độ trễ) và `C14_3_Ablation_Compress.ipynb` (ablation, McNemar, pruning, quantization). Ngoài ra còn có `cstest/cutsweep_report.md` (quét điểm cắt từ 11 đến 15), `RTR_Lite_MobileNet_Experiment.ipynb` (baseline nền tảng, output đã bị xóa) và các bản thử nghiệm trước đó (`chili.ipynb`, `RTR_LiteFormer_C14.ipynb`, `RTR_LiteFormer_Tiny.ipynb`).
4. `NopBai_SourceCode/`: gói mã nguồn đã dọn sạch file rác (`.venv`, `node_modules`, `.env` chứa key thật) để nộp kèm đồ án, gồm 5 phần: `01_Model_DeXuat/`, `02_Demo_Camera/`, `03_WebApp/`, `04_XAI_Gemini/` và `05_SoLieu/`.

Lưu ý khi đối chiếu checkpoint: trong `01_Model_DeXuat/model đề xuất/` có cả `cay-ot-1.ipynb` (có nhánh ghép few-shot) và `cay-ot-3.ipynb` (từng nạp `c14_s2_seed123.pth` ra accuracy sạch 99,20%), còn hệ số liệu chính thức trong đồ án và bài báo luôn lấy từ bộ notebook `C14_1..3` chạy ở seed 42 (`c14_s2_seed42.pth`, accuracy sạch 98,93%).

## 2. Bài toán và bộ dữ liệu ChiliEdge-DS

Bài toán đặt ra là phân loại ảnh lá và quả ớt thành 5 lớp bệnh/trạng thái sao cho mô hình đủ gọn nhẹ để suy luận ngoại tuyến trên CPU, không phụ thuộc kết nối Internet khi dùng ở vùng trồng trọt.

Bộ dữ liệu ChiliEdge-DS do Tô Minh Hải trực tiếp chụp thực địa tại khu vực Củ Chi, TP.HCM bằng camera điện thoại trên phông nền trắng có kiểm soát (không lưu model thiết bị). Ảnh gốc khoảng 12.000×9.000 pixel, được cắt và lưu về 300×300 pixel rồi resize về 224×224 pixel khi đưa vào mô hình. Toàn bộ 2.461 ảnh được chia một lần cố định theo tỷ lệ xấp xỉ 65:20:15 và giữ nguyên ở mọi thí nghiệm:

| Lớp | Biểu hiện gán nhãn | Train | Val | Test | Tổng |
|---|---|---:|---:|---:|---:|
| `anthracnose` (thán thư) | Vết hoại tử sẫm màu trên bề mặt quả | 264 | 81 | 62 | 407 |
| `healthy` (khỏe) | Không có triệu chứng quan sát rõ | 334 | 102 | 78 | 514 |
| `leaf_curl` (xoăn lá) | Lá bị cong hoặc xoăn | 328 | 104 | 82 | 514 |
| `leaf_spot` (đốm lá) | Đốm tổn thương rời rạc trên bề mặt lá | 326 | 101 | 76 | 503 |
| `yellow_leaf` (vàng lá) | Lá úa vàng trên diện rộng | 345 | 103 | 75 | 523 |
| **Tổng** | | **1.597** | **491** | **373** | **2.461** |

Về quy cách dữ liệu, có bốn điểm cần nắm chắc. Nhãn được gán thủ công theo biểu hiện hình thái quan sát bằng mắt (phenotype-based), không qua xét nghiệm vi sinh trong phòng thí nghiệm. Tỷ lệ lớp lớn nhất trên lớp nhỏ nhất là 523/407 = 1,29 trên toàn bộ dữ liệu (riêng tập train là 345/264 = 1,31 như log in trong notebook; đều ở mức gần cân bằng), nên đồ án không dùng class weighting khi tính cross-entropy và báo cáo song song macro-F1 để 5 lớp có trọng số ngang nhau. Ảnh chụp trên nền trắng có kiểm soát để làm nổi bật triệu chứng, nên độ chính xác cao trong miền chưa bảo đảm hiệu năng trên ảnh nền ruộng phức tạp; khoảng cách này được kiểm tra qua stress test (Mục 4.4) và phép thử liên bộ dữ liệu Bangladesh (Mục 4.6). Về nguồn phát hành, bản đồ án tiếng Việt dẫn link Google Drive của tác giả (tài liệu [13]), còn bản báo cáo khoa học dẫn bản Kaggle `tminhhi/ot-21-06/versions/2` để ở trạng thái không gắn license mở ("Unknown") nhằm giữ quyền đối với ảnh gốc tự chụp.

## 3. Kiến trúc ChiliEdgeNet và lý do thiết kế

Kiến trúc kế thừa trực tiếp từ RTR_Lite_MobileNet (Duhan et al., 2025), vốn dùng MobileNetV2 kết hợp Triplet Attention và `RES_Block` (ECA + SENet). Trong ChiliEdgeNet, nhóm giữ lại phần đầu của MobileNetV2, bỏ hai khối chú ý phụ của bài gốc và gắn một khối Tiny Transformer ở phía sau.

### Luồng xử lý tensor trong mã nguồn (`model.py`)

Từ ảnh đầu vào `(B, 3, 224, 224)`, dữ liệu đi qua bốn chặng:

1. Backbone cắt ngắn (`first_conv` + `backbone`) lấy từ `MobileNetV2` tiền huấn luyện `IMAGENET1K_V1`, giữ `features[0]` đến `features[13]` (tức `features[0:14]`), xuất ra tensor `(B, 96, 14, 14)`.
2. Chiếu kênh và tạo token (`reduce` + `emb_drop`) gồm `Conv2d(96, 128, kernel_size=1, bias=False)`, `BatchNorm2d(128)`, `GELU` và `Dropout(0.1)`, rồi làm phẳng và chuyển vị thành 196 token dạng `(B, 196, 128)`.
3. Khối Tiny Transformer (`TinyLLMBlock`, depth = 1) dùng cấu trúc pre-norm với hai nhánh residual. Nhánh chú ý tính `x = x + attn(RMSNorm(x), rope)` qua Grouped-Query Attention (4 query head `nh=4`, 2 key/value head `nkv=2`, chiều mỗi head `hd=32`, `2D-RoPE` trục với `base=100.0`, không dùng bias ở các lớp chiếu `q, k, v, o`). Nhánh MLP tính `x = x + mlp(RMSNorm(x))` với tỷ lệ mở rộng `2.0` (`128 → 256 → 128`), `GELU` và `Dropout(0.1)`.
4. Đầu ra phân loại (`norm` + pooling + `fc`) chuẩn hóa qua `RMSNorm(128)`, lấy trung bình theo chiều 196 token (`mean(dim=1)`), đi qua `Dropout(0.2)` và lớp `Linear(128, 5)`.

Tổng số tham số của ChiliEdgeNet là 671.173 (dung lượng trọng số khoảng 2,7 MB ở FP32; tệp `.pth` trên đĩa khoảng 2,838 MB), giảm khoảng 35,0% so với bản phục dựng năm lớp của RTR_Lite_MobileNet (1.032.568 tham số).

### Vì sao chọn cắt tại `features[0:14]`

Kết quả quét điểm cắt trong `notebooks/cstest/cutsweep_report.md` (thử các điểm cắt 11 đến 15 trên 3 seed 1, 2, 42; thực hiện trên phiên bản thử nghiệm trước đó còn Triplet Attention và `RES_Block`, 671.732 tham số ở `cut = 14`) cho thấy ranh giới rõ giữa hai độ phân giải lưới. Trước `features[14]` (điểm cắt 11, 12, 13, 14), bản đồ đặc trưng giữ kích thước 14×14 (196 token). Khi đi qua `features[14]` (điểm cắt 15), stride tăng lên 32, lưới thu về 7×7 (49 token) và số kênh tăng lên 160 (tổng tham số lên 835.188). Ở lưới 7×7, tích chập đã gom ngữ cảnh trên gần toàn bộ ảnh vào mỗi ô nên khối Transformer phía sau chỉ chênh +0,32 pp (`p = 0,147`). Chọn điểm cắt 14 giữ nguyên lưới 14×14 (196 token, độ phân giải không gian cho Attention Rollout gấp 4 lần lưới 7×7), đạt độ chính xác sạch cao nhất trong dải giữ lưới 14×14 (cut 11–14, 98,93%; gần như ngang mức 98,96% của cut 15 nhưng ít hơn khoảng 163 nghìn tham số) và giữ tổng tham số dưới 700 nghìn.

### Ba kỹ thuật tiết kiệm tham số vay từ LLM

ChiliEdgeNet là mô hình thuần thị giác (không có text encoder hay tokenizer), chỉ mượn ba kỹ thuật thiết kế từ kiến trúc LLM cho khối Transformer:

| Kỹ thuật | Cơ chế thay thế | Tham số tiết kiệm | Lưu ý khi trình bày |
|---|---|---:|---|
| 2D-RoPE (axial) | Quay từng cặp thành phần của Q, K theo tọa độ hàng `y` (nửa đầu) và cột `x` (nửa sau) trên lưới 14×14; thay bảng positional embedding học được | 25.088 (`196 × 128`) | Lưu buffer `rcy, rsy, rcx, rsx` (`persistent=False`), không cần tham số học |
| Grouped-Query Attention (GQA) | 4 query head chia sẻ 2 cặp key/value head (`groups = 2`); thay MHA chuẩn 4 cặp K/V | 16.384 | Trong `model.py`, K và V được `repeat_interleave` trước khi nhân `q @ k^T`, nên lợi ích đã kiểm chứng là giảm tham số chiếu, không suy rộng thành tăng tốc suy luận |
| RMSNorm | Chuẩn hóa theo căn trung bình bình phương, bỏ bước trừ trung bình và bỏ tham số bias; thay 3 lớp LayerNorm chiều 128 | 384 (`3 × 128`) | |
| **Tổng cộng** | | **41.856** (~6,2% của ChiliEdgeNet) | |

### Lý do bỏ Triplet Attention và `RES_Block`

RTR_Lite_MobileNet đặt Triplet Attention (tính tương tác chéo 3 cặp chiều bằng Z-pool và conv 7×7) và `RES_Block` (residual nối `ModifiedSENet` + `ECA`) ngay sau `first_conv`. Kết quả thêm lại theo thiết kế 2×2 ở Mục 4.3 cho thấy trên lần chạy seed 42, không cấu hình nào thêm hai khối này đạt cao hơn mô hình bỏ cả hai; Triplet Attention thậm chí kéo accuracy sạch từ 98,93% xuống 98,12% (hoặc 97,59% khi đi cùng `RES_Block`). Vì thế ChiliEdgeNet bỏ cả hai khối để giảm độ phức tạp không cần thiết.

## 4. Thực nghiệm, số liệu chuẩn và cách diễn giải

Tất cả thí nghiệm trong Chương 4 chạy trên Kaggle (GPU NVIDIA Tesla T4) với cấu hình cố định cho ChiliEdgeNet và các biến thể ablation: ảnh vào 224×224, `batch_size=32`, 30 epoch, loss Cross-Entropy với `label_smoothing=0.05`, optimizer Adam với hai mức learning rate (`1e-4` cho backbone pretrained và `1e-3` cho các lớp mới), lịch học linear warmup 10% (3 epoch đầu) rồi cosine decay về 0, và seed 42. Luôn nạp checkpoint có kết quả validation tốt nhất để chấm trên tập test không tăng cường (373 ảnh).

### So sánh với 17 baseline từ 15 công trình (Bảng 4.3)

Trên ChiliEdge-DS, ChiliEdgeNet đạt 97,86% ở kịch bản baseline (không augmentation) và 98,93% ở kịch bản augmented (macro-F1 = 0,9897, khoảng tin cậy Wilson 95% là [97,28%; 99,58%]). Trong kịch bản augmented, mô hình chỉ dự đoán nhầm 4/373 ảnh: 1 ảnh `leaf_spot` thành `healthy` và 3 ảnh `yellow_leaf` thành `leaf_curl`.

Bảng dưới tóm tắt các mốc tiêu biểu trích từ Bảng 4.3:

| Mô hình | Acc Baseline (%) | Acc Augmented (%) | F1-macro (Aug) | Tham số | Ghi chú |
|---|---:|---:|---:|---:|---|
| ChiliEdgeNet (đề xuất) | 97,86 | 98,93 | 0,9897 | 671.173 | Wilson 95%: [97,28%; 99,58%] |
| RTR_Lite_MobileNet [7] | 97,32 | 98,12 | 0,9821 | 1.032.568 | Chênh −0,80 pp (3 ảnh), Wilson [96,18%; 99,09%] |
| GrapeLeafNet [22] | 91,15 | 97,59 | 0,9769 | 5.308.035 | Nặng gấp ~7,9 lần |
| PMVT-XS [23] | 82,31 | 96,25 | 0,9644 | 2.367.515 | |
| ResNet-50 [27] | 95,98 | 95,71 | 0,9586 | 23.597.957 | |
| ULEN [37] | 93,03 | 85,52 | 0,8603 | 28.069 | Nhẹ nhất nhưng tụt accuracy khi augment |
| ViT [4] | 72,39 | 73,99 | 0,7472 | 50.013.061 | Nặng nhất, thiếu thiên kiến cục bộ |

Khi đọc Bảng 4.3 cần lưu ý 4 kiến trúc có đầu ra khác bài toán gốc (PDLC-ViT bỏ nhánh segmentation, LDI-NET thay bộ giải mã đa nhãn, InceptionV3 + SVM thêm StandardScaler + PCA 95%, Meta-Ensemble chỉnh lại đầu ra 5 lớp và patch embedding), đã tổng hợp ở Bảng 4.2. Hai lựa chọn RTR_Lite_MobileNet làm baseline chính và InceptionV3 + SVM làm đại diện cho Sujatha et al. (2025) được chọn sau khi xem kết quả test, nên đồ án xem đây là phân tích khám phá chứ không dùng để khẳng định xếp hạng thống kê tuyệt đối.

### Ablation cấp khối, stress test và ablation kỹ thuật LLM

Mọi biến thể đều huấn luyện lại từ đầu (không phải tắt trọng số lúc suy luận) ở seed 42 và kiểm định ghép cặp từng ảnh bằng McNemar exact binomial test, hiệu chỉnh nhiều giả thuyết bằng phương pháp Holm-Bonferroni (ngưỡng ý nghĩa `pHolm < 0,05`).

Trên ảnh sạch (Bảng 4.4–4.6), vô hiệu hóa kết nối tắt (`skip connection`) trong các khối `InvertedResidual` của MobileNetV2 làm accuracy giảm từ 98,93% xuống 96,51% (Delta = +2,41 pp; 10 ảnh mô hình đầy đủ đúng mà biến thể sai, 1 ảnh ngược lại; `p = 0,0117`, `pHolm = 0,0234`). Ở mức tối 0,4 (`c14_ablation_mcnemar.csv`), biến thể tắt skip connection cũng kém hơn 2,95 pp (`b/c = 1/12`, `p = 0,0034`). Đây là bằng chứng rõ nhất về vai trò của residual trong backbone. Ngược lại, bỏ khối Tiny Transformer (555.845 tham số) cho accuracy sạch 99,20%, cao hơn mô hình đầy đủ đúng 1 ảnh (`b/c = 0/1`, `pHolm = 1,0000`). Với ba cấu hình thêm Triplet Attention + `RES_Block` (671.732 tham số, 97,59%), chỉ Triplet (671.473 tham số, 98,12%) và chỉ `RES_Block` (671.432 tham số, 98,93%), cả 3 tương phản loại bỏ đều không có ý nghĩa thống kê (`pHolm = 0,375` đến `0,625`).

Trong stress test vai trò của Tiny Transformer (Bảng 4.7), hai checkpoint có và không có Transformer được đo trên 373 ảnh test dưới 8 điều kiện suy giảm cố định trước (Gaussian blur `cv2.GaussianBlur` với `sigmaX=0` ở kernel 3, 5, 7, 9; giảm sáng bằng nhân pixel với 0,8; 0,6; 0,4; 0,2). Ở ảnh sạch và suy giảm nhẹ (kernel 3; sáng ×0,8 và ×0,6), biến thể bỏ Transformer không thua kém. Từ kernel 5 trở đi, khoảng cách nghiêng dần về mô hình có Tiny Transformer (kernel 5: +1,07 pp; kernel 7: +2,14 pp; kernel 9: +2,95 pp, từ 89,28% lên 92,23%), nhưng từng mức đơn lẻ chưa vượt ngưỡng sau hiệu chỉnh Holm cho 8 phép thử (`pHolm = 0,5610` ở kernel 9). Tại mức suy giảm sáng nặng nhất (sáng ×0,2), ChiliEdgeNet đạt 97,05% so với 93,30% của biến thể bỏ Transformer (+3,75 pp, giảm số lỗi từ 25 xuống 11 ảnh, `b/c = 16/2`, `pHolm = 0,0105`). Đây là tương phản duy nhất giữ được ý nghĩa sau hiệu chỉnh Holm, gợi ý khối Tiny Transformer giúp giữ độ chính xác khi ảnh suy giảm ánh sáng nặng (với chi phí thêm 115.328 tham số).

Ở ablation cấp từng kỹ thuật LLM (Bảng 4.8 và `c14_tech_mcnemar.csv`), thay 2D-RoPE bằng `learned_pe` (696.261 tham số, +25.088) hoặc thay GQA bằng `mha` (687.557 tham số, +16.384) đều đạt đúng 98,93% và trùng khớp 100% tập dự đoán đúng/sai trên ảnh sạch (`b/c = 0/0`, `p = 1,0`). Thay RMSNorm bằng `layernorm` (671.557 tham số, +384) đạt 98,39% trên ảnh sạch (thấp hơn 2 ảnh, `p = 0,5`). Một điểm phụ từ file `c14_tech_mcnemar.csv`: riêng dưới nhiễu `blur2` (kernel 7), biến thể `layernorm` trong lần chạy seed 42 đạt 94,37% so với 91,69% của ChiliEdgeNet (`b/c = 2/12`, `p = 0,0129`).

### Đánh giá liên bộ dữ liệu (cross-dataset) và thích nghi few-shot (Bảng 4.9–4.10)

Để đo khoảng cách miền thực tế (nền tự nhiên, thiết bị chụp và vùng địa lý khác), đồ án dùng bộ dữ liệu độc lập tại Bangladesh (Nirob et al., 2025, Mendeley Data CC BY 4.0, 1.856 ảnh thuộc 6 nhãn). Chỉ 4 nhãn có tương ứng trực tiếp được giữ lại (`Healthy Leaf → healthy`, `Curl Virus → leaf_curl`, `Cercospora Leaf Spot → leaf_spot`, `Nutrition Deficiency → yellow_leaf`), loại `Bacterial Spot` (156 ảnh) và `White spot` (195 ảnh). Vì nguồn không có lớp `anthracnose`, không có hàng ground-truth cho lớp này nhưng mọi dự đoán nhầm sang `anthracnose` vẫn tính là sai.

Tổng 1.505 ảnh của 4 lớp được tách bằng kiểm tra mã băm SHA-256 (giao bằng 0) thành tập support 42 ảnh (8 `healthy`, 9 `leaf_curl`, 16 `leaf_spot`, 9 `yellow_leaf`, đưa thêm vào tập train ChiliEdge-DS để tạo checkpoint thích nghi riêng với seed 42; val/test của ChiliEdge-DS giữ nguyên) và tập query sạch 1.463 ảnh hoàn toàn độc lập với tập support.

| Cấu hình | Accuracy | Precision-macro | Recall-macro | F1-macro | Số ảnh đúng |
|---|---:|---:|---:|---:|---:|
| Checkpoint gốc (không few-shot) | 30,96% | 0,4337 | 0,2843 | 0,1766 | 453/1.463 |
| Checkpoint sau few-shot | **89,75%** | **0,8837** | **0,8683** | **0,8744** | **1.313/1.463** |
| Chênh lệch | +58,78 pp | +0,4500 | +0,5840 | +0,6978 | +860 |

Ở checkpoint gốc, mô hình dồn hầu hết dự đoán về `leaf_curl` (recall 1,0000 nhưng precision chỉ 0,3013) và mất hoàn toàn `yellow_leaf` (recall 0,0000). Sau khi thêm 42 ảnh support, F1 từng lớp tăng lên lần lượt `healthy` 0,9168, `leaf_curl` 0,9619, `leaf_spot` 0,7557 và `yellow_leaf` 0,8633. Kiểm định McNemar ghép cặp ghi nhận 870 ảnh chuyển từ sai thành đúng và 10 ảnh ngược lại (`p = 1,83 × 10^-242`).

### Độ trễ và khảo sát mở rộng về nén mô hình (Bảng 4.11–4.13)

Trên máy ảo Kaggle (PyTorch FP32, batch size 1, 10 vòng warmup + 50 vòng đo), ChiliEdgeNet đạt độ trễ 20,24 ms/ảnh (quy đổi thông lượng 49,41 ảnh/giây) trên CPU Intel Xeon 2,00 GHz (4 lõi logic), và trên GPU Tesla T4 đạt 5,46 ms/ảnh (batch 1) hoặc 0,82 ms/ảnh (batch 32).

Mục 4.8 khảo sát việc nén từ checkpoint gốc (671.173 tham số, 2,838 MB trên đĩa). Ở cắt tỉa không cấu trúc toàn cục (L1 magnitude pruning + fine-tune), độ thưa 20% (540.370 tham số khác 0) đạt 98,66%; độ thưa 40% (409.567 tham số khác 0) giữ nguyên 98,93% và F1 0,9897; độ thưa 60% (278.763 tham số khác 0) tụt xuống 97,05% (-1,88 pp). Tuy nhiên dung lượng tệp `.pth` vẫn là 2,838 MB vì tensor đặc chuẩn vẫn lưu các số 0. Lượng tử hóa động INT8 (cho các lớp `nn.Linear`) giảm dung lượng xuống 2,494 MB (-12%), giữ nguyên 98,93% accuracy nhưng độ trễ CPU lại chậm hơn nhẹ (22,13 ms so với 21,37 ms trong phiên đo của Bảng 4.13) do chi phí chuyển kiểu dữ liệu động khi suy luận trên CPU x86 vượt lợi ích băng thông của mạng nhỏ. FP16 giảm dung lượng xuống 1,462 MB (-48,5%) nhưng chỉ chạy trên GPU ở môi trường PyTorch này và độ trễ GPU (6,27 ms) nhỉnh hơn FP32 (5,23 ms). Do đó, FP32 hiện là lựa chọn thực dụng nhất trên CPU phổ thông cho tới khi đo trên phần cứng biên chuyên dụng có nhân INT8/FP16 (ARM NEON, NPU).

### Bốn lưu ý đối chiếu số liệu từ `BANG_SO_LIEU.md`

Nếu hội đồng hoặc giảng viên hỏi sâu về nguồn gốc từng con số trong tệp CSV, cần nắm 4 điểm đã ghi nhận trong `BANG_SO_LIEU.md`:

1. Bảng 4.13 (nén mô hình) khớp dung lượng, độ thưa, accuracy và F1 với `c14_compression_summary.csv`; riêng hai cột độ trễ CPU/GPU lấy từ một phiên đo riêng (ví dụ FP32 trên bảng là 21,37 ms / 5,23 ms, trong CSV là 20,76 ms / 5,28 ms; riêng Cắt tỉa 40% CPU khớp 20,91 ms).
2. Bảng 5.1 (đối chiếu Gemini) dùng tệp `full_test_progress__gemini-3.1-flash-lite.jsonl`, trong đó có 374 dòng vì ảnh `IMG_20260207_164930.jpg` nằm ở cả hai thư mục `leaf_curl` và `yellow_leaf`. Bỏ dòng thừa thuộc `leaf_curl` sẽ ra đúng 373 ảnh, Gemini đúng 293/373 = 78,55%, trung vị độ trễ 2.123 ms. Không dùng tệp `full_test_summary...json` cũ (370 ảnh, 78,38%).
3. Thư mục `results/final/` cũ không được dùng cho bất kỳ bảng nào trong đồ án (phiên bản cũ 671.432 tham số).
4. Với RTR_Lite_MobileNet [7] trong Bảng 4.3, 16 baseline khác đều còn tệp `*_results_summary.xlsx` đối chiếu; riêng `RTR_Lite_MobileNet_Experiment.ipynb` đã bị xóa output nên 4 con số (97,32 / 98,12 / 0,9821 / 1.032.568) hiện chỉ còn lưu trong văn bản bài viết.

## 5. Diễn giải mô hình (XAI) và đối chiếu Gemini

Chương 5 kiểm tra hành vi của checkpoint gốc (không dùng checkpoint thích nghi few-shot) bằng hai kênh độc lập.

### Ba phương pháp XAI thuộc ba nhóm cơ chế khác nhau

Đồ án chọn ba kỹ thuật không dùng chung giả định để giảm rủi ro cùng sai theo một kiểu hệ thống (và đã bỏ Grad-CAM khỏi pipeline chính thức). Occlusion Sensitivity (nhóm nhiễu loạn hộp đen) che từng vùng 32×32 pixel với `strides=(3, 16, 16)` và `baselines=0` để đo mức biến động xác suất lớp đích. Gradient SHAP / Expected Gradients (nhóm gradient có tính tiên đề) tính kỳ vọng gradient qua 20 mẫu (`stdevs=0.1`) giữa tensor đầu vào với hai baseline hằng số 0 và 1 trong không gian chuẩn hóa. Attention Rollout (nhóm đọc nội tại Transformer) đăng ký `forward_pre_hook` tại lớp `attn` của `TinyLLMBlock`, lấy trung bình ma trận attention trên 4 head, cộng ma trận đơn vị `I` (phần residual), chuẩn hóa hàng rồi nhân dồn; vì ChiliEdgeNet dùng `mean pooling` theo 196 token và không có token `CLS`, bản đồ nhiệt được tổng hợp bằng cách lấy trung bình theo cột trên cả 196 token (`R.mean(0).reshape(14, 14)`) rồi nội suy bilinear lên 224×224.

Đánh giá thực hiện trên 1 ảnh đại diện mỗi lớp (5 ảnh). Vùng phản hồi cao nhìn chung giao với lá/quả và triệu chứng, nhưng chưa có ground-truth segmentation mask nên đây là khảo sát định tính mang tính thăm dò, chưa đủ khẳng định mô hình loại trừ hoàn toàn manh mối phông nền.

### Đối chiếu zero-shot với Gemini 3.1 Flash Lite (`04_XAI_Gemini/`)

Trên toàn bộ 373 ảnh test (chạy ngày 08/07/2026 qua model ID `gemini-3.1-flash-lite` với thiết lập mặc định, giới hạn nhịp 5 giây/request và retry tối đa 3 lần khi gặp lỗi 429, fallback bằng regex nếu JSON lỗi cú pháp), cả 373/373 lượt gọi đều trả kết quả hợp lệ. ChiliEdgeNet đạt accuracy 98,93% (369/373), Gemini đạt 78,55% (293/373); đáng chú ý, 3 ảnh `yellow_leaf` mà ChiliEdgeNet đoán nhầm sang `leaf_curl` đều được Gemini nhận đúng `yellow_leaf`. Về độ trễ, 20,24 ms là suy luận cục bộ CPU còn 2.123 ms là trung vị thời gian khứ hồi API đám mây (gồm độ trễ mạng, hàng đợi và gộp lô của máy chủ). Chênh lệch khoảng 105 lần phản ánh khác biệt giữa hai phương thức triển khai (cục bộ và đám mây), không phải tốc độ tính toán thuần túy của hai kiến trúc; tương tự, chênh lệch accuracy là đối chiếu tham khảo giữa mô hình chuyên biệt có giám sát và mô hình đa phương thức tổng quát zero-shot.

## 6. Triển khai ứng dụng web, đóng gói Docker và demo camera

Chương 6 và thư mục `NopBai_SourceCode/02_Demo_Camera/`, `03_WebApp/` chuyển mô hình thành sản phẩm hoàn chỉnh, tách thành 3 phần độc lập để dùng chung thư mục `model/` (`model.py` và `best_model.pth`).

### Ứng dụng web (`03_WebApp/`)

Backend FastAPI (`backend/server.py`, cổng 8000) nạp checkpoint FP32 một lần lúc khởi động và cung cấp 4 endpoint `/health`, `/info`, `/predict`, `/chat`. Ngoài dự đoán nhãn và vector xác suất 5 lớp, `/predict` tính khoảng cách xác suất `margin = top1 - top2` và gắn hai cờ cảnh báo theo ngưỡng kinh nghiệm (chưa qua hiệu chuẩn xác suất): `uncertain` bật khi `margin < 0.15` hoặc `top_p < 0.60`; `ood` bật khi `top_p < 0.45`.

Ba bản đồ XAI và bản đồ đồng thuận nằm ở `backend/xai.py`, gồm Attention Rollout, Gradient SHAP, Occlusion Sensitivity và `consensus_map()` (trung bình các bản đồ nhiệt đã chuẩn hóa, kèm tỷ lệ đồng thuận `agreement` tính bằng trung bình tương quan Pearson từng cặp bản đồ, quy đổi 0–100%). Hàm `describe_focus_region()` tính tâm trọng số trên lưới 3×3 vùng (ví dụ `"trung tâm ảnh"`, `"phía trên-trái của ảnh"`) và đo độ tập trung dựa trên tỷ trọng khối lượng trong top 10% pixel cao nhất (`>0.5` là cao, `>0.3` là trung bình, còn lại là thấp).

Khối kiểm tra độ bền tương tác (`backend/corrupt.py`) nhận tham số `blur`, `dark`, `noise` qua `/predict` và áp nhiễu sau khi resize về 224×224. Trên giao diện (`frontend/app/page.tsx`), khi người dùng kéo thanh trượt độ mờ hoặc độ sáng, Next.js dùng debounce 350 ms và gửi `/predict` với `rollout=false&shap=false&occ=false&explain=false` để tránh tính lại XAI gây giật giao diện.

Trong `backend/llm_explain.py`, **Gemini không nhìn thấy ảnh**. Backend chỉ gửi văn bản gồm nhãn dự đoán, xác suất xếp hạng và chuỗi mô tả vùng XAI từ `describe_focus_region()` sang Gemini để viết đoạn giải thích 150–250 chữ tiếng Việt và trả lời `/chat` (lưu ngữ cảnh ở trình duyệt, ghép tối đa 6 tin nhắn gần nhất, nên backend không cần cơ sở dữ liệu). Khi thiếu `GEMINI_API_KEY`, phần chẩn đoán và XAI vẫn chạy ngoại tuyến bình thường.

Hệ thống đóng gói bằng `docker-compose.yml` gồm 2 service `backend` (dùng PyTorch bản CPU để giảm dung lượng image, bake thẳng `model/best_model.pth` vào image lúc build để chạy được trên nền tảng không gắn volume như Cloud Run hay Hugging Face Spaces) và `frontend` (Next.js 14 + React 18 + TypeScript + Tailwind + Recharts, đọc `NEXT_PUBLIC_API_URL` lúc build). Ngoài ra `backend/app_gradio.py` cung cấp giao diện Gradio dự phòng trên cổng 7860.

Phần phân tích thiết kế (Mục 6.2) gồm 4 sơ đồ vẽ bằng draw.io bám theo mã nguồn: Use case, Sequence cho `/predict` và `/chat`, DFD mức 1 (2 thực thể ngoài, 6 tiến trình, 2 kho dữ liệu `D1`/`D2` làm rõ ranh giới ảnh giữ cục bộ còn text mới ra Gemini), và Activity diagram. Không vẽ Class diagram riêng vì backend tổ chức theo các mô-đun hàm.

### Chương trình demo camera laptop (`02_Demo_Camera/realtime_webcam_demo.py`)

Chương trình mở webcam bằng backend `cv2.CAP_DSHOW` (ổn định hơn trên Windows), vẽ khung ROI hình chữ nhật ở chính giữa màn hình (cạnh bằng 1/3 chiều rộng và chiều cao khung hình) và chạy warmup 5 lượt trước khi vào vòng lặp. Mô hình **chỉ chạy dự đoán khi người dùng bấm phím `SPACE`**, không chạy liên tục trên mọi frame; làm vậy để nhãn và độ tin cậy không nhảy loạn theo rung tay/ánh sáng và khớp chính xác với nhãn thật gán bằng phím `1–5` cho từng phép đo.

Phiên đo ngày 03/08/2026 trên CPU Intel Core i7-13650HX (checkpoint `c14_s2_seed44.pth`, 62 lượt bấm phím cách) đo thời gian tiền xử lý + suy luận + softmax (không tính thời gian đọc frame camera, cắt ROI, chuyển BGR→RGB, vẽ overlay hay ghi CSV) cho kết quả: trung bình 32,18 ms, trung vị 29,70 ms, bách phân vị 95 là 46,49 ms, nhỏ nhất 17,33 ms, lớn nhất 122,76 ms (rơi đúng vào lần đo đầu tiên). Trong log `session_20260803_100648_summary.md`, real-world accuracy ghi nhận là 56,45% (độ tin cậy trung bình 67,47%), nhưng đồ án không đưa con số accuracy này vào Bảng 4.11 và 6.1 vì phiên đo lệch nặng sang một lớp (56/62 lượt là `yellow_leaf`, 5 `healthy`, 1 `leaf_spot`, 0 `anthracnose`, 0 `leaf_curl`) với nhiều frame lặp của cùng một lá.

## 7. Bộ câu hỏi phản biện thường gặp và hướng trả lời

**1. Tại sao toàn bộ thí nghiệm chính và ablation chỉ chạy 1 seed (seed 42) mà không báo cáo trung bình ± độ lệch chuẩn qua nhiều seed?**
Do hạn chế tài nguyên tính toán và thời gian khi phải huấn luyện lại 17 baseline ở 2 kịch bản cùng toàn bộ biến thể ablation và stress test. Đồ án ghi rõ đây là kết quả một-seed, không diễn giải thành bằng chứng về độ ổn định giữa các lần khởi tạo, dùng kiểm định McNemar ghép cặp có hiệu chỉnh Holm trên tập test 373 ảnh, và đưa việc chạy đa seed vào mục 1 của Hướng phát triển (Chương 7).

**2. Chênh lệch với RTR_Lite_MobileNet [7] chỉ là 0,80 pp (3 ảnh trên 373 ảnh) và khoảng Wilson chồng lấn, vậy có đủ kết luận ChiliEdgeNet tốt hơn về độ chính xác không?**
Không. Đồ án chỉ ghi nhận mức +0,80 pp là xu hướng quan sát trên lần chạy seed 42 vì hai khoảng tin cậy Wilson 95% ([97,28%; 99,58%] và [96,18%; 99,09%]) chồng lấn nhau, và RTR_Lite_MobileNet được chọn làm baseline chính sau khi đã thấy kết quả test (phân tích khám phá). Đóng góp chắc chắn về mặt kiến trúc là giảm khoảng 35% số tham số (671.173 so với 1.032.568), con số này không phụ thuộc nhiễu tập test.

**3. Trên ảnh sạch, biến thể bỏ Tiny Transformer đạt 99,20% (cao hơn mô hình đề xuất 1 ảnh). Vậy thêm khối Tiny Transformer để làm gì?**
Trên ảnh sạch 373 mẫu đã gần bão hòa (chênh lệch 1 ảnh là nhiễu, `pHolm = 1,0`). Vai trò của Tiny Transformer bộc lộ khi dữ liệu bị suy giảm nặng: ở stress test giảm sáng hệ số ×0,2, mô hình có Tiny Transformer đạt 97,05% so với 93,30% của biến thể bỏ Transformer (+3,75 pp, giảm lỗi từ 25 xuống 11 ảnh, `pHolm = 0,0105`). Khối Transformer mở rộng tương tác toàn cục trên lưới 14×14, giúp giữ thông tin phân bố rộng trên lá khi chi tiết cục bộ bị tối làm mờ đi.

**4. Tại sao chọn điểm cắt backbone ở `features[0:14]` thay vì cắt sớm hơn (ví dụ 11) hay muộn hơn (15)?**
Phép quét điểm cắt (`cutsweep_report.md`) cho thấy qua `features[14]` (cut 15), lưới đặc trưng thu về 7×7 (49 token) và số tham số nhảy lên 835 nghìn; ở 7×7, các lớp tích chập trước đã gom thông tin gần toàn ảnh nên Transformer không còn nhiều đóng góp (`p = 0,147`) và bản đồ Attention Rollout cũng thô đi 4 lần. Trong các điểm cắt giữ lưới 14×14 (11 đến 14), điểm cắt 14 giữ 196 token cho phép Attention Rollout mịn gấp 4 lần lưới 7×7, đạt độ chính xác cao nhất trong nhóm này (98,93%, gần ngang mức 98,96% của cut 15 nhưng ít hơn khoảng 163 nghìn tham số) và giữ tổng tham số ở 671.173 (< 700 nghìn).

**5. Tại sao lại đưa 2D-RoPE, GQA và RMSNorm của LLM vào mô hình ảnh? Ablation cho thấy chúng không làm tăng accuracy, vậy có thừa không?**
Mục tiêu của ba kỹ thuật này trong ChiliEdgeNet là giảm tham số của khối Transformer mà không đánh đổi accuracy, không nhằm đẩy accuracy lên cao hơn. Thực nghiệm Bảng 4.8 chứng minh 2D-RoPE, GQA và RMSNorm giúp tiết kiệm tổng cộng 41.856 tham số (~6,2% mô hình) so với learned PE, MHA và LayerNorm, trong khi trên ảnh sạch learned PE và MHA cho kết quả đúng/sai trùng khớp 100% (`b/c = 0/0`). Hai giới hạn đi kèm là biến thể thay đồng thời cả ba kỹ thuật chưa được chạy riêng, và dưới nhiễu `blur2` biến thể LayerNorm từng đạt cao hơn trong lần chạy seed 42 (`p = 0,0129`).

**6. Tại sao bỏ Triplet Attention và `RES_Block` từ kiến trúc nền tảng RTR_Lite_MobileNet?**
Thiết kế 2×2 ở Bảng 4.4 và 4.6 cho thấy trong cùng quy trình seed 42, giữ lại Triplet Attention làm giảm accuracy sạch từ 98,93% xuống 98,12% (hoặc 97,59% khi đi cùng `RES_Block`), còn riêng `RES_Block` chỉ ngang bằng 98,93%. Không phép tương phản nào đạt ý nghĩa sau hiệu chỉnh Holm, nên loại bỏ cả hai giúp giảm độ phức tạp vô ích.

**7. Bộ dữ liệu chụp trên phông trắng có quá "dễ" không? Bằng chứng thực tế nằm ở checkpoint gốc chỉ đạt 30,96% trên tập Bangladesh.**
Đề tài đã chủ động đo đạc khoảng cách miền này ở Mục 4.6. Phông trắng giúp sạch nhiễu khi thu thập nhưng làm mô hình dồn dự đoán vào `leaf_curl` khi gặp ảnh đồng ruộng ở Bangladesh. Tuy vậy, Bảng 4.10 cho thấy chỉ cần bổ sung 42 ảnh support sạch từ miền đích (kiểm tra không trùng SHA-256 với 1.463 ảnh query), độ chính xác tăng từ 30,96% lên 89,75% (+58,78 pp, `p = 1,83 × 10^-242`).

**8. Thí nghiệm 42 ảnh support gọi là few-shot nhưng số ảnh mỗi lớp không đều (8, 9, 16, 9). Có đúng chuẩn few-shot N-way K-shot không?**
Không phải N-way K-shot cân bằng và không phải episodic meta-learning (như Prototypical Networks). Đồ án gọi đúng thuật ngữ ở Mục 1.5 và 4.6 là thích nghi miền có giám sát bằng tập support ít mẫu (`D_adapt = D_s ∪ S_t`), tối ưu cross-entropy trực tiếp và giữ nguyên tập test gốc của ChiliEdge-DS. Ngoài ra phép đánh giá này chỉ kiểm tra trên 4 lớp chung, không kiểm chứng được lớp `anthracnose` vì tập Bangladesh không có nhãn này.

**9. Tại sao trong Mục 4.8 nén mô hình, cắt tỉa 40% không giảm MB và INT8 lại chậm hơn FP32 trên CPU?**
Cắt tỉa không cấu trúc (global L1) chỉ gán các trọng số nhỏ về `0.0` nhưng không đổi hình dạng tensor hay dùng định dạng lưu trữ thưa (CSR/COO), nên tệp checkpoint vẫn chiếm 2,838 MB trên đĩa. Với lượng tử hóa động INT8, PyTorch chỉ lượng tử hóa các lớp `nn.Linear` (phần Transformer và classifier) còn các lớp `Conv2d` của MobileNetV2 giữ nguyên FP32; vì mạng chỉ có 671 nghìn tham số, chi phí chuyển đổi qua lại giữa FP32 và INT8 lúc suy luận trên CPU x86 làm độ trễ nhích từ 21,37 ms lên 22,13 ms. Muốn giảm kích thước và tăng tốc thật cần cắt tỉa có cấu trúc hoặc chạy trên phần cứng biên có tập lệnh chuyên dụng (ARM NEON, NPU).

**10. Tại sao XAI không dùng Grad-CAM, không có chỉ số định lượng (như IoU với mask bệnh) và Attention Rollout tính thế nào khi không có token `CLS`?**
Pipeline chính thức bỏ Grad-CAM và dùng 3 phương pháp bổ trợ đại diện cho 3 cơ chế độc lập (nhiễu loạn hộp đen Occlusion, gradient có tiên đề Gradient SHAP, đọc chú ý nội tại Attention Rollout). Vì ChiliEdge-DS không gán nhãn vùng (bounding box hay segmentation mask), XAI ở Mục 5.1 dừng ở khảo sát định tính trên 5 ảnh đại diện; riêng `04_XAI_Gemini/` có tính thêm IoU/Containment giữa Attention Rollout và box do Gemini sinh trên 373 ảnh để tham khảo. Do kiến trúc dùng `mean pooling` thay vì token `CLS`, Attention Rollout cộng phần residual `I`, chuẩn hóa hàng và lấy trung bình qua cả 196 token để dựng bản đồ 14×14.

**11. Đối chiếu ChiliEdgeNet với Gemini 3.1 Flash Lite có công bằng không? Trên Web App, Gemini có xem được ảnh lá ớt không?**
Không phải so sánh ngang hàng vì ChiliEdgeNet được huấn luyện có giám sát đúng 5 lớp trên ChiliEdge-DS còn Gemini chạy zero-shot qua API đám mây (độ trễ 2.123 ms gồm mạng và hàng đợi, không phải tốc độ suy luận thuần); Mục 5.2 chỉ xem đây là đối chiếu tham khảo. Riêng trên Web App, để phần lõi xử lý ảnh chạy cục bộ hoàn toàn và tiết kiệm băng thông, Gemini không nhận ảnh mà chỉ nhận văn bản kết quả (top lớp, xác suất, mô tả vùng tập trung của 3 bản đồ XAI) để giải thích cho nông dân và trả lời `/chat`. Khi tắt hoặc thiếu API key, hệ thống vẫn chẩn đoán và hiển thị XAI bình thường.

**12. Tại sao đồ án có chương trình demo camera riêng và không đưa độ chính xác 56,45% của phiên demo vào bảng tổng hợp?**
Demo camera (`realtime_webcam_demo.py`) dùng phím `SPACE` để chụp và dự đoán từng lượt trên CPU laptop (Intel Core i7-13650HX), đo được độ trễ tiền xử lý + suy luận trung vị 29,70 ms (62 lượt). Con số 56,45% trong log phiên chạy ngày 03/08/2026 không đại diện cho chất lượng mô hình vì lúc thử ngoài phòng, 56/62 lượt là cùng một lớp `yellow_leaf` với nhiều khung hình lặp của cùng đối tượng, kèm ánh sáng và góc chụp thay đổi tự do. Đồ án vì vậy chỉ dùng phiên này làm bằng chứng sơ bộ về độ trễ tích hợp trên CPU tiêu dùng.

## 8. Checklist kỹ thuật trước giờ bảo vệ

1. Mở sẵn bản PDF nộp `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.pdf`, thư mục `3_hinh_goc/` (nhất là Hình 3.3 kiến trúc, Hình 4.1 ma trận nhầm lẫn, Hình 4.2 stress test, Hình 4.3–4.4 cross-dataset, Hình 6.1–6.5 sơ đồ hệ thống) và `BANG_SO_LIEU.md`.
2. Chuẩn bị chạy demo Web App (`03_WebApp/`): tạo `backend/.env` từ `backend/.env.example` và điền `GEMINI_API_KEY` nếu muốn bật giải thích và chat AI (thiếu key thì chẩn đoán + XAI vẫn chạy bình thường). Dùng Docker với lệnh `docker compose up --build` trong `03_WebApp/`, mở `http://localhost:3000` và kiểm tra `http://localhost:8000/health`; hoặc chạy trực tiếp bằng `uvicorn server:app --port 8000` trong `backend/` và `npm run dev` trong `frontend/`. Kiểm tra sẵn 5 ảnh mẫu trong `frontend/public/samples/`.
3. Chuẩn bị chạy demo webcam (`02_Demo_Camera/`): chạy `python realtime_webcam_demo.py` (kiểm tra sẵn checkpoint `c14_s2_seed44.pth`). Lưu ý đường dẫn `WEBAPP_ROOT` trong file code đang viết `os.path.join(os.path.dirname(HERE), "webapp")` trong khi tên thư mục trong bản nộp là `03_WebApp`, nên nếu chạy trực tiếp từ `NopBai_SourceCode/` cần sửa `"webapp"` thành `"03_WebApp"` hoặc đặt bản sao thư mục `model/` vào đúng đường dẫn trước khi demo.
4. Nhớ chính xác 3 cụm số liệu hay bị hỏi chéo: tổng tham số 671.173 (giảm 35% so với 1.032.568 của RTR_Lite_MobileNet; 3 kỹ thuật LLM tiết kiệm 41.856 tham số); accuracy test ChiliEdge-DS trên 373 ảnh ở seed 42 là 98,93% (Aug) và 97,86% (Baseline), F1-macro 0,9897, Wilson 95% [97,28%; 99,58%]; độ trễ 20,24 ms trên CPU Kaggle Xeon (suy luận thuần), 29,70 ms trung vị trên CPU laptop i7-13650HX (tiền xử lý + suy luận) và 2.123 ms trung vị round-trip API Gemini.
