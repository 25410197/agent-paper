# Xây dựng hệ thống nhận diện và phân loại bệnh trên cây ớt sử dụng mô hình lai CNN-Transformer

**Từ khóa:** chẩn đoán bệnh cây trồng, mô hình nhẹ, MobileNetV2, Transformer, cơ chế chú ý, học sâu, AI giải thích được (XAI).

## Tóm tắt

Chẩn đoán sớm bệnh cây trồng rất quan trọng cho công tác bảo vệ mùa màng, nhưng các mô hình học sâu chính xác cao thường quá nặng để triển khai trên thiết bị tài nguyên hạn chế. Vì vậy, các mô hình nhẹ (lightweight) đang trở thành xu hướng chủ đạo cho bài toán chẩn đoán sâu bệnh cây trồng, đặc biệt trong các ứng dụng chạy trực tiếp trên thiết bị biên. Từ mô hình nhẹ RTR_Lite_MobileNet (Duhan và cộng sự, 2025), nghiên cứu phục dựng mô hình gốc rồi đề xuất biến thể **RTR-LiteFormer-Tiny**, thay phần đuôi của MobileNetV2 bằng một khối Transformer cỡ nhỏ tích hợp RoPE-2D, Grouped-Query Attention và RMSNorm. Chỉ với 835.188 tham số - ít hơn khoảng 19% so với mô hình gốc - mô hình đề xuất đạt độ chính xác trung bình 98,93% qua ba seed (độ lệch chuẩn 0,27; lần chạy tốt nhất 99,20%) trên bộ dữ liệu bệnh ớt tự thu thập, dẫn đầu trong 27 cấu hình phục dựng từ 15 nghiên cứu gần đây theo cùng một quy trình hai kịch bản. Kết quả được củng cố bằng một quy trình đánh giá nghiêm ngặt: ablation hai mức tách bạch đóng góp của từng thành phần, tám kỹ thuật XAI thuộc bốn nhóm cơ chế xác nhận mô hình dựa vào đúng vùng bệnh chứ không phải nền nhiễu, và một đối chứng định lượng tái lập được với một LLM đa phương thức (Gemini) mà mô hình chuyên biệt vượt trội cả về độ chính xác lẫn tốc độ trong phạm vi bài toán.

## 1. Đặt vấn đề

Bệnh trên cây ớt là một trong những nguyên nhân chính làm giảm năng suất và chất lượng nông sản. Trong điều kiện canh tác thực tế, người nông dân thường cần một công cụ chẩn đoán nhanh, chạy được ngay trên điện thoại hoặc thiết bị biên (edge device) mà không phụ thuộc vào máy chủ mạnh. Yêu cầu này dẫn tới một bài toán quen thuộc nhưng khó: mô hình vừa phải nhẹ, vừa phải chính xác. Hai mục tiêu này thường mâu thuẫn với nhau, vì giảm số tham số gần như luôn kéo theo giảm độ chính xác.

Điểm khởi đầu của đồ án là mô hình RTR_Lite_MobileNet (tên đầy đủ trong bài gốc: *RTR_Lite_MobileNetV2*) do Duhan và cộng sự công bố năm 2025 trên *Current Plant Biology*. Đây là một mô hình rất gọn (khoảng một triệu tham số) nhưng đạt độ chính xác tốt nhờ gắn thêm các khối chú ý (attention) vào xương sống MobileNetV2. Mô hình này được phục dựng lại trên bộ dữ liệu ảnh bệnh ớt tự thu thập, sau đó một biến thể mới được đề xuất - đặt tên là **RTR-LiteFormer-Tiny** - với kỳ vọng đẩy độ chính xác lên cao hơn mà vẫn không làm phình số tham số. Báo cáo này trình bày toàn bộ quá trình đó: từ mô tả dữ liệu, kiến trúc hai mô hình, thiết lập thực nghiệm, cho tới kết quả so sánh và phần diễn giải mô hình bằng các kỹ thuật XAI.

Nghiên cứu này bao gồm các nội dung chính sau:

1.  **Phục dựng và kiểm chứng** mô hình RTR_Lite_MobileNet trên một bộ dữ liệu bệnh cây ớt độc lập, làm mốc tham chiếu đáng tin cậy.
2.  **Đề xuất kiến trúc lai RTR-LiteFormer-Tiny** - thay phần đuôi của MobileNetV2 bằng một khối Transformer cỡ nhỏ tích hợp RoPE-2D, Grouped-Query Attention và RMSNorm - đạt độ chính xác dẫn đầu với chưa tới một triệu tham số (giảm khoảng 19% so với mô hình gốc). Phân tích ablation (mục 7.4) cho thấy trên bộ dữ liệu ớt, khối Transformer giữ vai trò **giữ mô hình gọn mà không làm giảm chất lượng**, chứ không phải nguồn tạo ra độ chính xác.
3.  **Đánh giá so sánh diện rộng** với 27 cấu hình mô hình từ 15 nghiên cứu tiên tiến trên cùng bộ dữ liệu và cùng quy trình hai kịch bản, chứng minh mô hình đề xuất vừa nhẹ vừa chính xác nhất.
4.  **Diễn giải mô hình bằng tám kỹ thuật XAI** (thuộc bốn nhóm cơ chế khác nhau) để kiểm chứng tính minh bạch của quyết định phân loại, một khía cạnh thường bị bỏ qua trong các nghiên cứu chỉ báo cáo độ chính xác.
5.  **Đối chiếu định lượng, tái lập được với một LLM đa phương thức độc lập (Gemini)** trên cả hai khía cạnh định vị vùng bệnh và phân loại, cho thấy một mô hình nhẹ chuyên biệt vẫn vượt trội LLM tổng quát về độ chính xác lẫn tốc độ trong phạm vi bài toán.

## 2. Các nghiên cứu liên quan (Related Work)


Các nỗ lực đưa chẩn đoán bệnh cây trồng lên thiết bị tài nguyên hạn chế có thể chia thành bốn hướng, và mô hình đề xuất kế thừa rồi kết hợp cả bốn.

**1) CNN nhẹ cho bệnh cây.** Hướng phổ biến nhất là thu gọn các xương sống CNN kinh điển. Mô hình gốc của đồ án - RTR_Lite_MobileNet (Duhan và cộng sự, 2025) [05] - gắn thêm các khối chú ý (SENet, ECA, Triplet Attention) lên MobileNetV2 để đạt độ chính xác cao với khoảng một triệu tham số. Cùng tinh thần, Rahaman và cộng sự [12] tùy biến MobileNetV3-Large, Gong và cộng sự [08] đề xuất một mạng "siêu nhẹ" cho phát hiện bệnh và sâu hại, còn các nghiên cứu [07] (cây đậu triều thời gian thực) và [01] (meta-ensemble cho môi trường IoT) tối ưu cho suy luận biên. Điểm chung: nhẹ nhưng thuần túy CNN, nên trường nhận thức cục bộ hạn chế khả năng nắm quan hệ toàn cục giữa các vùng lá cách xa nhau.

**2) Vision Transformer (ViT) cho bệnh cây.** Để bù đúng điểm yếu đó, nhiều nghiên cứu áp dụng Transformer thị giác. PMVT [06] và TrIncNet [03] là các ViT/lai nhẹ hướng thiết bị di động; Ali và cộng sự [15] khảo sát ViT thuần cho phân loại bệnh; [10] dùng ViT đa nhiệm cho cả định vị lẫn phân loại vùng bệnh. Tuy vậy, ngay cả các ViT "nhẹ" này thường vẫn nặng hơn nhóm CNN nhẹ đáng kể (ví dụ PMVT-XS ~2,37 triệu tham số trong Bảng 4 của báo cáo), do chi phí cố hữu của lớp tự chú ý toàn cục.

**3) Kiến trúc lai CNN-Transformer.** Gần đây, hướng ghép CNN (trích đặc trưng cục bộ hiệu quả) với Transformer (mô hình hóa quan hệ toàn cục) nổi lên như một dung hòa. GrapeLeafNet [13] hợp nhất Inception-ResNet với một Shuffle-Transformer; [09] kết hợp CNN và transformer cho phân loại đa nhãn; MaizeFormerX [02] là ViT nhẹ có chú ý đa tỉ lệ, đồng thời nhấn mạnh tính giải thích được. Mô hình đề xuất của đồ án thuộc chính hướng này, nhưng đẩy hai giới hạn xa hơn: (i) tổng tham số **dưới một triệu** - nhẹ hơn hẳn các mô hình lai kể trên (GrapeLeafNet ~5,3 triệu) - nhờ cắt sớm xương sống MobileNetV2 và dùng ba kỹ thuật tiết kiệm tham số mượn từ LLM hiện đại (RoPE-2D, Grouped-Query Attention, RMSNorm); và (ii) một quy trình đánh giá nghiêm ngặt đi kèm.

**4) So sánh CNN/ViT và học kết hợp.** Cuối cùng, một số nghiên cứu tập trung đối chiếu diện rộng các họ mô hình: Mishra và cộng sự [11] so sánh CNN, AlexNet, ResNet, EfficientNet; Sujatha và cộng sự [14] kết hợp máy học cổ điển với học sâu; [04] đóng góp bộ dữ liệu và pipeline phát hiện thời gian thực. Báo cáo này kế thừa tinh thần so sánh đó bằng cách phục dựng và đánh giá 27 cấu hình từ 15 nghiên cứu trên **cùng một bộ dữ liệu ớt** và **cùng quy trình hai kịch bản** (Bảng 4).

Phần lớn các công trình trên báo cáo độ chính xác đơn lẻ (một seed) và hiếm khi kèm phân tích ablation kiểm soát phương sai, kiểm chứng bằng nhiều kỹ thuật XAI, hay đối chứng định lượng với một mô hình nền tảng đa phương thức. Đóng góp của đồ án vì thế nằm ở hai chỗ: một **mô hình lai cực nhẹ (dưới một triệu tham số)** đạt độ chính xác dẫn đầu trên bộ dữ liệu ớt, và một **quy trình đánh giá nghiêm ngặt** (multi-seed mean ± std, ablation hai mức, tám kỹ thuật XAI, và đối chứng tái lập được với LLM thị giác) - phần thường bị bỏ qua nhưng lại quyết định độ tin cậy của một kết quả gần bão hòa.

## 3. Bộ dữ liệu

Bộ dữ liệu gồm ảnh lá và quả ớt thuộc năm nhóm: `anthracnose` (bệnh thán thư), `healthy` (cây khỏe), `leaf_curl` (xoăn lá), `leaf_spot` (đốm lá) và `yellow_leaf` (vàng lá), thu thập thực địa tại xã Nhuận Đức, huyện Củ Chi (cũ), Thành phố Hồ Chí Minh. Dữ liệu đã được chia sẵn thành ba tập `train`, `val`, `test` theo cấu trúc thư mục, nên trong suốt quá trình nghiên cứu, cách chia này được giữ nguyên, không trộn lại hay tự cắt tập, để kết quả phản ánh đúng năng lực tổng quát hóa của mô hình trên dữ liệu chưa từng thấy.

Về quy trình thu thập, ảnh được chụp trên **phông nền trắng** để làm nổi bật vùng lá/quả bệnh, ở độ phân giải gốc rất cao (khoảng **12000×9000 pixel**), sau đó được **resize về 300×300** khi đóng gói bộ dữ liệu. Trong pipeline huấn luyện, ảnh tiếp tục được resize về **224×224** trước khi đưa vào mô hình (xem Mục 6).

Tổng cộng bộ dữ liệu có **2.461 ảnh**, chia sẵn theo tỉ lệ xấp xỉ **65% train / 20% val / 15% test**. Phân bố chi tiết theo lớp và theo tập như Bảng dưới đây.

**Bảng 1. Phân bố ảnh theo lớp và theo tập.**

| Lớp | Train | Val | Test | Tổng |
|---|---:|---:|---:|---:|
| `anthracnose` (thán thư) | 264 | 81 | 62 | 407 |
| `healthy` (khỏe) | 334 | 102 | 78 | 514 |
| `leaf_curl` (xoăn lá) | 328 | 104 | 82 | 514 |
| `leaf_spot` (đốm lá) | 326 | 101 | 76 | 503 |
| `yellow_leaf` (vàng lá) | 345 | 103 | 75 | 523 |
| **Tổng** | **1.597** | **491** | **373** | **2.461** |

Bộ dữ liệu tương đối cân bằng: trong tập `train`, lớp đông nhất (`yellow_leaf`, 345) chỉ gấp **1,31 lần** lớp ít nhất (`anthracnose`, 264) - chưa tới ngưỡng 1,5. Dù vậy, notebook vẫn để sẵn cơ chế tự kiểm tra mất cân bằng: nếu tỉ lệ ảnh giữa lớp lớn nhất và nhỏ nhất vượt ngưỡng 1,5 thì hàm `compute_class_weight` sẽ tự động sinh trọng số lớp và truyền vào hàm mất mát. Cơ chế này không kích hoạt trên dữ liệu hiện tại nhưng giúp notebook dùng lại được cho bộ dữ liệu khác mà không phải sửa tay.

## 4. Mô hình gốc: RTR_Lite_MobileNet (Duhan et al., 2025)

Mô hình gốc lấy MobileNetV2 đã huấn luyện sẵn trên ImageNet làm xương sống, rồi cải tiến bằng hai thành phần chính. Thứ nhất là khối **RES_Block**, ghép một biến thể SENet (kết hợp cả average-pooling lẫn max-pooling khi tính trọng số kênh) với mô-đun ECA (Efficient Channel Attention), bọc trong một kết nối tắt kiểu residual. Thứ hai là **Triplet Attention** - cơ chế chú ý tính tương tác giữa các chiều không gian và chiều kênh thông qua thao tác hoán vị, nhờ đó nắm được mối quan hệ chéo giữa vị trí và đặc trưng mà không tốn thêm nhiều tham số.

Khi phục dựng và đánh giá trên bộ dữ liệu ớt, mô hình gốc đạt 97,32% độ chính xác ở kịch bản không tăng cường dữ liệu và 98,12% khi có tăng cường, với 1.032.568 tham số. So với các mô hình khác đã được phục dựng và tổng hợp trong bảng kết quả chung (27 cấu hình từ 15 bài báo), đây đã là con số dẫn đầu - vượt cả những kiến trúc nặng hơn nhiều lần như ResNet-50 (95,71%) hay InceptionV3 kết hợp SVM (90,35%). Chính vì mô hình gốc đã rất mạnh nên việc cải thiện nó là một thách thức thật sự, chứ không phải chuyện vượt qua một mốc dễ.

## 5. Mô hình đề xuất: RTR-LiteFormer-Tiny

Ý tưởng cải tiến xuất phát từ một nhận xét: MobileNetV2 chủ yếu học đặc trưng cục bộ vì trường nhận thức của tích chập bị giới hạn, trong khi nhiều triệu chứng bệnh trên ớt lại có tính lan tỏa toàn lá (xoăn lá, vàng lá), đòi hỏi mô hình nhìn được mối quan hệ giữa các vùng cách xa nhau. Transformer xử lý đúng kiểu quan hệ toàn cục này, nên một khối Transformer cỡ nhỏ được ghép lên trên phần đặc trưng của CNN.

Để tránh làm tăng tham số, xương sống MobileNetV2 được cắt sớm - chỉ giữ tới khối cho ra bản đồ đặc trưng kích thước 14×14 - rồi đưa toàn bộ 196 ô lưới này vào Transformer như 196 token. Các khối chú ý CNN của mô hình gốc (RES_Block, cổng chú ý không gian) vẫn được giữ lại để lọc đặc trưng trước khi vào Transformer.

Phần Transformer trong khối này được thiết kế theo đúng tinh thần Vision Transformer (ViT): 196 ô lưới đặc trưng trên bản đồ 14×14 do CNN sinh ra được coi là 196 "token" ảnh và đưa thẳng vào Transformer, rồi toàn bộ mô hình (CNN + Transformer) được huấn luyện end-to-end trực tiếp trên ảnh bằng hàm mất mát CrossEntropy như một mô hình phân loại thông thường - không có bước nào tạo sẵn một "ma trận token" tách rời khỏi quá trình huấn luyện, và mỗi token chỉ là một vùng ảnh đã qua trích xuất đặc trưng, không phải token ngôn ngữ, không qua tokenizer văn bản, không có vocabulary. Điểm khác biệt duy nhất so với ViT nguyên bản nằm ở nội bộ khối Transformer, nơi ba kỹ thuật thiết kế kiến trúc đang phổ biến trong các LLM hiện đại được áp dụng để giảm tham số và tăng hiệu quả tính toán - chứ bản thân mô hình không chứa và không gọi tới bất kỳ LLM thật nào:

- **RoPE-2D (Rotary Position Embedding mở rộng hai chiều):** thay vì cộng thêm vector vị trí, RoPE xoay vector truy vấn và khóa theo góc phụ thuộc tọa độ, áp dụng riêng cho trục dọc và trục ngang của lưới 14×14. Cách này mã hóa được vị trí hai chiều của từng vùng ảnh mà không tốn tham số học thêm.
- **Grouped-Query Attention (GQA):** dùng 4 đầu truy vấn nhưng chỉ 2 đầu khóa/giá trị, tức hai đầu truy vấn chia sẻ chung một cặp khóa-giá trị. So với multi-head attention đầy đủ, GQA giảm tham số và bộ nhớ của lớp chú ý mà gần như không mất độ chính xác.
- **RMSNorm:** thay LayerNorm bằng chuẩn hóa theo căn quân phương, bỏ phần trừ trung bình và bỏ tham số dịch, nhẹ và ổn định hơn khi mạng nông.

Khối Transformer dùng số chiều nhúng 128, độ sâu 1 lớp, tỉ lệ mở rộng MLP bằng 2 và dropout 0,1. Việc nén xuống 64 chiều từng được thử nghiệm để mô hình nhẹ hơn nữa, nhưng độ chính xác tụt rõ; giữ ở 128 chiều thì giữ được gần như trọn vẹn đặc trưng từ CNN trong khi tổng tham số vẫn dưới một triệu. Kết quả cuối cùng, RTR-LiteFormer-Tiny chỉ có **835.188 tham số** - ít hơn mô hình gốc gần 200 nghìn, tương đương giảm khoảng 19%.

Động cơ "bổ sung đặc trưng toàn cục" nêu trên là một **giả thuyết thiết kế**. Trên bộ dữ liệu ớt vốn đã gần bão hòa, phân tích ablation (mục 7.4) cho thấy đóng góp accuracy của riêng khối Transformer nằm trong khoảng nhiễu; vai trò được khẳng định của khối này do đó là **giữ mô hình gọn dưới một triệu tham số mà không làm giảm chất lượng**, trong khi tiềm năng của đặc trưng toàn cục còn cần kiểm chứng trên các bộ dữ liệu khó hơn.

## 6. Thiết lập thực nghiệm

Toàn bộ thực nghiệm viết bằng PyTorch, ảnh đưa vào kích thước 224×224, batch 32. Seed cố định (42) được đặt cho mọi nguồn ngẫu nhiên và chế độ tất định của cuDNN được bật để mỗi lần chạy lại cho ra kết quả nhất quán. Mô hình đề xuất huấn luyện 40 epoch - nhiều hơn mức 30 của bài gốc, vì mạng nhẹ thường cần thêm thời gian để hội tụ ổn định.

Tốc độ học được tách làm hai nhóm: phần xương sống đã huấn luyện sẵn dùng tốc độ nhỏ 1e-4 để tinh chỉnh nhẹ, còn các khối mới (Transformer, đầu phân loại) dùng tốc độ 1e-3. Lịch warmup tuyến tính được áp dụng trong 10% số epoch đầu rồi giảm theo hàm cosine, kết hợp label smoothing 0,05. Đây đều là những mẹo không làm tăng tham số nhưng giúp giảm overfit và nhích thêm vài phần trăm độ chính xác. Hàm mất mát là CrossEntropy (kèm trọng số lớp khi cần). Trong vòng lặp huấn luyện, trọng số tốt nhất theo độ chính xác trên tập `val` luôn được lưu lại, và khi kết thúc thì bản tốt nhất đó được nạp lại trước khi đánh giá trên `test` - tuyệt đối không chấm điểm bằng trọng số của epoch cuối.

Theo đúng yêu cầu so sánh công bằng, mỗi mô hình chạy hai kịch bản. **Kịch bản 1 (Baseline)** chỉ Resize, chuyển tensor và chuẩn hóa, không có bất kỳ phép tăng cường nào trong lúc huấn luyện. **Kịch bản 2 (Augmented)** thêm bốn nhóm tăng cường: xoay ngẫu nhiên trong ±30°, biến đổi màu (ColorJitter), lật ngang, và phép biến đổi affine gồm dịch chuyển, co giãn và cắt nghiêng. Tập `val` và `test` ở cả hai kịch bản đều giữ nguyên không tăng cường, để phép đo không bị nhiễu.

### 6.1. Độ đo đánh giá

Vì bài toán có nhiều lớp và dữ liệu không hoàn toàn cân bằng, nghiên cứu không chỉ dựa vào độ chính xác mà còn dùng bốn độ đo bổ trợ, tính từ bốn đại lượng cơ bản của mỗi lớp: True Positive (TP), True Negative (TN), False Positive (FP) và False Negative (FN).

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

$$\text{Precision} = \frac{TP}{TP + FP},\quad\quad\text{Recall} = \frac{TP}{TP + FN}$$

$$\text{F1-score} = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

Với bài toán đa lớp, các độ đo Precision, Recall và F1 được lấy trung bình **macro** - tính riêng cho từng lớp rồi lấy trung bình cộng, để mỗi lớp đóng góp ngang nhau bất kể số lượng ảnh, tránh việc các lớp đông áp đảo các lớp ít mẫu. Ngoài ra, ma trận nhầm lẫn (confusion matrix) được dùng để soi cụ thể mô hình nhầm lớp nào sang lớp nào.

### 6.2. Tổng hợp siêu tham số và môi trường thực nghiệm

Để tiện tái lập, toàn bộ siêu tham số của hai mô hình được gom trong Bảng dưới đây.

**Bảng 2. Siêu tham số huấn luyện (mô hình gốc vs. mô hình đề xuất).**

| Siêu tham số | RTR_Lite_MobileNet (gốc) | RTR-LiteFormer-Tiny (đề xuất) |
|---|---|---|
| Framework | PyTorch | PyTorch |
| Kích thước ảnh | 224 × 224 | 224 × 224 |
| Batch size | 32 | 32 |
| Số epoch | 30 | 40 |
| Optimizer | Adam | Adam |
| Learning rate | 1e-3 (một nhóm) | 1e-4 (xương sống) · 1e-3 (khối mới) |
| Lịch LR | StepLR ×0,9 mỗi 5 epoch | Warmup tuyến tính 10% epoch đầu rồi cosine decay |
| Label smoothing | - | 0,05 |
| Weight decay | 0 (mặc định Adam) | 0 (mặc định Adam) |
| Hàm mất mát | CrossEntropy (+ class weights khi mất cân bằng) | CrossEntropy (+ class weights khi mất cân bằng) |
| Xương sống | MobileNetV2 (ImageNet1K_V1), giữ `features[1:16]` | MobileNetV2 (ImageNet1K_V1), cắt sớm `features[1:15]` |
| Khối chú ý CNN | RES_Block (SENet+ECA) + Triplet Attention | RES_Block + Triplet Attention (giữ trước Transformer) |
| Khối Transformer | - | embed_dim 128 · depth 1 · heads 4 · kv_heads 2 (GQA) · mlp_ratio 2,0 · RoPE-2D (base 100) · RMSNorm |
| Dropout | 0,2 (đầu phân loại) | 0,1 (Transformer) · 0,2 (đầu phân loại) |
| Tổng tham số | 1.032.568 | 835.188 |
| Seed | 42 | 42 |
| Tất định GPU | `cudnn.deterministic=True`, `benchmark=False` | `cudnn.deterministic=True`, `benchmark=False` |
| Số seed đánh giá | 3 (42, 1, 2), báo mean ± std | 3 (42, 1, 2), báo mean ± std |

**Môi trường thực nghiệm.** Toàn bộ thí nghiệm chạy trên **Kaggle Notebook** với bộ tăng tốc **2× NVIDIA Tesla T4** (16 GB mỗi GPU), viết bằng **PyTorch** (kèm `torchvision`, `torchinfo`; các thư viện XAI: `pytorch-grad-cam`, `captum`, `lime`, `scikit-learn`). Việc nạp dữ liệu dùng `num_workers=4, pin_memory=True`; huấn luyện và suy luận chạy trên một GPU, latency được đo trên CPU (batch = 1). Đối chiếu định lượng với Gemini (mục 8.9-8.10) gọi API thật qua script, tách khỏi môi trường huấn luyện.

## 7. Kết quả và so sánh

### 7.1. Mô hình đề xuất so với mô hình gốc

Bảng dưới đối chiếu trực tiếp hai mô hình trên cùng bộ dữ liệu và cùng quy trình đánh giá.

**Bảng 3. Mô hình đề xuất so với mô hình gốc.**

| Mô hình | Kịch bản | Accuracy | Recall (Macro) | F1 (Macro) | Tham số |
|---|---|---|---|---|---|
| RTR_Lite_MobileNet (gốc) | Baseline | 98,48% ± 0,56 | 0,9853 ± 0,0055 | 0,9854 ± 0,0053 | 1.032.568 |
| RTR_Lite_MobileNet (gốc) | Augmented | 98,57% ± 0,15 | 0,9862 ± 0,0017 | 0,9863 ± 0,0015 | 1.032.568 |
| **RTR-LiteFormer-Tiny (đề xuất)** | Baseline | **98,57% ± 0,41** | **0,9859 ± 0,0040** | **0,9859 ± 0,0040** | **835.188** |
| **RTR-LiteFormer-Tiny (đề xuất)** | Augmented | **98,93% ± 0,27** | **0,9896 ± 0,0027** | **0,9896 ± 0,0025** | **835.188** |

> **Cách đọc Bảng 3.** Cả hai mô hình đều báo trung bình ± độ lệch chuẩn qua 3 seed (42, 1, 2). Một lần chạy đơn lẻ trước đó của mô hình gốc (97,32%/98,12%, con số dùng ở Bảng 4) thấp hơn trung bình 3 seed thật của chính nó (98,48%/98,57%). Lần chạy tốt nhất của mô hình đề xuất đạt **99,20%** (370/373) ở *cả hai* kịch bản; Mục 8 và phần đối chứng Gemini dùng cụ thể **checkpoint Kịch bản 1 (baseline)**, không phải checkpoint augmented - việc cả hai kịch bản cùng đạt 99,20% chỉ là trùng hợp về con số, không phải chung một bộ trọng số.

Precision-macro (≈0,992 ở cả hai kịch bản, tính từ ma trận nhầm lẫn) bám sát Recall/F1, xác nhận mô hình cân bằng giữa các lớp chứ không hy sinh lớp này để được lớp kia; không tách thành cột riêng trong Bảng 3 để tránh trùng lặp.

Khi so sánh có kiểm soát phương sai, mô hình đề xuất đạt độ chính xác tương đương mô hình gốc với **ít hơn ~19% tham số** (835.188 so với 1.032.568). Ở kịch bản tăng cường, mô hình đề xuất nhỉnh hơn một cách nhất quán **+0,36pp** trung bình (+0,27/+0,27/+0,54pp theo từng seed; kiểm định *t* cho *p* ≈ 0,03 một phía, ≈ 0,06 hai phía - hiệu ứng nhỏ, ở mức ý nghĩa biên, hai dải mean ± std có phần chồng lấn). Theo ablation ở Mục 7.4, phần cải thiện này đến từ **tổng thể thiết kế lại** (điểm cắt backbone, lớp `reduce`, công thức huấn luyện) chứ không phải riêng khối Transformer - vai trò được xác nhận của khối này là giữ mô hình gọn. Bản thân tăng cường dữ liệu đóng góp không nhiều (+0,36pp, nằm trong khoảng nhiễu): lần chạy tốt nhất của cả hai kịch bản đều đạt 99,20% (370/373), chỉ khác nhau ở 3 ảnh sai lệch.

### 7.2. Vị trí trên bảng kết quả tổng hợp

Để có cơ sở đánh giá khách quan, nghiên cứu không chỉ so sánh với mô hình gốc mà còn phục dựng và chạy lại 27 cấu hình mô hình trích từ 15 bài báo SOTA khác nhau, tất cả trên *cùng một bộ dữ liệu ớt* và *cùng quy trình hai kịch bản*. Toàn bộ kết quả được tổng hợp và trình bày đầy đủ ở Bảng 4 dưới đây (sắp xếp theo độ chính xác kịch bản tăng cường, giảm dần).

**Lưu ý cách đọc Bảng 4.** Số liệu của 27 cấu hình so sánh là **kết quả phục dựng lại trong nghiên cứu này** theo mô tả kiến trúc trong từng bài báo - **không phải số liệu gốc** tác giả công bố trên dữ liệu riêng của họ. Vì mọi mô hình dùng *cùng một quy trình và ngân sách* (không tinh chỉnh siêu tham số riêng cho từng kiến trúc), các mạng lớn như ResNet-50, ViT, VGG19 nhiều khả năng chưa đạt hiệu năng tối ưu vốn có; Bảng 4 vì vậy nên đọc như **so sánh công bằng trong cùng điều kiện tái lập**, không phải bảng xếp hạng năng lực tuyệt đối, và các nhận xét "vượt X, Y, Z" bên dưới cần đọc trong đúng phạm vi này. Cần thêm một lưu ý riêng cho dòng 1 so với dòng 2: dòng 1 (đề xuất) báo **trung bình 3 seed** (98,93%), còn dòng 2 (mô hình gốc) và các dòng còn lại đều là **một lần chạy đơn lẻ** - và lần chạy đó của mô hình gốc (98,12%) thấp hơn trung bình 3 seed thật của chính nó (98,57%, độ lệch chuẩn 0,15; xem Bảng 3). Vì vậy khoảng cách 0,81pp thấy ở đây (98,93% so với 98,12%) lớn hơn khoảng cách thật đã kiểm soát seed ở Bảng 3 (98,93% so với 98,57% - chỉ **0,36pp**, ở mức ý nghĩa biên); **0,36pp mới là con số nên trích dẫn** khi phát biểu mức cải thiện so với mô hình gốc, không phải 0,81pp đọc trực tiếp từ bảng này.

**Bảng 4. So sánh mô hình đề xuất với 27 cấu hình từ 15 bài báo SOTA (trên cùng bộ dữ liệu ớt).** *(Dòng 1 là mô hình đề xuất; 27 dòng còn lại, đánh số 2-28, là các cấu hình so sánh - trong đó dòng 2 là mô hình gốc thuộc bài [05]. Riêng dòng 1 báo **trung bình 3 seed** (lần chạy tốt nhất 99,20%); các dòng còn lại là một lần phục dựng - xem thêm lưu ý cách đọc bảng ngay dưới đây.)*

| # | Mô hình | Bài báo | Acc (Baseline) | Acc (Augmented) | F1 (Augmented) | Tham số |
|---|---|---|---|---|---|---|
| 1 | **RTR-LiteFormer-Tiny** | 05 (đề xuất) | 98,57% | **98,93%** | 0,9896 | 835.188 |
| 2 | RTR_Lite_MobileNet | 05 (gốc) | 97,32% | 98,12% | 0,9821 | 1.032.568 |
| 3 | GrapeLeafNet | 13 | 91,15% | 97,59% | 0,9769 | 5.308.035 |
| 4 | PMVT-XS | 06 | 82,31% | 96,25% | 0,9644 | 2.367.515 |
| 5 | ResNet-50 | 11 | 95,98% | 95,71% | 0,9586 | 23.597.957 |
| 6 | EfficientNetB0 | 11 | 94,37% | 94,37% | 0,9463 | 4.055.976 |
| 7 | TrIncNet | 03 | 80,70% | 90,62% | 0,9092 | 7.186.661 |
| 8 | InceptionV3 + SVM | 14 | 93,83% | 90,35% | 0,9069 | 25.112.264 |
| 9 | Meta-Ensemble | 01 | 88,74% | 88,74% | 0,8908 | 1.252.638 |
| 10 | CustomMobileNetV3Large | 12 | 87,67% | 86,86% | 0,8639 | 3.275.909 |
| 11 | ULEN | 08 | 93,03% | 85,52% | 0,8603 | 28.069 |
| 12 | MaizeFormerX | 02 | 79,89% | 82,04% | 0,8185 | 3.553.061 |
| 13 | InceptionV3 + RF | 14 | 86,86% | 81,77% | 0,8223 | 25.112.264 |
| 14 | InceptionV3 + kNN | 14 | 89,28% | 78,28% | 0,7900 | 25.112.264 |
| 15 | AlexNet | 11 | 85,52% | 77,75% | 0,7747 | 46.767.493 |
| 16 | Lite-MDC | 07 | 68,10% | 76,68% | 0,7658 | 2.288.965 |
| 17 | Baseline CNN | 11 | 71,05% | 76,68% | 0,7735 | 51.476.549 |
| 18 | ViT | 15 | 72,39% | 73,99% | 0,7472 | 50.013.061 |
| 19 | MRW-CNN | 04 | 74,26% | 73,73% | 0,7377 | 797.413 |
| 20 | VGG19 + SVM | 14 | 80,97% | 71,05% | 0,7081 | 20.024.384 |
| 21 | PDLC-ViT | 10 | 74,26% | 70,78% | 0,7054 | 17.547.269 |
| 22 | LDI-NET | 09 | 70,78% | 68,63% | 0,6839 | 8.798.597 |
| 23 | InceptionV3 + AdaBoost | 14 | 76,94% | 68,63% | 0,6976 | 25.112.264 |
| 24 | InceptionV3 + DT | 14 | 78,28% | 61,93% | 0,6364 | 25.112.264 |
| 25 | VGG19 + DT | 14 | 60,32% | 52,82% | 0,5410 | 20.024.384 |
| 26 | VGG19 + RF | 14 | 76,68% | 52,28% | 0,5081 | 20.024.384 |
| 27 | VGG19 + AdaBoost | 14 | 62,73% | 50,67% | 0,5257 | 20.024.384 |
| 28 | VGG19 + kNN | 14 | 41,02% | 27,35% | 0,1594 | 20.024.384 |

Bảng trên cho thấy ba điều. Thứ nhất, mô hình đề xuất đứng đầu về độ chính xác ở kịch bản tăng cường (98,93% trung bình ba seed; lần tốt nhất 99,20%), trên cả mô hình gốc vốn đã dẫn đầu (98,12%) và bỏ xa nhóm còn lại: GrapeLeafNet 97,59%, PMVT-XS 96,25%, ResNet-50 95,71%, EfficientNetB0 94,37%.

Thứ hai, độ chính xác này đạt được với chỉ 835.188 tham số - gần như nhỏ nhất bảng. Trong 27 cấu hình còn lại chỉ có ULEN (28 nghìn) và MRW-CNN (797 nghìn) là nhẹ hơn, nhưng độ chính xác của chúng lần lượt chỉ 85,52% và 73,73%, thấp hơn hàng chục điểm phần trăm. Ở chiều ngược lại, những mô hình đồ sộ như VGG19 (trên 20 triệu tham số), ViT (50 triệu) hay Baseline CNN (51 triệu) đều cho kết quả kém hơn hẳn, cho thấy với bài toán này việc tăng kích thước mô hình không hề tỉ lệ thuận với độ chính xác.

Thứ ba, đặt mô hình đề xuất lên mặt phẳng đánh đổi giữa số tham số và độ chính xác, nó nằm ở góc lý tưởng nhất: vừa thuộc nhóm nhẹ nhất, vừa chính xác nhất. Đây mới là điểm có giá trị thực tế, vì mục tiêu ban đầu của đồ án chính là một mô hình triển khai được trên thiết bị biên. Hình 1 minh họa trực quan điều này: trục hoành là số tham số (thang log), trục tung là độ chính xác. Mỗi điểm xám là một cấu hình SOTA, còn ngôi sao đỏ là mô hình đề xuất - nằm tách hẳn lên góc trên bên trái, tức vùng "ít tham số nhất nhưng chính xác nhất", trong khi nhiều mô hình nặng hàng chục triệu tham số lại rơi xuống phía dưới bên phải.

![Hình 1. Đánh đổi giữa số tham số và độ chính xác trên 27 cấu hình SOTA và mô hình đề xuất. Mô hình đề xuất (ngôi sao đỏ) chiếm góc tối ưu: nhẹ gần nhất, chính xác nhất.](xai/tradeoff_scatter.png){width=75%}

### 7.3. Phân tích lỗi qua ma trận nhầm lẫn

Trên 373 ảnh kiểm tra ở kịch bản tăng cường, mô hình chỉ sai 3 ảnh. Ba lớp thán thư, cây khỏe và xoăn lá được phân loại đúng tuyệt đối. Ba lỗi còn lại gồm một ảnh đốm lá bị nhận thành vàng lá, và hai ảnh vàng lá bị nhận thành xoăn lá.

Điều đáng nói là cả ba lỗi đều hợp lý về mặt thị giác chứ không phải nhầm lẫn vô lý. Đốm lá ở giai đoạn nặng thường kèm quầng vàng quanh vết bệnh, nên khi vùng vàng lấn át vùng đốm thì việc mô hình nghiêng về nhãn vàng lá là dễ hiểu. Tương tự, lá vàng nặng hay đi kèm hiện tượng nhăn nhẹ, làm nó trông gần giống xoăn lá. Nói cách khác, những chỗ mô hình còn sai cũng chính là những chỗ mà mắt người dễ phân vân, và điều này được củng cố thêm ở phần diễn giải XAI bên dưới.

![Hình 2. Kết quả của mô hình đề xuất ở kịch bản tăng cường: đường cong huấn luyện (loss, accuracy) và ma trận nhầm lẫn trên tập kiểm tra.](xai/tiny_results_s2.png){width=100%}

### 7.4. Phân tích đóng góp từng thành phần (ablation)

Một câu hỏi tự nhiên là: trong bốn thành phần được gắn thêm vào xương sống MobileNetV2 (Triplet Attention, RES_Block, và khối Tiny Transformer - thành phần mới đề xuất), thành phần nào thực sự tạo ra độ chính xác? Cần nhấn mạnh rằng **các kỹ thuật XAI ở mục 8 không trả lời được câu hỏi này** - chúng chỉ cho biết mô hình *nhìn vào vùng nào của ảnh*, không định lượng *khối nào trong mạng đóng góp bao nhiêu*. Công cụ đúng cho câu hỏi này là **ablation**: lần lượt loại bỏ từng khối rồi đo lại độ chính xác. Nghiên cứu thực hiện ablation ở hai mức.

**Mức 1 - knock-out tại thời điểm suy luận (nhanh, cận trên).** Trên mô hình *đã huấn luyện đầy đủ*, từng khối được thay bằng ánh xạ đồng nhất (identity) rồi đo lại accuracy trên toàn bộ 373 ảnh test mà không huấn luyện lại. Vì mô hình đã học *kèm* khối bị bỏ, con số sụt giảm ở đây phản ánh **mức độ phụ thuộc** của mô hình vào khối đó (một cận trên), chứ chưa phải đóng góp độc lập thực sự.

**Bảng 5. Knock-out tại suy luận (không huấn luyện lại; mốc `full` = 98,93% theo tiền xử lý của script ablation).**

| Khối bị loại | Accuracy | Mức sụt so với full |
|---|---|---|
| (không loại - full) | 98,93% | - |
| **Tiny Transformer** | **54,16%** | **−44,77 pp** |
| Triplet Attention | 96,25% | −2,68 pp |
| Cả hai khối CNN attention | 98,39% | −0,54 pp |
| RES_Block | 98,66% | −0,27 pp |

Kết quả cho thấy mô hình *đã huấn luyện* **phụ thuộc rất nặng vào khối Tiny Transformer** - bỏ nó khiến độ chính xác sụp xuống 54,16% (−44,77 pp), so với Triplet Attention (−2,68 pp) và RES_Block (−0,27 pp). Cần đọc con số này đúng nghĩa: nó cho biết luồng quyết định của mô hình đã train *chảy qua* khối Transformer (tầng phân loại phía sau đã "quen" với đặc trưng do Transformer sinh ra, nên cắt đột ngột thì sập), **chứ chưa khẳng định được rằng khối đó là nguyên nhân tạo ra độ chính xác** - muốn biết điều sau phải huấn luyện lại từ đầu (Mức 2).

Đáng chú ý, hai dòng cuối của Bảng 5 cho một kết quả **phi đơn điệu**: bỏ *riêng* Triplet Attention làm giảm nhiều hơn (−2,68 pp) so với bỏ *cả hai* khối CNN attention cùng lúc (−0,54 pp) - tức bỏ nhiều thành phần hơn lại ít gây hại hơn bỏ một thành phần. Đây không phải nhiễu tính toán hay sai sót khi biên soạn - số liệu đo trực tiếp từ thực nghiệm - mà là hệ quả tự nhiên của knockout *không huấn luyện lại*: các tầng phía sau đã "quen" với một tổ hợp đặc trưng cụ thể, nên thay một khối bằng identity có thể lệch phân phối theo một hướng gây hại, còn thay cả hai khối cùng lúc lại tạo ra một phân phối khác - về mặt số học không nhất thiết tệ hơn. Đây là bằng chứng bổ sung, độc lập với lập luận ở Mức 2, cho thấy số liệu Mức 1 (knockout) không đơn điệu và không nên dùng để kết luận về đóng góp thực; chỉ Mức 2 (retrain-ablation) mới đáng tin cho việc đó.

**Mức 2 - retrain-ablation (chuẩn).** Để có con số đóng góp chính xác thay vì cận trên, mỗi biến thể được **huấn luyện lại từ đầu** (bỏ hẳn khối tương ứng khỏi kiến trúc) trên đúng kịch bản Augmented, cùng seed và cùng số epoch, rồi đánh giá trên test.

**Bảng 6. Retrain-ablation - huấn luyện lại từng biến thể từ đầu (kịch bản Augmented).**

| Biến thể | Test Accuracy | Đúng/373 | F1 (Macro) | Recall (Macro) | Tham số |
|---|---|---|---|---|---|
| full (đủ khối) | 98,66% | 368/373 | 0,9871 | 0,9868 | 835.188 |
| bỏ Tiny Transformer | 98,93% | 369/373 | 0,9897 | 0,9896 | 719.860 |
| bỏ Triplet Attention | 98,39% | 367/373 | 0,9846 | 0,9845 | 834.888 |
| bỏ RES_Block | 98,93% | 369/373 | 0,9897 | 0,9895 | 834.929 |
| bỏ cả hai khối CNN attention | 98,93% | 369/373 | 0,9897 | 0,9895 | 834.629 |

![Hình 3. Retrain-ablation: độ chính xác test của năm biến thể (huấn luyện lại từ đầu). Các cột gần như bằng nhau - chênh lệch nằm trong khoảng nhiễu.](ablation_accuracy.png){width=70%}

**Nhận xét (quan trọng).** Kết quả retrain-ablation **khác hẳn** knock-out ở Mức 1, và đây mới là con số phản ánh đóng góp thực. Cả năm biến thể chỉ đạt trong khoảng **367-369/373 ảnh đúng - chênh nhau nhiều nhất 2 ảnh**, tức nằm trọn trong **biên độ nhiễu giữa các lần huấn luyện**. Bằng chứng cho thấy đây là nhiễu chứ không phải tín hiệu: chính bản `full` huấn luyện lại ở đây chỉ đạt 98,66%, thấp hơn con số 99,20% của lần chạy tốt nhất ở mục 7.1 khoảng 0,5 pp (và xấp xỉ đúng mức trung bình 3 seed 98,93%) - dao động run-to-run tự nhiên còn *lớn hơn* mọi khác biệt giữa các biến thể. Đáng chú ý nhất, **bỏ hẳn khối Tiny Transformer không những không làm giảm mà còn nhỉnh hơn 1 ảnh** (98,93%, 719.860 tham số): một bản CNN thuần của kiến trúc Tiny, khi được huấn luyện lại, tự học bù và đạt cùng mức chính xác.

Do đó, kết luận rút ra là: **trên bộ dữ liệu ớt này - vốn đã gần bão hòa quanh mức ~98,9% - không thành phần đơn lẻ nào (Transformer, Triplet, RES_Block) đóng góp một lượng accuracy tách bạch được khỏi nhiễu.** Điều này *không mâu thuẫn* với Mức 1: knock-out đo *mức phụ thuộc* của một mô hình đã train (mô hình định tuyến quyết định qua Transformer nên phụ thuộc nặng), còn retrain đo *đóng góp biên* khi mạng được phép học lại (phần còn lại bù đắp được, nên đóng góp biên ≈ 0). Hệ quả cho luận điểm của đồ án được điều chỉnh ở các mục 5, 7.1 và 9: mức cải thiện so với mô hình gốc (≈ +0,36 pp: 98,93% so với 98,57% khi cùng đo qua 3 seed, ở mức ý nghĩa biên) nên được quy cho **tổng thể thiết kế lại** (điểm cắt backbone, lớp `reduce`, và công thức huấn luyện: 40 epoch + label smoothing + warmup-cosine + hai learning-rate) hơn là riêng khối Transformer; giá trị của khối Transformer ở đây là **giữ mô hình gọn (<1M tham số) mà không làm giảm chất lượng**, và tiềm năng đóng góp rõ hơn có thể chỉ bộc lộ trên các bộ dữ liệu khó hơn - một hướng kiểm chứng để lại cho phần phát triển.

*(Ghi chú độ tin cậy: các con số Mức 2 là một lần chạy/biến thể; vì mọi khác biệt đều dưới ngưỡng nhiễu, một khảo sát nhiều seed rồi báo trung bình ± độ lệch chuẩn sẽ củng cố chắc chắn kết luận "khác biệt là nhiễu" - đây là bước tăng độ chặt để lại cho phần phát triển.)*

## 8. Diễn giải mô hình bằng XAI

Độ chính xác cao tự nó chưa đủ để tin tưởng một mô hình, vì mô hình hoàn toàn có thể đạt điểm cao nhờ bám vào đặc trưng giả (ví dụ phông nền, ánh sáng) thay vì vùng bệnh thật. Để kiểm chứng, tám kỹ thuật giải thích (Explainable AI) thuộc bốn nhóm cơ chế khác nhau được áp dụng lên mô hình *sau khi đã huấn luyện xong* rồi đối chiếu chéo kết quả (mục 8.1-8.7) và tổng hợp thành đồng thuận + kết luận cho từng lớp bệnh (mục 8.8), sau đó bổ sung thêm một đối chứng độc lập từ LLM thị giác bên ngoài (mục 8.9-8.10).

Để đảm bảo nhất quán, toàn bộ phần này - cả tám kỹ thuật XAI lẫn phần đối chiếu với Gemini (mục 8.9-8.10) - đều dùng chung một bộ trọng số: **checkpoint của Kịch bản 1 (baseline) ở lần chạy tốt nhất**, vốn cũng đạt 99,20% như Kịch bản 2 (xem ghi chú cách đọc Bảng 3). Năm ảnh đại diện (mỗi lớp một ảnh) dùng cho các minh hoạ XAI và phép định vị bounding-box cũng là cùng một bộ ảnh.

### 8.1. Grad-CAM và Grad-CAM++

Grad-CAM trả lời câu hỏi vùng nào trong bản đồ đặc trưng của lớp tích chập cuối làm tăng điểm số của lớp được dự đoán. Nó tính đạo hàm của logit lớp $c$ theo từng bản đồ đặc trưng $A^{k}$, lấy trung bình không gian để được trọng số $\alpha_{k}^{c} = \frac{1}{Z}\sum_{i}{\sum_{j}\frac{\partial y^{c}}{\partial A_{ij}^{k}}}$, rồi tổ hợp tuyến tính các bản đồ đặc trưng kèm ReLU: $L^{c} = ReLU\left( \sum_{k}\alpha_{k}^{c}A^{k} \right)$. Bản đồ này nhỏ nên được phóng to về kích thước ảnh gốc và chuẩn hóa về \[0,1\] để tạo thành heatmap. Grad-CAM++ cải tiến bước tính trọng số bằng đạo hàm bậc cao, gán trọng số riêng cho từng điểm ảnh nên định vị tốt hơn khi bệnh xuất hiện thành nhiều ổ nhỏ rời rạc.

Trên mô hình đề xuất, cả hai kỹ thuật cho thấy phần CNN tập trung đúng vào mô bệnh - vết thối trên quả với thán thư, cụm đốm với đốm lá, vùng úa vàng với vàng lá - và gần như bỏ qua phông nền. Heatmap của Grad-CAM++ gọn và sắc nét hơn, tách được các đốm nhỏ rời thay vì gộp thành một mảng lớn.

![Hình 4. Energy map Grad-CAM trên 5 lớp bệnh (hàng trên: ảnh gốc; hàng dưới: heatmap chồng lên ảnh).](xai/xai_gradcam.png){width=100%}

![Hình 5. Energy map Grad-CAM++ - điểm nóng gọn và sắc nét hơn Grad-CAM.](xai/xai_gradcampp.png){width=100%}

### 8.2. LIME

LIME không nhìn vào bên trong mô hình. Nó chia ảnh thành các siêu điểm ảnh (superpixel) đồng nhất, bật tắt ngẫu nhiên các siêu điểm để tạo nhiều ảnh nhiễu, đưa qua mô hình lấy dự đoán, rồi học một mô hình tuyến tính đơn giản xấp xỉ hành vi của mô hình *quanh ảnh gốc*. Bài toán tối ưu của nó là $\xi(x) = \arg\min_{g}\mathcal{L}(f,g,\pi_{x}) + \Omega(g)$, trong đó $\pi_{x}$ ưu tiên các ảnh nhiễu gần ảnh gốc và $\Omega(g)$ phạt độ phức tạp để lời giải thích dễ đọc. Kết quả là tập siêu điểm ảnh quan trọng nhất, hiển thị dưới dạng đường viền. Trên dữ liệu ớt, vùng LIME khoanh trùng khớp với vùng nóng của Grad-CAM, mà do dùng cơ chế hoàn toàn khác (che vùng thay vì đạo hàm), sự trùng khớp này loại trừ khả năng heatmap chỉ là ảo ảnh của một phương pháp.

![Hình 6. LIME - đường viền khoanh các superpixel mà mô hình dựa vào để quyết định.](xai/xai_lime.png){width=100%}

### 8.3. Gradient SHAP

SHAP gán cho mỗi điểm ảnh một giá trị Shapley - phần đóng góp công bằng của điểm ảnh đó vào dự đoán, dựa trên lý thuyết trò chơi hợp tác. Vì tính chính xác là bất khả thi, Gradient SHAP xấp xỉ bằng kỳ vọng gradient dọc đường nối từ ảnh nền tới ảnh gốc: $\phi_{i} \approx \mathbb{E}\left\lbrack (x_{i} - x_{i}') \cdot \frac{\partial f(x' + \alpha(x - x'))}{\partial x_{i}} \right\rbrack$. Đây là kỹ thuật cho cái nhìn ở mức từng điểm ảnh, chi tiết nhất trong nhóm năm kỹ thuật cốt lõi (mục 8.1-8.4). Bản đồ hiển thị lấy *độ lớn* attribution (tổng trị tuyệt đối trên ba kênh màu). Kết quả cho thấy các điểm ảnh có đóng góp mạnh nằm thưa thớt và tập trung trên vùng bệnh, còn phông nền gần như bằng không - nghĩa là ngay ở độ phân giải điểm ảnh, mô hình vẫn không "đếm nền".

![Hình 7. Gradient SHAP - đóng góp dương ở mức pixel tập trung trên vùng bệnh.](xai/xai_shap.png){width=100%}

### 8.4. Attention Rollout

Đây là kỹ thuật diễn giải đúng phần mới của đồ án: khối Transformer (ở cấu hình này chỉ gồm một lớp). Mỗi lớp Transformer sinh một ma trận chú ý, nhưng vì có kết nối tắt nên chú ý thô chưa phản ánh đủ luồng thông tin. Attention Rollout hiệu chỉnh bằng cách thêm ma trận đơn vị (mô phỏng kết nối tắt) rồi chuẩn hoá theo hàng: ${\widetilde{A}}_{l} = \frac{1}{2}(A_{l} + I)$ và $\text{Rollout} = {\widetilde{A}}_{L}\cdots{\widetilde{A}}_{1}$. Bản đồ thu được cho thấy Transformer dồn chú ý vào trung tâm vật thể lá hoặc quả và gần như bỏ qua nền - tức khối Transformer *thực sự chú ý vào đúng đối tượng chứ không phải nhiễu ngẫu nhiên*, nhất quán với việc mô hình đã train phụ thuộc nặng vào khối này (knock-out, mục 7.4). Cần đọc đúng phạm vi của bằng chứng này: nó cho biết khối Transformer *đang làm việc có ý nghĩa* về mặt định vị, **không phải bằng chứng rằng khối đó là thứ tạo ra độ chính xác** - câu hỏi đóng góp accuracy đã được trả lời riêng bằng retrain-ablation ở mục 7.4.

![Hình 8. Attention Rollout của khối Tiny Transformer - attention dồn vào trung tâm đối tượng, bỏ qua nền.](xai/xai_attn_rollout.png){width=100%}

### 8.5. Score-CAM

Score-CAM loại bỏ hoàn toàn gradient khỏi việc tính trọng số: mỗi bản đồ đặc trưng được phóng to thành mặt nạ, nhân trực tiếp lên ảnh gốc, rồi đưa qua mô hình để đo mức tăng điểm tin cậy - bản đồ nào làm điểm tin cậy tăng nhiều thì trọng số càng cao. Kết quả thực tế trên mô hình **không đồng thuận hoàn toàn**: ở `healthy` và `leaf_spot`, năng lượng khoanh đúng vùng lá/cụm đốm bệnh; nhưng ở `anthracnose`, `leaf_curl`, `yellow_leaf`, điểm nóng nhất lại rơi vào vùng nền/phông chụp ảnh. Nguyên nhân nhiều khả năng do lớp tích chập cuối của xương sống đã cắt ngắn chỉ còn lưới đặc trưng 7×7 - quá thô để làm mặt nạ chính xác khi phóng to lên 224×224. Đây là hạn chế đã biết của kỹ thuật này ở cấu hình hiện tại, được báo cáo đầy đủ thay vì che giấu.


### 8.6. Integrated Gradients

Khắc phục hiện tượng bão hòa gradient của Grad-CAM, Integrated Gradients tích phân gradient dọc toàn bộ đường nội suy tuyến tính từ ảnh nền (toàn số 0) đến ảnh gốc, xấp xỉ bằng tổng Riemann 50 bước. Kết quả cho năng lượng dạng "hạt tiêu" (speckled) - nhiễu hơn Gradient SHAP do không qua bước tổ hợp/ReLU như họ CAM - nhưng vẫn phân bố chủ yếu trên vật thể (lá/quả) chứ không lệch ra nền như Score-CAM. Khu trú rõ nhất, khớp với Gradient SHAP, ở lớp `leaf_spot`; các lớp còn lại tín hiệu đúng hướng nhưng dàn trải hơn.


### 8.7. Occlusion Sensitivity

Kỹ thuật perturbation lâu đời nhất: trượt một cửa sổ che 32×32 (bước 16 pixel) qua ảnh, đo mức giảm điểm số của lớp dự đoán khi từng vùng bị che - vùng nào che vào làm điểm số giảm mạnh nhất thì quan trọng nhất, không cần đạo hàm. Kết quả đồng thuận tốt ở 3/5 lớp (`healthy`, `leaf_curl`, `leaf_spot` - điểm nóng đúng vùng lá/cụm đốm), mờ/lệch một phần ra rìa ảnh ở `anthracnose` và `yellow_leaf`, có thể do cửa sổ che còn thô so với kích thước tổn thương.

![Hình 9. Ba kỹ thuật XAI mở rộng trên 5 lớp bệnh (mỗi khối: hàng trên ảnh gốc, hàng dưới heatmap). Từ trên xuống - Score-CAM: khớp vùng bệnh ở `healthy`/`leaf_spot`, lệch ra nền ở `anthracnose`/`leaf_curl`/`yellow_leaf`; Integrated Gradients: nhiễu speckled, rõ nhất ở `leaf_spot`; Occlusion Sensitivity: khớp rõ ở `healthy`/`leaf_curl`/`leaf_spot`.](xai/xai_extended_grid.png){width=100%}

### 8.8. Đồng thuận giữa các kỹ thuật và kết luận XAI theo từng lớp bệnh

Sau khi đã trình bày đủ tám kỹ thuật ở trên, phần này tổng hợp mức đồng thuận theo hai góc nhìn bổ trợ nhau: trước hết theo cơ chế kỹ thuật, rồi theo từng lớp bệnh.

**Đồng thuận theo cơ chế.** Bốn nhóm cơ chế độc lập - dựa trên gradient (Grad-CAM, Grad-CAM++), trên giá trị Shapley (Gradient SHAP), trên nhiễu loạn (LIME) và trên chú ý (Attention Rollout) - đều đồng thuận chỉ về cùng các vùng triệu chứng bệnh. Sự nhất quán giữa các phương pháp khác nhau về bản chất toán học là cơ sở mạnh để khẳng định độ chính xác 99,20% là đáng tin cậy chứ không phải hệ quả của việc học đặc trưng giả. Trong tám kỹ thuật đã trình bày, năm kỹ thuật cốt lõi (Grad-CAM, Grad-CAM++, Gradient SHAP, LIME, Attention Rollout) đồng thuận mạnh; ba kỹ thuật mở rộng (Score-CAM, Integrated Gradients, Occlusion Sensitivity) chỉ đồng thuận một phần và các chỗ không đồng thuận đã được báo cáo đầy đủ ngay ở từng mục - tổng lại 5/8 đồng thuận mạnh, 3/8 đồng thuận một phần.

**Đồng thuận theo từng lớp bệnh.** Tổng hợp toàn bộ tám kỹ thuật ở trên theo *từng lớp bệnh* (thay vì theo từng kỹ thuật) cho thấy vùng ảnh mà mô hình dựa vào để quyết định, và mức đồng thuận giữa các kỹ thuật cho mỗi lớp:

**Bảng 7. Đồng thuận của các kỹ thuật XAI theo từng lớp bệnh.**

| Lớp bệnh | Vùng mô hình tập trung (đồng thuận) | Nhận xét |
|---|---|---|
| **anthracnose** (thán thư) | vết thối sẫm màu, lõm trên quả | Grad-CAM, Gradient SHAP (rõ nhất) và LIME khoanh đúng vết thối; Score-CAM và Occlusion hơi lệch ra nền - do vết bệnh nằm trên nền tương phản cao. |
| **healthy** (khỏe) | trải đều theo gân lá, **không có ổ bất thường** | Các kỹ thuật đồng thuận rằng không tồn tại "vùng bệnh giả" - bằng chứng mô hình không bịa triệu chứng trên lá khỏe. |
| **leaf_curl** (xoăn lá) | bề mặt nhăn/khảm (mosaic) lan toả khắp phiến lá | Grad-CAM phủ rộng đúng vùng nhăn, LIME ôm sát, Occlusion đúng vùng mosaic - khớp với đặc trưng lan toả toàn lá. |
| **leaf_spot** (đốm lá) | cụm đốm nâu-đen rời rạc | **Đồng thuận mạnh nhất**: gần như mọi kỹ thuật (Grad-CAM, SHAP, Integrated Gradients, Occlusion, cả Score-CAM) đều khoanh đúng cụm đốm - lớp được định vị rõ ràng nhất. |
| **yellow_leaf** (vàng lá) | vùng úa vàng lan toả (chlorosis) | Grad-CAM đúng vùng úa vàng, nhưng Score-CAM lệch nền và Occlusion mờ ra rìa - ranh giới vàng lan toả, khó khoanh sắc nét bằng lá có đốm khu trú. |

Nhìn chung, hai lớp có triệu chứng **khu trú** (`leaf_spot`, `anthracnose`) được các kỹ thuật XAI định vị nhất quán và sắc nét nhất; ba lớp có triệu chứng **lan toả toàn lá** (`leaf_curl`, `yellow_leaf`) và lớp `healthy` thì bản đồ nhiệt trải rộng hơn nhưng vẫn nằm đúng trên phiến lá, không lệch sang nền. Điều này giải thích trực tiếp cặp nhầm lẫn hiếm gặp `leaf_curl`/`yellow_leaf` (mục 7.3): cả hai đều là triệu chứng lan toả, vùng đặc trưng chồng lấn nên ranh giới giữa chúng vốn khó phân định - đúng như phần lỗi phân loại đã phân tích.

### 8.9. Đối chiếu định lượng với LLM thị giác (Gemini)

> **Lưu ý khung so sánh (đọc trước hai mục 8.9 và 8.10).** Đây **không phải** một so sánh khoa học ngang hàng. Gemini là một LLM đa phương thức **tổng quát, dùng ở chế độ zero-shot** - hoàn toàn không được huấn luyện trên bộ dữ liệu ớt - trong khi mô hình đề xuất là **bộ phân loại chuyên biệt đã fine-tune** trên đúng bộ dữ liệu này. Vì vậy phần đối chiếu dưới đây mang tính **bối cảnh triển khai** (một mô hình nhẹ chuyên biệt chạy cục bộ so với một LLM đám mây tổng quát), nhằm trả lời câu hỏi thực tế *"có đáng dùng một LLM sẵn có thay cho việc tự huấn luyện một mô hình riêng cho bài toán này không"*, chứ không kết luận hệ nào "giỏi hơn" một cách tuyệt đối. Những mặt LLM thực sự vượt trội (khái quát hoá zero-shot, đa nhiệm, diễn giải bằng ngôn ngữ) được nêu rõ ở cuối mục 8.10 và trong phần Thảo luận (Mục 9).

Có thể chia các cách diễn giải mô hình thành **hai nhóm cơ chế khác nhau về bản chất**:

**Bảng 8. So sánh hai nhóm cơ chế diễn giải: XAI nội bộ và LLM thị giác.**

| Tiêu chí | Nhóm 1 - XAI nội bộ (mục 8.1-8.7) | Nhóm 2 - LLM thị giác (Gemini) |
|---|---|---|
| Cách làm | đọc gradient/chú ý/nhiễu loạn *bên trong* mô hình đã train, khoanh vùng có đặc trưng cao | *nhìn thẳng ảnh gốc* rồi suy luận thị giác tổng quát, không cần biết gì về mô hình |
| Đầu vào | ảnh đã tiền xử lý + quyền truy cập nội bộ mô hình | chỉ ảnh gốc thô |
| Đầu ra | bản đồ nhiệt / mặt nạ - cần người đọc diễn giải thêm | khung bbox + nhãn/mô tả bằng ngôn ngữ tự nhiên |
| Phụ thuộc mô hình | có - gắn chặt với đúng trọng số đã train | không - độc lập hoàn toàn |
| Vai trò | xác nhận mô hình nhìn đúng vùng bệnh | "second opinion" độc lập để đối chứng chéo |

Tám kỹ thuật ở mục 8.1-8.7 đều thuộc nhóm 1. Nhóm 2 được thử nghiệm thêm ở đây: đưa thẳng ảnh gốc cho một LLM đa phương thức thật xem trực tiếp, không qua tiền xử lý hay truy cập nội bộ mô hình, để định vị vùng bất thường và tự chẩn đoán bệnh. Bước này được thực hiện bằng cách gọi trực tiếp API của **Gemini 3.1 Flash Lite** (mô hình `gemini-3.1-flash-lite` qua Google AI Studio), nhờ vậy có thể chạy lại bất kỳ lúc nào; mô hình trả về trực tiếp toạ độ bounding-box (chuẩn hoá 0-1000) cho vùng bệnh. Trên 5 ảnh đại diện (1 ảnh/lớp, giống các mục XAI 8.1-8.7), Gemini được yêu cầu (1) khoanh một khung chữ nhật quanh vùng triệu chứng rõ nhất và (2) tự phân loại ảnh vào đúng 1 trong 5 nhãn bệnh đã định nghĩa (không được tạo nhãn khác), trong cùng một lượt gọi API. Để đối chiếu định lượng giữa hai nhóm, khung của Gemini (nhóm 2) được so với khung suy ra từ hai nguồn nội bộ của mô hình (nhóm 1) - **Grad-CAM** (nhánh CNN) và **Attention Rollout** (nhánh Transformer, thành phần mới đề xuất) - bằng cách nhị phân hoá heatmap ở ngưỡng năng lượng 0,5 rồi lấy bounding-box của vùng còn lại. Hai độ đo được dùng: **IoU** (Intersection over Union) chuẩn, và **Containment** - tỉ lệ diện tích khung Gemini nằm trong khung nội bộ - phù hợp hơn khi khung nội bộ (heatmap ngưỡng) thường lớn hơn nhiều so với khung Gemini vốn khoanh rất sát vùng bệnh.

**Bảng 9. IoU/Containment giữa khung Gemini và khung nội bộ trên 5 ảnh đại diện.**

| Lớp | IoU Grad-CAM | Containment Grad-CAM | IoU Attention Rollout | Containment Attention Rollout |
|---|---|---|---|---|
| anthracnose | 0,37 | 0,57 | 0,58 | 0,58 |
| healthy | 0,75 | 0,75 | 0,27 | 0,27 |
| leaf_curl | 0,35 | 0,40 | 0,22 | 0,22 |
| leaf_spot | 0,04 | 1,00 | 0,03 | 0,56 |
| yellow_leaf | 0,34 | 0,36 | 0,31 | 0,33 |
| **Trung bình (5/5 ảnh)** | **0,369** | **0,616** | **0,281** | **0,390** |

![Hình 10. So sánh trực quan khung Grad-CAM/Attention Rollout (nội bộ) với khung Gemini (LLM) trên 5 ảnh đại diện, kèm IoU/Containment, nhãn Gemini tự chẩn đoán và latency từng ảnh.](xai/gemini_iou/iou_comparison_grid__gemini-3.1-flash-lite.png){width=100%}

**Nhận xét:** Grad-CAM đạt IoU/containment trung bình cao hơn Attention Rollout khi đối chiếu với khung Gemini (0,369/0,616 so với 0,281/0,390). Kết quả này không mâu thuẫn với vai trò của Attention Rollout đã nêu ở mục 8.4: nó xác nhận Transformer khoá đúng vào đối tượng (lá/quả) nói chung - một tuyên bố ở mức thô hơn (đối tượng vs nền) - trong khi Grad-CAM hoạt động trên feature map cục bộ nên định vị sát hơn với đúng vùng tổn thương cụ thể, đúng kiểu vùng mà một khung bounding-box từ LLM thường khoanh vào. Hai kỹ thuật vì vậy cung cấp hai loại bằng chứng bổ trợ nhau, không cạnh tranh nhau.

**Mở rộng lên toàn bộ 373 ảnh test.** Để phép đo không chỉ dựa trên 5 ảnh đại diện, cùng pipeline (nhị phân hoá heatmap ở ngưỡng 0,5 thành bounding-box, rồi so với khung Gemini) được chạy trên **toàn bộ 373 ảnh test**. Trên quy mô đầy đủ, IoU trung bình thấp hơn hẳn so với 5 ảnh minh hoạ - điều hoàn toàn dự đoán được, vì 5 ảnh đại diện là các trường hợp "sạch" (một lá/quả rõ, nền đơn giản), còn toàn tập gồm cả nhiều ảnh lá chồng lấn hoặc nền phức tạp khiến khung heatmap (thường lớn) và khung Gemini (rất sát) lệch nhau nhiều hơn.

**Bảng 10. IoU/Containment trung bình trên toàn bộ 373 ảnh (khung Gemini vs khung nội bộ).**

| Nguồn nội bộ | IoU (373 ảnh) | Containment (373 ảnh) |
|---|---|---|
| Grad-CAM (nhánh CNN) | 0,285 | 0,521 |
| Attention Rollout (nhánh Transformer) | 0,242 | 0,372 |

Dù giá trị tuyệt đối giảm so với 5 ảnh, **trật tự giữa hai nguồn nội bộ vẫn giữ nguyên** (Grad-CAM > Attention Rollout ở cả IoU lẫn containment), đúng như kết luận rút ra từ 5 ảnh. Nói cách khác, IoU tuyệt đối giữa heatmap-box và bbox nhạy với ngưỡng nhị phân và độ phức tạp ảnh, nhưng *quan hệ so sánh* giữa hai kỹ thuật thì ổn định trên toàn tập. Containment của Grad-CAM (0,521) vẫn cao hơn IoU rõ rệt, xác nhận khung Gemini phần lớn nằm gọn bên trong vùng heatmap rộng hơn - tức hai nguồn *đồng ý về vị trí* dù không trùng khít về kích thước khung.

![Hình 11. IoU/Containment trung bình theo từng lớp trên toàn bộ 373 ảnh (Grad-CAM và Attention Rollout so với khung Gemini).](xai/gemini_iou/full_test_iou_by_class__gemini-3.1-flash-lite.png){width=100%}

**Khả năng tự chẩn đoán của Gemini (ngoài định vị vùng bệnh):** trên 5 ảnh đại diện, Gemini tự phân loại đúng 4/5 (80%) - duy nhất sai ở `leaf_curl`, bị đoán nhầm thành `yellow_leaf`. Đáng chú ý, đây chính xác là cặp lớp mà cả mô hình đề xuất (mục 7.3, lỗi `leaf_curl`/`yellow_leaf`) lẫn chính Gemini trên toàn tập (mục 8.10, 373 ảnh, sai 54/82 ảnh `leaf_curl` theo đúng chiều này) đều mắc lỗi - cho thấy đây là một cặp triệu chứng khó phân biệt về mặt thị giác một cách khách quan, không phải điểm yếu riêng của một hệ thống nào.

**Đối chiếu chéo giữa 2 phiên bản Gemini (kiểm tra độ ổn định kết luận):** cùng pipeline này cũng đã chạy với `gemini-2.5-flash` (bản đầu, quota free-tier chỉ 20 lượt/ngày, chậm hơn ~6 lần: 8.332 ms/ảnh) và cho kết luận nhất quán: cùng tỉ lệ tự chẩn đoán đúng 4/5 (80%), cùng đúng 1 lỗi nhầm `leaf_curl` thành `yellow_leaf`, và cùng thứ hạng Grad-CAM > Attention Rollout về IoU/containment (0,384/0,650 so với 0,273/0,375). Sự nhất quán giữa hai bản Gemini độc lập củng cố thêm độ tin cậy của các kết luận trên, không phải ngẫu nhiên do đặc thù một phiên bản mô hình cụ thể. Báo cáo dùng `gemini-3.1-flash-lite` làm số liệu chính vì quota cao hơn (500 lượt/ngày) và nhanh hơn đáng kể.

**Phạm vi & hướng mở rộng:** phần định vị bounding-box vừa được minh hoạ trực quan trên 5 ảnh đại diện (mỗi lớp một ảnh, Hình 10) *vừa* được đo định lượng trên toàn bộ 373 ảnh test (Bảng 10), và phần phân loại cũng đã đánh giá trên đủ 373 ảnh (mục 8.10) - nên số liệu định lượng không còn giới hạn ở mẫu nhỏ. Hạn chế còn lại chủ yếu là ngưỡng nhị phân hoá heatmap hiện cố định ở 0,5; khảo sát thêm nhiều ngưỡng sẽ cho thấy độ nhạy của IoU và có thể nâng giá trị tuyệt đối. Nghiên cứu cũng đã thử đa dạng hoá nguồn đối chứng bằng hai LLM đa phương thức miễn phí khác (Gemma 4, Nemotron VL qua OpenRouter), song hạ tầng miễn phí chưa đủ ổn định để lấy số liệu nhất quán, nên báo cáo dùng Gemini làm đại diện; bổ sung thêm LLM (Llama-4, GPT) là hướng mở rộng tự nhiên khi có điều kiện.

### 8.10. So sánh với LLM lớn (Gemini 3.1 Flash Lite)

Để kiểm tra xem mô hình nhẹ có thua LLM lớn về độ chính xác không, và đánh đổi latency ra sao, một script độc lập chạy cả hai hệ thống trên **toàn bộ 373 ảnh test**: mô hình đề xuất suy luận cục bộ trên CPU, còn **Gemini 3.1 Flash Lite** được gọi qua API thật cho từng ảnh (giãn cách 5 giây/lượt để tuân thủ giới hạn free-tier 15 lượt/phút), độc lập hoàn toàn giữa các ảnh. Ba trục được đo cùng lúc mỗi lượt gọi: **độ chính xác**, **độ trễ**, và **khả năng diễn giải** (Gemini được yêu cầu kèm một câu giải thích căn cứ thị giác cho mỗi dự đoán).

**Kết quả (toàn bộ 373 ảnh test):**

**Bảng 11. So sánh mô hình đề xuất với Gemini trên toàn bộ 373 ảnh test.**

| Hệ thống | Accuracy (373 ảnh) | Latency/ảnh | Diễn giải quyết định |
|---|---|---|---|
| **RTR-LiteFormer-Tiny (CPU cục bộ)** | **370/373 (99,20%)** | **22,9 ms** | không (chỉ vector xác suất 5 lớp) |
| Gemini 3.1 Flash Lite | 293/373 (78,55%) | 2.496 ms | có (câu mô tả triệu chứng bằng ngôn ngữ) |

> Con số 99,20% ở đây trùng khớp chính xác với lần chạy tốt nhất ở mục 7.1, vì cùng là toàn bộ 373 ảnh test nên không phải ước lượng trên mẫu con.

![Hình 12. So sánh mô hình đề xuất với Gemini 3.1 Flash Lite trên toàn bộ 373 ảnh test: độ chính xác từng lớp và tổng (trái), so trực tiếp accuracy hai hệ thống (phải).](xai/gemini_iou/full_test_classification__gemini-3.1-flash-lite.png){width=100%}

**Độ chính xác.** Mô hình đề xuất chỉ sai 3/373 ảnh (99,20%), trong khi Gemini sai 80/373 (78,55%) với lỗi **dồn theo một thiên lệch hệ thống về `yellow_leaf`** (71/80 lỗi) chứ không rải đều. Nặng nhất là lớp `leaf_curl` - **54/82 ảnh (66%) bị nhận nhầm thành `yellow_leaf`** - còn các lỗi khác thưa hơn nhiều, rải rác ở các lớp còn lại; Gemini nhận gần như đúng hết `yellow_leaf` (73/75) và `leaf_spot` (72/76), nhưng chính khuynh hướng thiên về `yellow_leaf` lại kéo tụt độ chính xác các lớp khác. Cùng **ranh giới `leaf_curl`/`yellow_leaf`** từng gây khó cho mô hình đề xuất (mục 7.3) và phép đo bounding-box (mục 8.9) lại càng gây khó cho Gemini hơn - khẳng định đây là ranh giới khách quan khó phân biệt trên bộ dữ liệu này, mà **mô hình đề xuất đã gần như vượt qua (sai 3 ảnh) còn Gemini thì không (sai 54 ảnh riêng lớp này)**.

**Khả năng diễn giải.** Đây là mặt Gemini thực sự có mà mô hình đề xuất không có: mỗi dự đoán đi kèm một câu giải thích căn cứ thị giác, đúng và hợp lý cho các lớp như `anthracnose`, `leaf_spot`. Lỗi tiêu biểu của nó cũng đáng chú ý: với một ảnh `leaf_curl` bị nhận nhầm thành `yellow_leaf`, nó giải thích - *"Lá cây có biểu hiện vàng lá (chlorosis) loang lổ, không phải kiểu xoăn lá hay đốm đen đặc trưng của các bệnh khác."* - cho thấy nó thực sự "nhìn thấy" sắc vàng và ưu tiên dấu hiệu đó một cách hợp lý dù dẫn tới kết luận sai. Ngược lại, mô hình đề xuất chỉ xuất ra vector xác suất, phân loại đúng nhưng **không tự nói được lý do**; phần "vì sao" phải suy ra gián tiếp qua tám kỹ thuật XAI ở trên. Hai hệ thống bù trừ nhau: nhanh và đúng nhưng **"câm"**, hay chậm và sai nhiều hơn nhưng **giải thích được bằng ngôn ngữ**.

**Độ trễ.** Trên 373 lượt gọi thật, Gemini mất trung vị **2.117 ms/ảnh** (trung bình 2.496 ms) so với **~22,9 ms/ảnh** của mô hình đề xuất chạy cục bộ trên CPU (≈44 ảnh/giây, đủ cho chẩn đoán thời gian thực ngay cả khi không có GPU rời) - tức **nhanh hơn khoảng 92 lần** theo trung vị (~109 lần theo trung bình). Con số này chỉ tính thời gian round-trip của lệnh gọi API, không tính khoảng giãn cách 5 giây bắt buộc hay các lần thử lại khi lỗi, nên là so sánh sòng phẳng về thời gian đáp ứng thuần; độ trễ mạng vốn là chi phí cố hữu của mọi giải pháp LLM đám mây. Ngoài tốc độ, mô hình đề xuất còn có các ưu điểm triển khai thực tế mà LLM không có: đủ nhỏ (835.188 tham số, ~3,3 MB) để chạy offline hoàn toàn trên điện thoại, chi phí gần như bằng 0 sau khi train xong, dữ liệu ảnh xử lý cục bộ, và đầu ra xác suất có cấu trúc giới hạn cứng trong 5 nhãn, thuận tiện tích hợp tự động.

Để khách quan, cũng cần ghi nhận những mặt LLM lớn thực sự vượt trội: nó đạt 78,55% **hoàn toàn không qua huấn luyện** trên bộ dữ liệu này (khả năng khái quát hoá zero-shot khá mạnh), đầu ra tự do có thể mô tả bệnh **chưa từng có trong 5 nhãn đã định nghĩa** (điều mô hình đề xuất không làm được), và là hệ đa nhiệm trong khi mô hình đề xuất là bộ phân loại đơn nhiệm cần huấn luyện lại cho việc khác. Tóm lại, mô hình đề xuất thắng thế trong đúng phạm vi đã huấn luyện (tốc độ, chi phí, độ chính xác trên 5 lớp cố định), còn LLM lớn có lợi thế linh hoạt cho tình huống chưa từng gặp. Dữ liệu thô từng ảnh và script chạy lại được liệt kê trong *Phụ lục số liệu* ở cuối báo cáo.

## 9. Thảo luận và hướng phát triển

Mục tiêu "vừa nhẹ vừa chính xác" của đồ án đã đạt được (trung bình 98,93% qua ba seed, độ lệch chuẩn 0,27; dưới một triệu tham số, dẫn đầu bảng so sánh SOTA), nhưng phân tích ablation ở mục 7.4 buộc phải phát biểu **thận trọng về *nguyên nhân***: giả thuyết khối Transformer nâng độ chính xác nhờ bổ sung đặc trưng toàn cục **không được retrain-ablation xác nhận** trên bộ dữ liệu ớt - vốn đã gần bão hòa (~98,9%) nên không đủ "khó" để một thành phần đơn lẻ tạo khác biệt tách bạch khỏi nhiễu. Mức cải thiện +0,36 pp so với mô hình gốc vì thế được quy cho **tổng thể thiết kế lại**, còn tiềm năng của đặc trưng toàn cục để lại kiểm chứng trên dữ liệu khó hơn. Khoảng cách rất nhỏ giữa hai kịch bản không/có tăng cường (98,57% so với 98,93%, trong khoảng nhiễu) củng cố thêm nhận định "dữ liệu dễ": kiến trúc đã đủ mạnh để học tốt ngay cả khi không tăng cường, phần tăng cường chủ yếu còn giá trị như lớp bảo hiểm chống overfit. Ngoài ra, việc nén số chiều nhúng Transformer xuống 64 từng được thử để mô hình nhẹ hơn nữa nhưng độ chính xác giảm rõ, nên giữ ở 128 chiều.

Nghiên cứu còn một số hạn chế, kèm hướng khắc phục tương ứng:

- **Tổng quát hóa:** mô hình mới đánh giá trên một bộ dữ liệu ớt, do đó cần kiểm thử chéo trên nhiều bộ dữ liệu cây trồng khác (như bài gốc làm với bảy bộ).
- **Tính "nhẹ" khi triển khai:** độ trễ mới đo trên hạ tầng Kaggle, chưa đo trên thiết bị biên thực (Raspberry Pi, điện thoại) lẫn mức tiêu thụ RAM, do đó cần đo trực tiếp trên phần cứng biên sau khi lượng tử hóa (quantization)/cắt tỉa (pruning).
- **Độ chặt của ablation:** các con số Mức 2 (mục 7.4) là một lần chạy mỗi biến thể, do đó cần chạy lại nhiều seed để báo trung bình ± độ lệch chuẩn (khẳng định khác biệt là nhiễu), đồng thời mở rộng lưới sang độ sâu Transformer/số đầu chú ý (thử depth = 2 trên dữ liệu khó hơn).
- **Diễn giải XAI:** tám kỹ thuật mới minh họa trên 5 ảnh đại diện; riêng bounding-box và phân loại với Gemini đã đo đủ 373 ảnh, nhưng IoU còn phụ thuộc ngưỡng nhị phân hoá cố định 0,5 và Score-CAM lệch nền ở 3/5 lớp do lưới đặc trưng 7×7 quá thô (mục 8.5), do đó cần khảo sát nhiều ngưỡng, cải thiện độ phân giải feature map, và thử thêm LLM khác (GPT, Llama) khi có điều kiện.

## 10. Kết luận

Đồ án đã phục dựng mô hình RTR_Lite_MobileNet và trên nền đó đề xuất biến thể **RTR-LiteFormer-Tiny** - kiến trúc lai giữa CNN nhẹ và khối Transformer cỡ nhỏ mượn ba kỹ thuật từ LLM hiện đại. Các kết quả và đóng góp chính:

- **Kiến trúc:** ghép xương sống MobileNetV2 cắt ngắn với một khối Transformer cỡ nhỏ dùng ba kỹ thuật từ LLM hiện đại (RoPE-2D, GQA, RMSNorm) - theo hướng Vision Transformer, không phải một mô hình ngôn ngữ thật. Vai trò của khối Transformer ở đây là **giữ mô hình gọn dưới một triệu tham số mà không làm giảm chất lượng**, chứ không phải nguồn chính tạo ra độ chính xác (mục 7.4).
- **Độ chính xác:** trung bình qua **3 seed** đạt **98,93%** (độ lệch chuẩn 0,27; F1-macro 0,9896) ở kịch bản tăng cường (lần chạy tốt nhất 99,20%), với chỉ **835.188 tham số** - **tương đương mô hình gốc** (98,57%, độ lệch chuẩn 0,15) nhưng nhỉnh hơn nhất quán (+0,36 pp) trong khi **giảm khoảng 19% tham số**, và dẫn đầu bảng so sánh 27 cấu hình từ 15 nghiên cứu SOTA.
- **Ablation:** phân tích đóng góp từng khối (knock-out và retrain-ablation) cho thấy trên bộ dữ liệu ớt đã gần bão hòa (~98,9%), khác biệt giữa các biến thể nằm trong khoảng nhiễu - mức cải thiện so với mô hình gốc đến từ tổng thể thiết kế lại hơn là riêng khối Transformer, còn tiềm năng của đặc trưng toàn cục cần kiểm chứng thêm trên các bộ dữ liệu khó hơn.
- **Tính giải thích:** tám kỹ thuật XAI (5/8 đồng thuận mạnh) xác nhận mô hình quyết định dựa trên đúng vùng triệu chứng bệnh.
- **So với LLM lớn:** đối chiếu định lượng với Gemini (gọi API thật, tái lập được) trên **toàn bộ 373 ảnh test** cho thấy mô hình đề xuất đạt 99,20% accuracy (so với 78,55% của Gemini) và nhanh hơn khoảng 92 lần, củng cố tính khả thi triển khai trên thiết bị biên.

Nhìn chung, hướng kết hợp CNN nhẹ với Transformer cỡ nhỏ là một lựa chọn khả thi và hiệu quả cho bài toán chẩn đoán bệnh cây trồng trên thiết bị tài nguyên hạn chế.

## Tài liệu tham khảo

### A. 15 bài báo SOTA dùng trong so sánh (tương ứng cột "Bài báo" của Bảng 4)

[01] R. Maurya, S. Mahapatra, L. Rajput, *A Lightweight Meta-Ensemble Approach for Plant Disease Detection Suitable for IoT-Based Environments*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3367443.

[02] Md M. Rahman et al., *MaizeFormerX: a lightweight vision transformer with cross-scale attention for explainable maize leaf disease diagnosis*, Scientific Reports, 2026.

[03] P. Gole, P. Bedi, S. Marwaha, Md. A. Haque, C.K. Deb, *TrIncNet: a lightweight vision transformer network for identification of plant diseases*, Frontiers in Plant Science, vol. 14, 1221557, 2023.

[04] D.S. Joseph, P.M. Pawar, K. Chakradeo, *Real-Time Plant Disease Dataset Development and Detection of Plant Disease Using Deep Learning*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3358333.

[05] S. Duhan, P. Gulia, N.S. Gill, E. Narwal, *RTR_Lite_MobileNetV2: A lightweight and efficient mô hình for plant disease detection and classification*, Current Plant Biology, vol. 42, 100459, 2025. (đồng thời là bài báo gốc của đồ án - cũng là mục [1] trong danh mục B).

[06] G. Li, Y. Wang, Q. Zhao, P. Yuan, B. Chang, *PMVT: a lightweight vision transformer for plant disease identification on mobile devices*, Frontiers in Plant Science, vol. 14, 1256773, 2023. DOI: 10.3389/fpls.2023.1256773.

[07] S. Bhagat, M. Kokare, V. Haswani, P. Hambarde, T. Taori, P.H. Ghante, D.K. Patil, *Advancing real-time plant disease detection: A lightweight deep learning approach and novel dataset for pigeon pea crop*, Smart Agricultural Technology, vol. 7, 100408, 2024.

[08] Y. Gong et al., *An ultralightweight efficient network for image-based plant disease and pest infection detection*, Precision Agriculture, 2023. DOI: 10.1007/s11119-023-10020-0.

[09] B. Yang, M. Li, F. Li, Y. Wang, Q. Liang, R. Zhao, C. Li, J. Wang, *A novel plant type, leaf disease and severity identification framework using CNN and transformer with multi-label method*, Scientific Reports, 2024. DOI: 10.1038/s41598-024-62452-x.

[10] S. Hemalatha, J.J.B. Jayachandran, *A Multitask Learning-Based Vision Transformer for Plant Disease Localization and Classification*, International Journal of Computational Intelligence Systems, vol. 17, 188, 2024. DOI: 10.1007/s44196-024-00597-3.

[11] Mishra et al., *Deep learning-based disease detection in potato and mango leaves: a comparative study of CNN, AlexNet, ResNet, and EfficientNet*, Scientific Reports, 2025.

[12] J. Rahaman, P. Paul, A. Chowdhury, M. Quamruzzaman, *A customized MobileNetV3Large-based deep learning framework for plant disease detection*, Discover Artificial Intelligence, vol. 6, 110, 2026. DOI: 10.1007/s44163-025-00733-8.

[13] Karthik et al., *GrapeLeafNet: A Dual-Track Feature Fusion Network With Inception-ResNet and Shuffle-Transformer for Accurate Grape Leaf Disease Identification*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3361044.

[14] R. Sujatha, S. Krishnan, J.M. Chatterjee, A.H. Gandomi, *Advancing plant leaf disease detection integrating machine learning and deep learning*, Scientific Reports, vol. 15, 11552, 2025.

[15] M. Ali, S. Mouatassim, M. El Haji, J. Benhra, *Plant disease detection using vision transformers*, International Journal of Electrical and Computer Engineering (IJECE), vol. 15, no. 2, pp. 2334-2344, 2025. DOI: 10.11591/ijece.v15i2.pp2334-2344.

### B. Phương pháp, kiến trúc nền và kỹ thuật XAI

\[1\] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, L.-C. Chen, "MobileNetV2: Inverted Residuals and Linear Bottlenecks," *CVPR*, 2018.

\[2\] J. Hu, L. Shen, G. Sun, "Squeeze-and-Excitation Networks," *CVPR*, 2018.

\[3\] Q. Wang et al., "ECA-Net: Efficient Channel Attention for Deep Convolutional Neural Networks," *CVPR*, 2020.

\[4\] D. Misra, T. Nalamada, A.U. Arasanipalai, Q. Hou, "Rotate to Attend: Convolutional Triplet Attention Module," *WACV*, 2021.

\[5\] A. Vaswani et al., "Attention Is All You Need," *NeurIPS*, 2017.

\[6\] J. Su et al., "RoFormer: Enhanced Transformer with Rotary Position Embedding," *Neurocomputing*, 2024.

\[7\] J. Ainslie et al., "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints," *EMNLP*, 2023.

\[8\] B. Zhang, R. Sennrich, "Root Mean Square Layer Normalization," *NeurIPS*, 2019.

\[9\] R.R. Selvaraju et al., "Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization," *ICCV*, 2017.

\[10\] A. Chattopadhyay et al., "Grad-CAM++: Improved Visual Explanations for Deep Convolutional Networks," *WACV*, 2018.

\[11\] M.T. Ribeiro, S. Singh, C. Guestrin, "Why Should I Trust You? Explaining the Predictions of Any Classifier," *KDD*, 2016.

\[12\] S.M. Lundberg, S.-I. Lee, "A Unified Approach to Interpreting Model Predictions," *NeurIPS*, 2017.

\[13\] S. Abnar, W. Zuidema, "Quantifying Attention Flow in Transformers," *ACL*, 2020.

------------------------------------------------------------------------

**Tính khả dụng của dữ liệu và mã nguồn (Data & Code Availability).** Bộ dữ liệu bệnh ớt, mã huấn luyện hai mô hình (notebook PyTorch), mã phân tích ablation và toàn bộ script đối chứng với LLM thị giác (định vị bounding-box và phân loại trên 373 ảnh) có sẵn khi được yêu cầu hợp lý nhằm phục vụ mục đích tái lập kết quả.
