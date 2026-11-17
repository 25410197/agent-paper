# ChiliEdgeNet: Mô hình lai CNN-Transformer nhẹ cho nhận diện bệnh cây ớt trên thiết bị biên

> **Ghi chú:** Đây là bản tiếng Việt chỉ để REVIEW song song. Bản nộp ICEBA 2026 phải bằng tiếng Anh (`BaoCao_RTR_LiteFormer_Conference_EN.md`). Nội dung, số liệu, bảng, hình, references hoàn toàn tương ứng bản tiếng Anh.

**Từ khóa:** chẩn đoán bệnh cây trồng, mô hình nhẹ, triển khai thiết bị biên, mô hình lai CNN-Transformer, AI giải thích được.

## Tóm tắt

Chẩn đoán sớm bệnh cây trồng rất quan trọng cho bảo vệ mùa màng, nhưng các mô hình học sâu chính xác cao thường quá nặng để chạy trên các thiết bị biên tài nguyên hạn chế mà người nông dân thực sự dùng. Từ mô hình nhẹ RTR_Lite_MobileNet, nghiên cứu này đề xuất **ChiliEdgeNet**, một mô hình lai CNN-Transformer cực nhẹ, thay phần đuôi của xương sống MobileNetV2 cắt ngắn bằng một khối Transformer cỡ nhỏ tích hợp ba kỹ thuật tiết kiệm tham số từ LLM: mã hóa vị trí quay hai chiều (2D-RoPE), chú ý truy vấn theo nhóm (GQA) và RMSNorm. Chỉ với 835.188 tham số (khoảng 3,3 MB, ít hơn ~19% so với mô hình gốc), mô hình chạy hoàn toàn offline trên CPU ở 22,9 ms/ảnh trong khi đạt độ chính xác trung bình 98,93% (độ lệch chuẩn 0,27) qua ba seed trên bộ dữ liệu bệnh ớt tự thu thập, tốt nhất 99,20%, dẫn đầu khi phục dựng 27 cấu hình từ 15 nghiên cứu gần đây theo cùng một quy trình. Ablation hai mức, báo cáo minh bạch, cho thấy trên bộ dữ liệu gần bão hòa này mức cải thiện nên được quy cho tổng thể thiết kế lại chứ không phải một khối riêng. Hai kỹ thuật XAI thuộc hai nhóm cơ chế độc lập xác nhận mô hình dựa vào đúng vùng triệu chứng bệnh, và mô hình chính xác hơn hẳn cùng nhanh gấp khoảng 92 lần so với một LLM thị giác tổng quát, hỗ trợ triển khai thực tế trên thiết bị.

## 1. Đặt vấn đề

Bệnh trên cây ớt làm giảm đáng kể năng suất, và người nông dân cần một công cụ chẩn đoán chạy ngay trên thiết bị biên: mô hình vừa nhẹ vừa chính xác, hai mục tiêu thường mâu thuẫn nhau.

Các mạng tích chập nhẹ giải quyết được ràng buộc kích thước nhưng, do bản chất cục bộ, khó nắm quan hệ giữa các vùng lá cách xa nhau; các Vision Transformer nắm được quan hệ toàn cục nhưng thường nặng hơn. Kiến trúc lai CNN-Transformer là một dung hòa, song phần lớn công trình trước chỉ báo cáo độ chính xác một seed, không kèm phân tích ablation kiểm soát phương sai, kiểm chứng bằng nhiều kỹ thuật XAI, hay đối chứng định lượng với một mô hình nền tảng đa phương thức.

Xuất phát từ khoảng trống đó, nghiên cứu này dựa trên RTR_Lite_MobileNet [5], mô hình đã gắn thêm khối chú ý vào MobileNetV2 [16], và đề xuất **ChiliEdgeNet**, một mô hình lai CNN-Transformer dưới một triệu tham số tích hợp ba kỹ thuật tiết kiệm tham số từ LLM (2D-RoPE, GQA, RMSNorm). Đóng góp chính gồm:

- **ChiliEdgeNet**, một mô hình lai triển khai được: chạy hoàn toàn offline trên CPU ở 22,9 ms/ảnh (3,3 MB), đạt 98,93% accuracy trung bình 3 seed (tốt nhất 99,20%) chỉ với 835.188 tham số (ít hơn ~19% so với [5]) và dẫn đầu trong 27 cấu hình SOTA phục dựng.
- Công bố **ChiliEdge-DS**, bộ dữ liệu bệnh ớt tự thu thập thực địa tại miền Nam Việt Nam (5 lớp, 2.461 ảnh, chia sẵn train/val/test cố định; xem mục 3.1), công khai trên Kaggle [23].
- Một quy trình kiểm soát phương sai (cùng hai kịch bản, 3 seed cho mô hình đề xuất) cùng một **ablation hai mức** (knock-out tại suy luận so với huấn-luyện-lại-từ-đầu) được báo cáo minh bạch, quy mức cải thiện +0,36 pp cho tổng thể thiết kế lại chứ không phải một khối riêng.
- Hai kỹ thuật XAI thuộc hai cơ chế độc lập (Grad-CAM, Attention Rollout) cùng một đối chứng zero-shot với LLM đa phương thức tổng quát (Gemini) xác nhận mô hình: bám đúng vùng triệu chứng bệnh và vượt LLM 99,00% so với 78,67%, nhanh hơn ~92 lần.

## 2. Các nghiên cứu liên quan

Các nỗ lực đưa chẩn đoán bệnh cây trồng lên thiết bị tài nguyên hạn chế đi theo bốn hướng mà mô hình đề xuất kế thừa và kết hợp: (1) **CNN nhẹ** gắn thêm chú ý hiệu quả (như triplet attention [17]), gọn nhưng trường nhận thức cục bộ khó nắm quan hệ toàn cục; (2) **Vision Transformer**, nắm quan hệ toàn cục nhưng nặng hơn; (3) **kiến trúc lai CNN-Transformer** [13], [2]; (4) các nghiên cứu **so sánh diện rộng** họ CNN/ViT [11]. Mô hình đề xuất theo hướng lai nhưng đẩy xa hai giới hạn: tổng tham số dưới một triệu nhờ cắt sớm xương sống và ba kỹ thuật tiết kiệm tham số từ LLM, kèm quy trình đánh giá nghiêm ngặt vốn thường bị bỏ qua.

## 3. Phương pháp đề xuất

### 3.1. Bộ dữ liệu

Bộ dữ liệu tự thu thập, đặt tên **ChiliEdge-DS**, gồm ảnh lá và quả ớt thuộc năm lớp: `anthracnose` (thán thư), `healthy` (khỏe), `leaf_curl` (xoăn lá), `leaf_spot` (đốm lá) và `yellow_leaf` (vàng lá), thu thập thực địa tại miền Nam Việt Nam, chia sẵn thành `train`/`val`/`test` (1.597 / 491 / 373 ảnh; tổng 2.461) và giữ nguyên xuyên suốt để kết quả phản ánh đúng khả năng tổng quát hóa trên dữ liệu chưa thấy. Về quy trình thu thập, ảnh được chụp trên phông nền trắng để làm nổi bật vùng bệnh, ở độ phân giải gốc rất cao (~12.000×9.000 pixel) rồi resize về 300×300; bộ dữ liệu được công bố công khai trên Kaggle [23].

### 3.2. Kiến trúc: ChiliEdgeNet

MobileNetV2 chủ yếu học đặc trưng cục bộ vì tích chập có trường nhận thức giới hạn, trong khi nhiều triệu chứng bệnh trên ớt (xoăn lá, vàng lá) lan tỏa toàn lá và cần quan hệ giữa các vùng cách xa, thúc đẩy việc ghép một khối Transformer cỡ nhỏ lên trên đặc trưng CNN. Để tránh tăng tham số, xương sống được cắt sớm, chỉ giữ tới khối cho ra bản đồ đặc trưng 14x14; 196 ô lưới này đưa vào Transformer như token ảnh. Các khối chú ý CNN gốc (triplet attention [17], một khối residual có cổng chú ý không gian) được giữ lại để lọc đặc trưng trước đó.

Khối Transformer theo tinh thần Vision Transformer (196 ô = token ảnh, huấn luyện end-to-end, **không dùng mô hình ngôn ngữ thật**), khác biệt duy nhất ở **ba kỹ thuật của LLM giúp giảm tham số**:

**2D-RoPE.** Thay vì cộng vector vị trí, mã hóa vị trí quay xoay vector truy vấn/khóa theo góc phụ thuộc tọa độ, áp dụng riêng từng trục của lưới, mã hóa vị trí hai chiều mà không tốn tham số học [18].

**Grouped-Query Attention (GQA).** Bốn đầu truy vấn chia sẻ hai đầu khóa/giá trị, giảm tham số/bộ nhớ lớp chú ý mà gần như không mất độ chính xác [19].

**RMSNorm.** Chuẩn hóa theo căn quân phương thay LayerNorm, bỏ phần trừ trung bình/tham số dịch, nhẹ và ổn định hơn với mạng nông [20].

Transformer dùng số chiều nhúng 128, một lớp, tỉ lệ mở rộng MLP bằng 2 và dropout 0,1; mô hình cuối chỉ có 835.188 tham số, ít hơn mô hình gốc khoảng 19%.

### 3.3. Độ đo đánh giá

Báo cáo độ chính xác, F1 và recall trung bình macro, và số tham số. Để tham chiếu,

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

$$\text{F1-score} = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

với trung bình macro lấy trên năm lớp.

## 4. Thực nghiệm và kết quả

### 4.1. Thiết lập

Thí nghiệm chạy trên Kaggle (GPU NVIDIA Tesla T4), PyTorch, huấn luyện mỗi mô hình theo hai kịch bản: **baseline** (Resize, ToTensor, Normalize) và **augmented** (xoay, đổi màu, lật ngang, affine); val/test không tăng cường. Ảnh đưa vào kích thước 224×224; mô hình đề xuất huấn luyện 40 epoch, batch 32, hàm mất mát cross-entropy (label smoothing 0,05), lịch warmup tuyến tính rồi cosine, và hai tốc độ học phân biệt (1e-4 cho xương sống tiền huấn luyện, 1e-3 cho các khối mới). Mô hình đề xuất chạy **3 seed** (mean ± SD); các baseline phục dựng chạy một lần theo cùng quy trình. Trong mọi trường hợp, checkpoint val tốt nhất được nạp lại trước khi đánh giá test.

### 4.2. So sánh với các mô hình SOTA

Khi so sánh có kiểm soát phương sai, mô hình đề xuất đạt 98,93% độ chính xác trung bình (độ lệch chuẩn 0,27; F1-macro 0,9896) ở kịch bản augmented, lần chạy tốt nhất 99,20% (370/373 ảnh). Bảng 1 đặt nó bên cạnh **toàn bộ** 27 cấu hình phục dựng từ 15 nghiên cứu SOTA theo cùng quy trình hai kịch bản: mô hình đề xuất dẫn đầu về độ chính xác trong khi thuộc nhóm nhẹ nhất, vượt cả mô hình gốc vốn đã mạnh và bỏ xa các baseline ViT/CNN nặng hơn. Mức cải thiện kiểm soát seed so với mô hình gốc nhỏ nhưng nhất quán, +0,36 điểm phần trăm, trong khi dùng ít hơn khoảng 19% tham số. Do các baseline chỉ phục dựng một lần chạy và không được tinh chỉnh riêng cho bộ dữ liệu này, Bảng 1 nên được hiểu là tính cạnh tranh dưới một quy trình chung, chứ không phải xếp hạng dứt khoát bản thân các kiến trúc.

**Bảng 1. Độ chính xác hai kịch bản, F1-macro và số tham số trên bộ dữ liệu ớt.** *(Dòng 1 là trung bình 3 seed, tốt nhất 99,20%; các dòng còn lại là một lần phục dựng theo cùng quy trình; mỗi họ mô hình chỉ giữ biến thể chính xác cao nhất.)*

| Mô hình | Acc Baseline (%) | Acc Augmented (%) | F1-macro (Aug) | Tham số |
|---|---|---|---|---|
| **ChiliEdgeNet** | **98,57** | **98,93** | **0,9896** | **835.188** |
| RTR_Lite_MobileNet [5] | 97,32 | 98,12 | 0,9821 | 1.032.568 |
| GrapeLeafNet [13] | 91,15 | 97,59 | 0,9769 | 5.308.035 |
| PMVT-XS [6] | 82,31 | 96,25 | 0,9644 | 2.367.515 |
| ResNet-50 [11] | 95,98 | 95,71 | 0,9586 | 23.597.957 |
| EfficientNetB0 [11] | 94,37 | 94,37 | 0,9463 | 4.055.976 |
| TrIncNet [3] | 80,70 | 90,62 | 0,9092 | 7.186.661 |
| InceptionV3 + SVM [14] | 93,83 | 90,35 | 0,9069 | 25.112.264 |
| Meta-Ensemble [1] | 88,74 | 88,74 | 0,8908 | 1.252.638 |
| CustomMNetV3L [12] | 87,67 | 86,86 | 0,8639 | 3.275.909 |
| ULEN [8] | 93,03 | 85,52 | 0,8603 | 28.069 |
| MaizeFormerX [2] | 79,89 | 82,04 | 0,8185 | 3.553.061 |
| AlexNet [11] | 85,52 | 77,75 | 0,7747 | 46.767.493 |
| Lite-MDC [7] | 68,10 | 76,68 | 0,7658 | 2.288.965 |
| Baseline CNN [11] | 71,05 | 76,68 | 0,7735 | 51.476.549 |
| ViT [15] | 72,39 | 73,99 | 0,7472 | 50.013.061 |
| MRW-CNN [4] | 74,26 | 73,73 | 0,7377 | 797.413 |
| VGG19 + SVM [14] | 80,97 | 71,05 | 0,7081 | 20.024.384 |
| PDLC-ViT [10] | 74,26 | 70,78 | 0,7054 | 17.547.269 |
| LDI-NET [9] | 70,78 | 68,63 | 0,6839 | 8.798.597 |

<!-- SBS -->
**Phân tích lỗi.** Trên 373 ảnh test (augmented), mô hình chỉ sai 3 ảnh (Hình 1), cả ba đều rơi vào **ranh giới thị giác dễ nhầm** `leaf_spot`/`yellow_leaf`/`leaf_curl` (triệu chứng vàng/nhăn chồng lấn), đúng chỗ mắt người cũng phân vân.

![Hình 1. Ma trận nhầm lẫn của mô hình đề xuất trên tập test (kịch bản augmented).](assets/tiny_cm_s2.png)
<!-- /SBS -->

### 4.3. Phân tích ablation

Để xác định thành phần nào tạo ra độ chính xác, nghiên cứu dùng ablation **hai mức** trả lời hai câu hỏi khác nhau.

**Mức 1 - knock-out tại suy luận.** Trên mô hình *đã huấn luyện đầy đủ*, từng khối được thay bằng ánh xạ đồng nhất rồi đo lại accuracy trên 373 ảnh test *mà không huấn luyện lại*: bỏ khối Tiny Transformer khiến độ chính xác sụp xuống 54,16% (−44,77 pp) so với Triplet Attention (−2,68 pp) và RES_Block (−0,27 pp), cho thấy mức **phụ thuộc** rất nặng nhưng chưa phải đóng góp accuracy độc lập.

**Mức 2 - retrain-ablation (chuẩn).** Mỗi biến thể do đó được **huấn luyện lại từ đầu** (bỏ hẳn khối tương ứng) trên cùng kịch bản, seed và số epoch (Bảng 2) để lấy con số đóng góp thực. Kết quả **khác hẳn** Mức 1: mọi biến thể đều đạt 367-369/373 ảnh đúng, chênh tối đa hai ảnh, nằm gọn trong khoảng nhiễu (bản `full` train lại chỉ đạt 98,66%, tức dao động run-to-run còn *lớn hơn* khác biệt giữa các biến thể). Đáng chú ý, bỏ hẳn khối Transformer không làm giảm mà còn nhỉnh hơn một ảnh (98,93%, chỉ 719.860 tham số); bản CNN thuần train lại tự học bù.

**Bảng 2. Mức 2 - retrain-ablation: huấn luyện lại từng biến thể từ đầu (kịch bản augmented).**

| Biến thể | Accuracy (%) | Đúng/373 | Tham số |
|---|---|---|---|
| Đầy đủ | 98,66 | 368/373 | 835.188 |
| Bỏ Tiny Transformer | 98,93 | 369/373 | 719.860 |
| Bỏ Triplet Attention | 98,39 | 367/373 | 834.888 |
| Bỏ RES_Block | 98,93 | 369/373 | 834.929 |
| Bỏ cả hai khối chú ý CNN | 98,93 | 369/373 | 834.629 |

Hai mức bổ trợ nhau, nhưng chỉ Mức 2 đáng tin cho kết luận về đóng góp: trên bộ dữ liệu gần bão hòa này (accuracy test ~98,9%), đóng góp accuracy của không thành phần đơn lẻ nào tách bạch được khỏi nhiễu giữa các lần chạy, và bản CNN thuần train lại thậm chí nhỉnh hơn bản đầy đủ đúng một ảnh. Chúng tôi báo cáo điều này minh bạch thay vì thổi phồng — một lời cảnh báo rằng các mức cải thiện một-seed trên những benchmark bệnh cây gần bão hòa có thể không trụ được khi chạy lặp. Do đó mức +0,36 pp so với mô hình gốc được quy cho **tổng thể thiết kế lại** (điểm cắt xương sống, lớp `reduce`, và công thức huấn luyện), không phải một khối riêng lẻ. Dù vậy chúng tôi vẫn giữ khối Transformer như một lựa chọn thiết kế có chủ đích: nó thêm một luồng suy luận toàn cục với khoảng 115K tham số, không làm thay đổi accuracy ở đây nhưng để dư địa cho các bộ dữ liệu khó hơn với triệu chứng thực sự phi cục bộ — một giả thuyết chúng tôi để lại cho kiểm chứng tương lai.

## 5. Diễn giải mô hình

### 5.1. AI giải thích được (XAI)

Độ chính xác cao chưa đủ để tin một mô hình, vì nó có thể bám vào manh mối giả như phông nền. Chúng tôi đối chiếu chéo hai kỹ thuật XAI thuộc **hai nhóm cơ chế độc lập**: **Grad-CAM** (dựa trên gradient, nhánh CNN) [21] và **Attention Rollout** (dựa trên chú ý, khối Transformer) [22]. Cả hai cùng khoanh vào vùng triệu chứng bệnh và bỏ qua nền (Hình 2-3): Grad-CAM tập trung vào mô bệnh (vết thối với thán thư, cụm đốm với đốm lá, vùng úa vàng với vàng lá), còn Attention Rollout dồn chú ý vào trung tâm lá/quả. Sự đồng thuận giữa hai cơ chế khác nhau là bằng chứng rằng độ chính xác phản ánh đặc trưng bệnh có thật, không phải ảo ảnh của riêng một kỹ thuật.

<!-- IMG2 -->
![Hình 2. Grad-CAM cho năm lớp bệnh (trên: ảnh gốc; dưới: heatmap chồng lên). Nhánh CNN tập trung vào mô bệnh và bỏ qua nền.](assets/xai_gradcam.png)

![Hình 3. Attention Rollout của khối Tiny Transformer, chú ý dồn vào trung tâm đối tượng (lá/quả), bỏ qua nền.](assets/xai_attn_rollout.png)
<!-- /IMG2 -->


### 5.2. Đối chiếu với một LLM thị giác

Như một đối chứng độc lập, một LLM đa phương thức tổng quát (Gemini 3.1 Flash Lite) phân loại thẳng ảnh gốc ở chế độ zero-shot; đây không phải so sánh ngang hàng (LLM chưa fine-tune, mô hình đề xuất chuyên biệt). Trên mẫu **300 ảnh** (ngẫu nhiên cố định seed, cân bằng lớp), mô hình đề xuất đạt **99,00% (297/300)** so với **78,67% (236/300)** của LLM, nhanh hơn **~92 lần** (22,9 ms/ảnh trên CPU cục bộ so với 2.117 ms trung vị mỗi lượt gọi API, đã bao gồm độ trễ mạng vốn có của mọi LLM đám mây; Bảng 3). Lỗi của LLM dồn về `yellow_leaf`: `leaf_curl` bị nhầm thành `yellow_leaf` tới 40/64 ảnh, đúng ranh giới mà mô hình đề xuất cũng dễ nhầm (mục 4.2). LLM giữ ưu thế zero-shot/diễn giải ngôn ngữ, nhưng mô hình chuyên biệt thắng rõ: chính xác hơn, độ trễ thấp hơn, chi phí thấp hơn.

**Bảng 3. So sánh mô hình đề xuất với Gemini 3.1 Flash Lite trên mẫu 300 ảnh test.**

| Hệ thống | Accuracy | Latency/ảnh |
|---|---|---|
| **ChiliEdgeNet (CPU cục bộ)** | **99,00%** | **22,9 ms** |
| Gemini 3.1 Flash Lite | 78,67% | 2.117 ms (trung vị) |

## 6. Kết luận

Bài báo đề xuất ChiliEdgeNet, một mô hình lai CNN-Transformer dưới một triệu tham số cho nhận diện bệnh cây ớt, chạy hoàn toàn offline trên CPU (3,3 MB, 22,9 ms/ảnh), đạt độ chính xác dẫn đầu (98,93% trung bình ba seed; tốt nhất 99,20%) với ít hơn khoảng 19% tham số so với mô hình gốc; ablation hai mức báo cáo minh bạch quy mức cải thiện cho tổng thể thiết kế lại chứ không phải một thành phần đơn lẻ. Hướng phát triển gồm kiểm thử chéo nhiều cây trồng, đo độ trễ/bộ nhớ trên thiết bị biên vật lý sau lượng tử hóa/cắt tỉa, và ablation nhiều seed trên dữ liệu khó hơn nơi đặc trưng toàn cục có thể đóng góp rõ hơn.

## References

[1] R. Maurya, S. Mahapatra, and L. Rajput, "A lightweight meta-ensemble approach for plant disease detection suitable for IoT-based environments," *IEEE Access*, vol. 12, pp. 28096-28108, 2024. DOI: 10.1109/ACCESS.2024.3367443.

[2] M. M. Rahman et al., "MaizeFormerX: A lightweight vision transformer with cross-scale attention for explainable maize leaf disease diagnosis," *Scientific Reports*, 2026. DOI: 10.1038/s41598-026-44550-0.

[3] P. Gole, P. Bedi, S. Marwaha, M. A. Haque, and C. K. Deb, "TrIncNet: A lightweight vision transformer network for identification of plant diseases," *Frontiers in Plant Science*, vol. 14, art. no. 1221557, 2023. DOI: 10.3389/fpls.2023.1221557.

[4] D. S. Joseph, P. M. Pawar, and K. Chakradeo, "Real-time plant disease dataset development and detection of plant disease using deep learning," *IEEE Access*, vol. 12, pp. 16310-16333, 2024. DOI: 10.1109/ACCESS.2024.3358333.

[5] S. Duhan, P. Gulia, N. S. Gill, and E. Narwal, "RTR_Lite_MobileNetV2: A lightweight and efficient model for plant disease detection and classification," *Current Plant Biology*, vol. 42, art. no. 100459, 2025. DOI: 10.1016/j.cpb.2025.100459.

[6] G. Li, Y. Wang, Q. Zhao, P. Yuan, and B. Chang, "PMVT: A lightweight vision transformer for plant disease identification on mobile devices," *Frontiers in Plant Science*, vol. 14, art. no. 1256773, 2023. DOI: 10.3389/fpls.2023.1256773.

[7] S. Bhagat, M. Kokare, V. Haswani, P. Hambarde, T. Taori, P. H. Ghante, and D. K. Patil, "Advancing real-time plant disease detection: A lightweight deep learning approach and novel dataset for pigeon pea crop," *Smart Agricultural Technology*, vol. 7, art. no. 100408, 2024. DOI: 10.1016/j.atech.2024.100408.

[8] B. Wang, C. Zhang, Y. Li, C. Cao, D. Huang, and Y. Gong, "An ultra-lightweight efficient network for image-based plant disease and pest infection detection," *Precision Agriculture*, vol. 24, pp. 1836-1861, 2023. DOI: 10.1007/s11119-023-10020-0.

[9] B. Yang et al., "A novel plant type, leaf disease and severity identification framework using CNN and transformer with multi-label method," *Scientific Reports*, vol. 14, art. no. 11664, 2024. DOI: 10.1038/s41598-024-62452-x.

[10] S. Hemalatha and J. J. B. Jayachandran, "A multitask learning-based vision transformer for plant disease localization and classification," *International Journal of Computational Intelligence Systems*, vol. 17, art. no. 188, 2024. DOI: 10.1007/s44196-024-00597-3.

[11] U. Mishra, A. Pandey, Logeswari G, and Tamilarasi K, "Deep learning-based disease detection in potato and mango leaves: A comparative study of CNN, AlexNet, ResNet, and EfficientNet," *Scientific Reports*, 2025. DOI: 10.1038/s41598-025-32607-5.

[12] J. Rahaman, P. Paul, A. Chowdhury, and M. Quamruzzaman, "A customized MobileNetV3Large-based deep learning framework for plant disease detection," *Discover Artificial Intelligence*, vol. 6, art. no. 110, 2026. DOI: 10.1007/s44163-025-00733-8.

[13] Karthik, R. Menaka, M. S. Kathiresan, and M. Anirudh, "GrapeLeafNet: A dual-track feature fusion network with Inception-ResNet and Shuffle-Transformer for accurate grape leaf disease identification," *IEEE Access*, vol. 12, pp. 19612-19624, 2024. DOI: 10.1109/ACCESS.2024.3361044.

[14] R. Sujatha, S. Krishnan, J. M. Chatterjee, and A. H. Gandomi, "Advancing plant leaf disease detection integrating machine learning and deep learning," *Scientific Reports*, vol. 15, art. no. 11552, 2025. DOI: 10.1038/s41598-024-72197-2.

[15] M. Ali, S. Mouatassim, M. El Haji, and J. Benhra, "Plant disease detection using vision transformers," *International Journal of Electrical and Computer Engineering (IJECE)*, vol. 15, no. 2, pp. 2334-2344, 2025. DOI: 10.11591/ijece.v15i2.pp2334-2344.

[16] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen, "MobileNetV2: Inverted residuals and linear bottlenecks," in *Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR)*, 2018, pp. 4510-4520. DOI: 10.1109/CVPR.2018.00474.

[17] D. Misra, T. Nalamada, A. U. Arasanipalai, and Q. Hou, "Rotate to attend: Convolutional triplet attention module," in *Proc. IEEE Winter Conf. Appl. Comput. Vis. (WACV)*, 2021, pp. 3139-3148. DOI: 10.1109/WACV48630.2021.00318.

[18] J. Su, Y. Lu, S. Pan, A. Murtadha, B. Wen, and Y. Liu, "RoFormer: Enhanced transformer with rotary position embedding," *Neurocomputing*, vol. 568, art. no. 127063, 2024. DOI: 10.1016/j.neucom.2023.127063.

[19] J. Ainslie, J. Lee-Thorp, M. de Jong, Y. Zemlyanskiy, F. Lebron, and S. Sanghai, "GQA: Training generalized multi-query transformer models from multi-head checkpoints," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2023, pp. 4895-4901. DOI: 10.18653/v1/2023.emnlp-main.298.

[20] B. Zhang and R. Sennrich, "Root mean square layer normalization," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2019. [Online]. Available: https://arxiv.org/abs/1910.07467.

[21] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in *Proc. IEEE Int. Conf. Comput. Vis. (ICCV)*, 2017, pp. 618-626. DOI: 10.1109/ICCV.2017.74.

[22] S. Abnar and W. Zuidema, "Quantifying attention flow in transformers," in *Proc. Annu. Meeting Assoc. Comput. Linguistics (ACL)*, 2020, pp. 4190-4197. DOI: 10.18653/v1/2020.acl-main.385.

[23] "ChiliEdge-DS: Chili Pepper Leaf Disease Dataset," Kaggle, 2026. [Online]. Available: https://www.kaggle.com/datasets/tminhhi/ot-21-06.
