# ChiliEdgeNet: Mô hình lai CNN-Transformer nhẹ cho nhận diện bệnh cây ớt trên thiết bị biên

**Từ khóa:** chẩn đoán bệnh cây trồng, mô hình nhẹ, triển khai thiết bị biên, mô hình lai CNN-Transformer, AI giải thích được.

## Tóm tắt

Chẩn đoán sớm bệnh cây trồng rất quan trọng cho bảo vệ mùa màng, nhưng các mô hình học sâu chính xác cao thường quá nặng để chạy trên thiết bị biên mà người nông dân thực sự dùng. Từ mô hình nhẹ RTR_Lite_MobileNet, báo cáo này đề xuất **ChiliEdgeNet**, một mô hình lai CNN-Transformer cực nhẹ: xương sống MobileNetV2 được cắt tại `features[1:14]`, cho lưới đặc trưng 96 kênh 14×14 (196 token) đi vào một khối Transformer cỡ nhỏ tích hợp ba kỹ thuật tiết kiệm tham số vay mượn từ kiến trúc LLM — mã hóa vị trí quay hai chiều (2D-RoPE), chú ý truy vấn theo nhóm (GQA) và RMSNorm. Với **671.173 tham số** (2,7 MB, ít hơn 35% so với kiến trúc nền tảng), mô hình chạy hoàn toàn offline trên CPU ở 19,97 ms/ảnh và đạt 98,93% (kịch bản augmented) trên **ChiliEdge-DS**, bộ dữ liệu bệnh ớt do nhóm tự xây dựng. Đóng góp phương pháp trọng tâm là một cuộc kiểm toán thiết kế theo từng thành phần — ablation huấn luyện lại từ đầu, kiểm định McNemar ghép cặp từng ảnh, benchmark điều kiện suy giảm ở thời điểm kiểm thử, và ba kỹ thuật XAI thuộc ba nhóm cơ chế khác nhau — thay vì chỉ báo cáo một mô hình đã lắp ráp xong. Báo cáo mở rộng thêm phần cơ sở lý thuyết đầy đủ cho từng kỹ thuật được sử dụng (CNN, MobileNetV2, Vision Transformer, RoPE, GQA, RMSNorm, các kỹ thuật XAI, kiểm định thống kê) để phục vụ mục đích trình bày chuyên đề tốt nghiệp.

<!-- SUMMARY_CONTENT -->
Nội dung 1: Nghiên cứu lý thuyết và tổng quan bài toán
+ Đề mục 1: Tổng quan bài toán chẩn đoán bệnh cây trồng bằng thị giác máy tính và yêu cầu triển khai trên thiết bị biên.
+ Đề mục 2: Cơ sở lý thuyết về CNN, MobileNetV2, Vision Transformer và ba kỹ thuật tiết kiệm tham số vay mượn từ LLM (RoPE, GQA, RMSNorm).
+ Đề mục 3: Khảo sát các nghiên cứu liên quan (CNN nhẹ, Vision Transformer, kiến trúc lai CNN-Transformer) và xác định khoảng trống nghiên cứu.

Nội dung 2: Xây dựng và huấn luyện mô hình đề xuất
+ Đề mục 1: Thu thập, tiền xử lý và chia bộ dữ liệu ChiliEdge-DS (5 lớp, 2.461 ảnh).
+ Đề mục 2: Thiết kế kiến trúc ChiliEdgeNet — điểm cắt xương sống, khối Tiny Transformer, ba kỹ thuật tiết kiệm tham số.
+ Đề mục 3: Huấn luyện theo hai kịch bản Baseline và Augmented, cùng seed và quy trình.

Nội dung 3: Đánh giá, kiểm toán thiết kế và diễn giải mô hình
+ Đề mục 1: So sánh với 27 cấu hình SOTA phục dựng, ablation huấn luyện lại từ đầu ở cấp khối và cấp từng kỹ thuật, kiểm định thống kê McNemar/Wilson.
+ Đề mục 2: Benchmark độ bền trước điều kiện suy giảm (nhoè, thiếu sáng) áp ở thời điểm kiểm thử.
+ Đề mục 3: Diễn giải mô hình bằng XAI (Occlusion Sensitivity, Attention Rollout) và đối chiếu với một LLM thị giác tổng quát.
<!-- /SUMMARY_CONTENT -->

# CHƯƠNG 1: TỔNG QUAN

## 1.1 Lý do chọn đề tài

Cây ớt là một trong những loại cây trồng phổ biến ở nhiều vùng nông nghiệp Việt Nam, mang lại giá trị kinh tế đáng kể cho người nông dân. Bệnh trên cây ớt — như thán thư, xoăn lá, đốm lá, vàng lá — làm giảm đáng kể năng suất và chất lượng thu hoạch nếu không được phát hiện kịp thời. Trong thực tế sản xuất, người nông dân thường không có điều kiện tiếp cận chuyên gia nông nghiệp để chẩn đoán bệnh ngay tại thời điểm phát hiện triệu chứng, trong khi các giải pháp AI đám mây đòi hỏi kết nối Internet ổn định — điều không phải lúc nào cũng sẵn có ở khu vực canh tác.

Học sâu, đặc biệt là mạng nơ-ron tích chập (CNN), đã chứng minh hiệu quả cao trong bài toán phân loại bệnh cây trồng từ ảnh. Tuy nhiên, các mô hình đạt độ chính xác cao nhất thường có hàng triệu đến hàng chục triệu tham số, đòi hỏi phần cứng GPU mạnh để suy luận nhanh — không phù hợp để chạy trực tiếp trên điện thoại thông minh hoặc thiết bị nhúng giá rẻ mà người nông dân có thể sở hữu. Ngược lại, các mạng tích chập nhẹ giải quyết được ràng buộc kích thước nhưng, do bản chất cục bộ của phép tích chập, gặp khó khăn khi cần nắm bắt quan hệ giữa các vùng lá cách xa nhau — điều quan trọng với các triệu chứng lan tỏa như xoăn lá hay vàng lá. Vision Transformer nắm được quan hệ toàn cục nhờ cơ chế tự chú ý nhưng thường nặng hơn nhiều so với CNN nhẹ.

Kiến trúc lai CNN-Transformer là một hướng dung hòa hai đặc tính này, nhưng phần lớn công trình hiện có chỉ báo cáo độ chính xác trên một lần chạy, không kèm ablation kiểm soát phương sai, không kiểm chứng bằng nhiều kỹ thuật XAI, và quan trọng hơn — không đo xem từng thành phần kiến trúc có thực sự xứng đáng với số tham số nó chiếm dụng hay không. Đây là khoảng trống mà đề tài này hướng tới giải quyết: xây dựng một mô hình lai CNN-Transformer đủ nhẹ để triển khai trên thiết bị biên, đồng thời kiểm toán một cách có hệ thống từng lựa chọn thiết kế bằng ablation huấn luyện lại từ đầu và kiểm định thống kê nghiêm ngặt, thay vì chỉ báo cáo một mô hình đã lắp ráp hoàn chỉnh.

## 1.2 Mục tiêu nghiên cứu

Đề tài đặt ra các mục tiêu cụ thể sau:

1. Xây dựng bộ dữ liệu ảnh bệnh cây ớt tự thu thập (ChiliEdge-DS), phục vụ huấn luyện và đánh giá mô hình.
2. Thiết kế một kiến trúc lai CNN-Transformer nhẹ (dưới 700 nghìn tham số) cho bài toán phân loại 5 lớp bệnh/trạng thái cây ớt, có khả năng chạy offline trên CPU với độ trễ thấp.
3. Tích hợp và đánh giá định lượng ba kỹ thuật tiết kiệm tham số vay mượn từ kiến trúc mô hình ngôn ngữ lớn (LLM) — RoPE hai chiều, GQA và RMSNorm — vào khối Transformer thị giác.
4. Đánh giá mô hình một cách toàn diện: so sánh với các mô hình SOTA đã phục dựng, đo độ bền trước điều kiện chụp suy giảm (nhoè, thiếu sáng), và thực hiện ablation huấn luyện lại từ đầu ở cả cấp khối lẫn cấp từng kỹ thuật, kèm kiểm định thống kê (McNemar, khoảng tin cậy Wilson).
5. Diễn giải quyết định của mô hình bằng các kỹ thuật AI giải thích được (XAI) thuộc nhiều nhóm cơ chế khác nhau, và đối chiếu độc lập với một LLM thị giác tổng quát.

## 1.3 Đối tượng và phạm vi nghiên cứu

**Đối tượng nghiên cứu** là ảnh lá và quả ớt thuộc năm lớp: `anthracnose` (thán thư), `healthy` (khỏe), `leaf_curl` (xoăn lá), `leaf_spot` (đốm lá), `yellow_leaf` (vàng lá).

**Phạm vi nghiên cứu:**
- Về dữ liệu: bộ dữ liệu ChiliEdge-DS do nhóm tự thu thập thực địa tại miền Nam Việt Nam, ảnh được chụp trên phông nền trắng có kiểm soát — khác với ảnh điện thoại chụp trực tiếp ngoài đồng ruộng. Khoảng cách miền này được đánh giá một phần thông qua benchmark suy giảm và được nêu rõ là hạn chế ở Chương 8.
- Về mô hình: tập trung vào bài toán phân loại ảnh (classification), không mở rộng sang phát hiện đối tượng (detection) hay phân vùng (segmentation).
- Về đánh giá: các kết quả ablation và so sánh với kiến trúc nền tảng đều dựa trên một lần chạy (seed 42) kèm kiểm định thống kê ghép cặp, không phải trung bình nhiều seed — giới hạn này được trình bày minh bạch ở Chương 8.

## 1.4 Phương pháp nghiên cứu

Đề tài kết hợp nghiên cứu lý thuyết và thực nghiệm định lượng:

- **Nghiên cứu lý thuyết:** khảo sát cơ sở lý thuyết về CNN, MobileNetV2, Vision Transformer, các kỹ thuật tiết kiệm tham số trong LLM (RoPE, GQA, RMSNorm), và các kỹ thuật XAI thuộc nhiều nhóm cơ chế khác nhau.
- **Nghiên cứu thực nghiệm:** cài đặt và huấn luyện mô hình đề xuất cùng 27 cấu hình SOTA phục dựng từ 15 nghiên cứu liên quan, theo cùng một quy trình huấn luyện để đảm bảo so sánh công bằng.
- **Phương pháp kiểm định thống kê:** dùng kiểm định McNemar ghép cặp từng ảnh để đánh giá ý nghĩa thống kê của chênh lệch giữa hai mô hình trên cùng tập test, và khoảng tin cậy Wilson 95% để định lượng độ bất định của từng con số accuracy.
- **Phương pháp ablation:** huấn luyện lại từ đầu (không phải knock-out tại thời điểm suy luận) cho từng biến thể kiến trúc, nhằm đo đúng *đóng góp* của từng thành phần thay vì mức độ *phụ thuộc* của mạng đã huấn luyện vào thành phần đó.

## 1.5 Đóng góp của đề tài

- **ChiliEdgeNet**: mô hình lai CNN-Transformer chạy hoàn toàn offline trên CPU ở 19,97 ms/ảnh (2,7 MB), đạt 98,93% (augmented) và 97,86% (baseline) với 671.173 tham số — cao hơn kiến trúc nền tảng RTR_Lite_MobileNet [5] (98,12%) trong khi dùng ít hơn 35% tham số — dẫn đầu nhóm 27 cấu hình SOTA phục dựng.
- Xây dựng và công bố **ChiliEdge-DS**, bộ dữ liệu bệnh ớt tự thu thập thực địa tại miền Nam Việt Nam (5 lớp, 2.461 ảnh, chia sẵn cố định).
- Một **cuộc kiểm toán ở cấp thành phần**: benchmark suy giảm áp ở thời điểm kiểm thử, cộng ablation huấn luyện lại từ đầu ở cấp *khối* (Tiny Transformer) và cấp *từng kỹ thuật* (2D-RoPE, GQA, RMSNorm), mọi so sánh đều kiểm định từng ảnh trên đúng cùng 373 ảnh test. Kết luận trung tâm: 2D-RoPE và GQA không đánh đổi độ chính xác — tiết kiệm 41.472 tham số mà không mất độ chính xác đo được — còn RMSNorm thì có.
- Diễn giải mô hình bằng ba kỹ thuật XAI thuộc ba nhóm cơ chế khác nhau (Occlusion Sensitivity, Attention Rollout, Gradient SHAP), cùng một đối chứng zero-shot với một LLM thị giác tổng quát.
- Hệ thống hóa **cơ sở lý thuyết** đầy đủ cho toàn bộ kỹ thuật sử dụng trong đề tài, phục vụ mục đích trình bày chuyên đề tốt nghiệp.

## 1.6 Bố cục báo cáo

Phần còn lại của báo cáo được tổ chức thành tám chương và phần kết luận. Chương 2 trình bày cơ sở lý thuyết về CNN, MobileNetV2, Vision Transformer, ba kỹ thuật tiết kiệm tham số vay mượn từ LLM, cơ chế Triplet Attention, các kỹ thuật XAI, và phương pháp kiểm định thống kê được dùng xuyên suốt báo cáo. Chương 3 khảo sát các nghiên cứu liên quan và xác định khoảng trống nghiên cứu. Chương 4 trình bày phương pháp đề xuất: bộ dữ liệu ChiliEdge-DS và kiến trúc ChiliEdgeNet. Chương 5 trình bày thực nghiệm và kết quả: so sánh SOTA, độ bền trước suy giảm, ablation và nén mô hình. Chương 6 diễn giải mô hình bằng XAI và đối chiếu với LLM thị giác. Chương 7 giới thiệu ứng dụng web minh họa triển khai mô hình. Chương 8 trình bày các hạn chế và hướng phát triển. Cuối cùng là phần Kết luận và Tài liệu tham khảo.

# CHƯƠNG 2: CƠ SỞ LÝ THUYẾT

## 2.1 Bài toán phân loại ảnh bệnh cây trồng bằng học sâu

Phân loại ảnh bệnh cây trồng là bài toán học có giám sát: cho một ảnh đầu vào $x$, mô hình $f_\theta$ cần dự đoán nhãn lớp $\hat{y} = f_\theta(x) \in \{1, \dots, K\}$ trong đó $K$ là số lớp bệnh/trạng thái. Trước khi học sâu trở nên phổ biến, các phương pháp truyền thống dựa trên trích xuất đặc trưng thủ công (màu sắc, kết cấu, hình dạng vết bệnh) kết hợp bộ phân loại như SVM. Học sâu, đặc biệt là mạng nơ-ron tích chập (Convolutional Neural Network — CNN), thay thế bước trích xuất đặc trưng thủ công bằng các lớp tích chập học được trực tiếp từ dữ liệu, cho phép mô hình tự động học các đặc trưng phân cấp — từ cạnh, kết cấu ở lớp nông đến hình dạng vết bệnh phức tạp ở lớp sâu.

Hàm mất mát phổ biến cho bài toán phân loại nhiều lớp là cross-entropy:

$$\mathcal{L} = -\sum_{k=1}^{K} y_k \log(\hat{y}_k)$$

trong đó $y_k$ là nhãn thật dạng one-hot và $\hat{y}_k$ là xác suất dự đoán cho lớp $k$ sau lớp softmax cuối cùng. Toàn bộ mô hình trong báo cáo này — bao gồm ChiliEdgeNet và 27 cấu hình SOTA phục dựng — đều được huấn luyện end-to-end với hàm mất mát này (có làm mượt nhãn — label smoothing, xem Bảng 2).

## 2.2 Mạng nơ-ron tích chập và kiến trúc MobileNetV2

Lớp tích chập trượt một bộ lọc (kernel) qua ảnh đầu vào, tính tích chập cục bộ tại từng vị trí để tạo bản đồ đặc trưng (feature map). So với lớp kết nối đầy đủ, tích chập chia sẻ trọng số trên toàn bộ không gian ảnh, giảm đáng kể số tham số và khai thác tính bất biến dịch chuyển (translation invariance) của đặc trưng thị giác. Tuy nhiên, mỗi phép tích chập chỉ nhìn thấy một vùng cục bộ (trường nhận thức — receptive field) tại một thời điểm; để nắm được quan hệ giữa các vùng ảnh cách xa nhau, mạng cần xếp chồng nhiều lớp tích chập hoặc dùng lớp gộp (pooling) để mở rộng dần trường nhận thức.

**MobileNetV2** [16] là kiến trúc CNN nhẹ được thiết kế cho thiết bị di động, dựa trên hai ý tưởng chính:

- **Depthwise separable convolution**: tách một phép tích chập chuẩn thành hai bước — depthwise convolution (mỗi kênh đầu vào được tích chập riêng biệt bằng một bộ lọc không gian) và pointwise convolution (tích chập 1×1 để trộn thông tin giữa các kênh). Cách tách này giảm đáng kể số phép tính và số tham số so với tích chập chuẩn cùng kích thước, đặc biệt khi số kênh đầu ra lớn.
- **Inverted residual với linear bottleneck**: khác với khối residual truyền thống (nén số kênh ở giữa), MobileNetV2 mở rộng số kênh ở lớp giữa (theo hệ số giãn nở — expansion ratio) rồi nén lại ở đầu ra bằng một phép chiếu tuyến tính không có hàm kích hoạt phi tuyến (linear bottleneck), nhằm tránh mất thông tin khi biểu diễn đi qua không gian nhiều chiều bị nén bởi ReLU.

ChiliEdgeNet (Chương 4) sử dụng MobileNetV2 tiền huấn luyện trên ImageNet làm xương sống trích xuất đặc trưng, nhưng chỉ giữ lại các khối tích chập đầu (`features[1:14]`) thay vì toàn bộ mạng, với lý do trình bày chi tiết ở mục 4.2.1.

## 2.3 Vision Transformer và cơ chế tự chú ý

Kiến trúc Transformer, ban đầu được đề xuất cho xử lý ngôn ngữ tự nhiên, được Vision Transformer (ViT) [15] đưa vào thị giác máy tính bằng cách chia ảnh thành các ô lưới (patch) và coi mỗi ô như một "token", tương tự một từ trong câu văn bản. Mỗi token được chiếu tuyến tính thành một vector nhúng (embedding), cộng thêm thông tin vị trí (positional encoding) vì cơ chế tự chú ý (self-attention) vốn không có khái niệm thứ tự không gian.

Cơ chế tự chú ý tính toán, với mỗi token, một tổ hợp trọng số của mọi token khác trong chuỗi: mỗi token được chiếu thành ba vector — truy vấn (query), khóa (key) và giá trị (value) — độ tương đồng giữa vector truy vấn của token đang xét và vector khóa của mọi token khác (chuẩn hóa qua hàm softmax) quyết định trọng số dùng để tổ hợp các vector giá trị tương ứng. Multi-head attention chạy song song nhiều "đầu" chú ý với các phép chiếu truy vấn/khóa/giá trị khác nhau, cho phép mô hình học nhiều kiểu quan hệ khác nhau cùng lúc, rồi ghép kết quả lại.

Một khối Transformer chuẩn gồm một lớp tự chú ý và một mạng truyền thẳng nhiều lớp (MLP), mỗi lớp đều có kết nối tắt (residual connection) và chuẩn hóa (normalization) trước hoặc sau. Ưu điểm chính so với CNN là trường nhận thức toàn cục ngay từ lớp đầu tiên — mọi token có thể chú ý trực tiếp đến mọi token khác — phù hợp để nắm bắt các triệu chứng bệnh lan tỏa trên toàn bộ lá. Nhược điểm là độ phức tạp tính toán của tự chú ý tăng nhanh theo số token (bậc hai), và không có thiên kiến quy nạp cục bộ (inductive bias) như tích chập, nên thường cần nhiều dữ liệu huấn luyện hơn hoặc phải khởi tạo từ một xương sống CNN đã học đặc trưng cục bộ — chính là cách tiếp cận của ChiliEdgeNet.

## 2.4 Ba kỹ thuật tiết kiệm tham số vay mượn từ kiến trúc LLM

Các mô hình ngôn ngữ lớn (Large Language Model — LLM) hiện đại đã phát triển nhiều kỹ thuật để giảm số tham số và bộ nhớ mà không đánh đổi nhiều về chất lượng, do quy mô hàng tỉ tham số khiến mọi khoản tiết kiệm đều có giá trị lớn. Ba kỹ thuật sau đây, vốn thiết kế cho Transformer văn bản, được tích hợp vào khối Tiny Transformer thị giác của ChiliEdgeNet.

### 2.4.1 Rotary Position Embedding (RoPE)

Positional embedding học được (learned positional embedding) là phương án phổ biến nhất trong ViT gốc: một bảng tra cứu kích thước (số token × số chiều nhúng) được học cùng mô hình. Nhược điểm là tốn tham số và bị giới hạn cứng bởi số token đã cố định lúc huấn luyện.

RoPE [18] mã hóa vị trí bằng cách **xoay** từng cặp thành phần liên tiếp của vector truy vấn/khóa theo một góc tỉ lệ thuận với vị trí của token trong chuỗi, thay vì cộng thêm một vector học được như positional embedding truyền thống — về bản chất, mỗi cặp thành phần được nhân với một ma trận quay 2 chiều mà góc quay phụ thuộc vị trí token.

Tính chất quan trọng của phép quay này là mức độ tương đồng giữa truy vấn ở một vị trí và khóa ở vị trí khác chỉ phụ thuộc vào **vị trí tương đối** giữa hai token, không phụ thuộc vị trí tuyệt đối — một tính chất mã hóa vị trí tương đối tự nhiên mà không cần học thêm tham số nào. Với dữ liệu ảnh (lưới hai chiều), **2D-RoPE** áp dụng phép quay độc lập trên từng trục của lưới (hàng và cột), sao cho vị trí tương đối được mã hóa riêng theo cả hai chiều không gian.

Ưu điểm cốt lõi so với positional embedding học được: RoPE không tốn một tham số học nào, và không bị giới hạn bởi số token cố định lúc huấn luyện. Chương 4 áp dụng kỹ thuật này cho lưới đặc trưng 14×14 (196 token) của ChiliEdgeNet, và Chương 5 đo định lượng khoản tiết kiệm tham số so với phương án học được.

### 2.4.2 Grouped-Query Attention (GQA)

Trong multi-head attention chuẩn (MHA), mỗi đầu chú ý có bộ trọng số truy vấn, khóa, giá trị riêng — với $H$ đầu, cần $H$ bộ trọng số khóa/giá trị. GQA [19] chia $H$ đầu truy vấn thành $G$ nhóm ($G < H$), mỗi nhóm chia sẻ chung một cặp đầu khóa/giá trị, trong khi mỗi đầu truy vấn trong nhóm vẫn giữ trọng số truy vấn riêng. Trường hợp đặc biệt $G = 1$ là Multi-Query Attention (mọi đầu truy vấn chia sẻ một cặp khóa/giá trị duy nhất); trường hợp $G = H$ chính là MHA chuẩn.

GQA ban đầu được thiết kế để giảm dung lượng bộ nhớ đệm khóa/giá trị (KV-cache) khi LLM sinh văn bản tuần tự — bộ nhớ này tỉ lệ thuận với số đầu khóa/giá trị. Trong bối cảnh một bộ phân loại ảnh không có sinh tuần tự, lợi ích về bộ nhớ đó không còn ý nghĩa, nhưng khoản **tiết kiệm tham số** từ việc giảm số bộ trọng số khóa/giá trị vẫn có thật. ChiliEdgeNet dùng bốn đầu truy vấn chia sẻ hai đầu khóa/giá trị ($H=4$, $G=2$); Chương 5 đo xem khoản tiết kiệm này có phải trả giá bằng độ chính xác hay không.

### 2.4.3 RMSNorm

LayerNorm, phép chuẩn hóa phổ biến trong Transformer, chuẩn hóa mỗi vector đặc trưng bằng cách trừ trung bình và chia cho độ lệch chuẩn (gọi là **tái tâm hóa** — re-centering — và **tái tỉ lệ** — re-scaling), sau đó áp dụng một phép biến đổi affine học được gồm một hệ số nhân và một hệ số cộng (bias).

RMSNorm [20] giả thuyết rằng phần tái tâm hóa không phải là yếu tố quan trọng nhất của LayerNorm, mà chính phần tái tỉ lệ mới đóng vai trò ổn định huấn luyện. RMSNorm bỏ bước trừ trung bình và bỏ luôn tham số dịch (bias), chỉ chuẩn hóa mỗi vector theo căn bậc hai trung bình bình phương (root mean square) của chính nó rồi nhân với hệ số học được:

$$\text{RMSNorm}(x) = \frac{x}{\text{RMS}(x)} \odot \gamma, \qquad \text{RMS}(x) = \sqrt{\frac{1}{n}\sum_{i=1}^{n} x_i^2 + \epsilon}$$

Vì không còn tham số dịch, RMSNorm tiết kiệm đúng bằng số chiều của vector đặc trưng so với LayerNorm, cộng thêm lợi ích tính toán nhỏ (bỏ bước tính trung bình). Chương 5 sẽ cho thấy khoản tiết kiệm nhỏ này (384 tham số trong ChiliEdgeNet) là kỹ thuật LLM **duy nhất trong ba kỹ thuật** phải đánh đổi bằng độ chính xác đo được.

## 2.5 Cơ chế Triplet Attention

Triplet Attention [17] là một mô-đun chú ý nhẹ, không cần tham số học đáng kể, tính toán tương tác chéo giữa ba cặp chiều của tensor đặc trưng (kênh–cao, kênh–rộng, cao–rộng) thông qua ba nhánh xoay (rotate) và nén (Z-pool) song song, rồi tổng hợp lại. Ý tưởng cốt lõi là các mô-đun chú ý phổ biến trước đó (ví dụ Squeeze-and-Excitation) thường chỉ tính tương tác giữa các kênh mà bỏ qua tương tác không gian, trong khi Triplet Attention tính cả ba chiều tương tác cùng lúc với chi phí thấp. Kiến trúc nền tảng RTR_Lite_MobileNet [5] mà đề tài dựa vào đặt một cổng Triplet Attention ngay sau lớp tích chập đầu của MobileNetV2. Mục 4.2.3 trình bày lý do ChiliEdgeNet loại bỏ khối này.

## 2.6 Các kỹ thuật AI giải thích được (XAI)

Độ chính xác cao chưa đủ để tin cậy một mô hình phân loại ảnh: mô hình có thể đạt độ chính xác cao nhờ bám vào manh mối giả (ví dụ đặc điểm phông nền) thay vì đặc trưng bệnh thật sự — rủi ro đặc biệt đáng lưu ý khi mọi ảnh trong ChiliEdge-DS đều chụp trên nền trắng. Các kỹ thuật AI giải thích được (Explainable AI — XAI) giúp trực quan hóa vùng ảnh mà mô hình dựa vào để ra quyết định, chia thành các nhóm cơ chế khác nhau:

- **Nhóm dựa trên gradient/kích hoạt**: SHAP [26] — cụ thể là biến thể Gradient SHAP dùng trong đề tài này — dựa trên lý thuyết trò chơi hợp tác (giá trị Shapley) để phân bổ đóng góp của từng đặc trưng vào dự đoán, ước lượng bằng gradient kỳ vọng dọc theo một phân phối baseline, đảm bảo các tính chất công bằng về mặt lý thuyết.
- **Nhóm nhiễu loạn (perturbation-based)**: Occlusion Sensitivity [24] che từng vùng ảnh bằng một mảng màu trung tính (thường là màu xám) rồi đo mức sụt giảm xác suất của lớp dự đoán đúng — hoàn toàn **không nhìn vào bên trong mô hình** (không gradient, không trọng số, không kích hoạt), nên là bằng chứng độc lập với mọi giả định về kiến trúc, có thể áp dụng cho bất kỳ mô hình hộp đen nào.
- **Nhóm đọc nội tại Transformer**: Attention Rollout [22] đọc trực tiếp ma trận trọng số chú ý bên trong các khối Transformer đã huấn luyện, nhân dồn (rollout) qua các lớp để truy vết dòng chú ý từ token đầu ra ngược về lưới token đầu vào, tạo bản đồ cho biết token nào ảnh hưởng nhiều nhất đến quyết định cuối cùng.

Vì mỗi nhóm dựa trên một tập giả định khác nhau về cách "nhìn" vào mô hình, sự đồng thuận giữa các kỹ thuật thuộc nhiều nhóm cơ chế khác nhau là bằng chứng mạnh hơn nhiều so với các kỹ thuật cùng nhóm (vốn dễ cùng sai theo một kiểu hệ thống). Chương 6 áp dụng nguyên tắc này, dùng ba kỹ thuật thuộc ba nhóm cơ chế khác nhau làm bằng chứng: Occlusion Sensitivity (nhiễu loạn, hộp đen), Attention Rollout (đọc nội tại khối Transformer) và Gradient SHAP (dựa trên gradient/kích hoạt).

## 2.7 Phương pháp kiểm định thống kê

Với một tập test kích thước hữu hạn (373 ảnh trong báo cáo này), chênh lệch nhỏ giữa hai mô hình (ví dụ 1-2 ảnh) có thể chỉ là nhiễu ngẫu nhiên của cách chia dữ liệu, không phản ánh một khác biệt kiến trúc thật sự. Hai công cụ thống kê được dùng xuyên suốt Chương 5 để phân biệt tín hiệu thật khỏi nhiễu ngẫu nhiên.

### 2.7.1 Khoảng tin cậy Wilson

Với một tỉ lệ quan sát được $\hat{p}$ (ví dụ accuracy) trên $n$ mẫu, khoảng tin cậy Wilson [31] cho ước lượng khoảng tin cậy chính xác hơn khoảng Wald (chuẩn) thông thường khi $\hat{p}$ gần 0 hoặc gần 1 — đúng trường hợp accuracy quanh 98-99% trong báo cáo này:

$$\hat{p}_{Wilson} = \frac{\hat{p} + \dfrac{z^2}{2n} \pm z\sqrt{\dfrac{\hat{p}(1-\hat{p})}{n} + \dfrac{z^2}{4n^2}}}{1 + \dfrac{z^2}{n}}$$

với $z = 1{,}96$ ứng với độ tin cậy 95%. Mọi con số accuracy trong Chương 5 đều kèm khoảng tin cậy Wilson 95% ở $n = 373$, giúp người đọc đánh giá đúng mức độ chắc chắn của từng con số thay vì chỉ nhìn một giá trị điểm.

### 2.7.2 Kiểm định McNemar ghép cặp

Khi so sánh hai mô hình được đánh giá trên **cùng một tập ảnh test**, kiểm định McNemar [30] là công cụ phù hợp hơn nhiều so với so sánh trực tiếp hai con số accuracy, vì nó khai thác thông tin ghép cặp (mô hình nào đúng/sai trên từng ảnh cụ thể) thay vì chỉ so sánh hai tỉ lệ tổng hợp độc lập. Với bảng liền kề 2×2 giữa hai mô hình trên cùng tập ảnh:

| | Mô hình B đúng | Mô hình B sai |
|---|---|---|
| **Mô hình A đúng** | $a$ | $b$ |
| **Mô hình A sai** | $c$ | $d$ |

chỉ hai ô lệch nhau $b$ (A đúng, B sai) và $c$ (A sai, B đúng) mang thông tin phân biệt hai mô hình; $a$ và $d$ (hai mô hình đồng ý) không đóng góp. Thống kê kiểm định (dạng hiệu chỉnh liên tục cho mẫu vừa/nhỏ):

$$\chi^2 = \frac{(|b - c| - 1)^2}{b + c}$$

so với phân phối $\chi^2$ một bậc tự do; với $b+c$ nhỏ, kiểm định nhị thức chính xác (exact binomial test) trên $b$ trong $b+c$ phép thử với xác suất kỳ vọng 0,5 được dùng thay thế để tránh sai số xấp xỉ. Giá trị $p$ nhỏ (thường ngưỡng 0,05) cho biết chênh lệch giữa hai mô hình khó có khả năng chỉ là nhiễu ngẫu nhiên. Chương 5 báo cáo mọi so sánh ablation dưới dạng cặp $b/c$ và giá trị $p$ tương ứng, cùng lưu ý về hiệu chỉnh Bonferroni khi thực hiện nhiều phép kiểm định trên cùng một tập dữ liệu.

# CHƯƠNG 3: CÁC NGHIÊN CỨU LIÊN QUAN

## 3.1 Tiêu chí lựa chọn nhóm baseline

27 cấu hình so sánh ở Bảng 3 (Chương 5) đến từ 15 nghiên cứu được chọn theo bốn tiêu chí: (i) công trình bình duyệt công bố 2023-2026 về phân loại bệnh cây trồng dựa trên ảnh; (ii) có trọng tâm kiến trúc rõ ràng về khả năng triển khai (CNN nhẹ / ViT / lai) hoặc là nghiên cứu so sánh diện rộng CNN-ViT; (iii) mô tả kiến trúc đủ chi tiết (cấu hình lớp, số chiều nhúng, số đầu chú ý) để phục dựng trung thực mà không cần liên hệ tác giả; (iv) phủ đủ bốn hướng nghiên cứu trình bày dưới đây thay vì chỉ chọn họ mạnh nhất. Các nghiên cứu bị loại khi hướng tới phát hiện/phân vùng thay vì phân loại, hoặc khi không thể tái dựng kiến trúc rõ ràng từ mô tả trong bài báo gốc. Nhóm baseline vì vậy đại diện cho dòng nghiên cứu **hướng triển khai** trong ba năm gần đây, không phải một khảo sát toàn diện của toàn bộ lĩnh vực; mỗi mô hình đều do nhóm tự phục dựng theo một quy trình chung (Bảng 2, Chương 5), nên các con số ở Bảng 3 đo tính cạnh tranh dưới cùng điều kiện thực nghiệm, không phải số liệu do các tác giả gốc công bố.

## 3.2 CNN nhẹ cho phân loại bệnh cây trồng

Nhóm nghiên cứu này giữ số tham số thấp bằng các khối chú ý hiệu quả hoặc cấu trúc khối gọn nhẹ. **RTR_Lite_MobileNetV2** [5] — kiến trúc nền tảng mà đề tài này dựa vào và cải tiến — gắn thêm Triplet Attention [17] và một khối residual có cổng chú ý không gian vào xương sống MobileNetV2 [16]. **ULEN** [8] đẩy thiết kế siêu nhẹ xuống chỉ 28 nghìn tham số, phù hợp các thiết bị cực kỳ hạn chế tài nguyên. **MRW-CNN** [4] và **Lite-MDC** [7] hướng tới triển khai thời gian thực ngoài đồng ruộng, đi kèm bộ dữ liệu tự thu thập riêng của từng nghiên cứu. **CustomMNetV3L** [12] tùy biến MobileNetV3-Large cho bài toán phân loại bệnh cây trồng. Điểm chung của cả nhóm là bản chất thuần tích chập, chỉ suy luận cục bộ tại mỗi lớp, phải xếp chồng nhiều lớp để mở rộng trường nhận thức.

## 3.3 Vision Transformer cho phân loại bệnh cây trồng

Vision Transformer nắm được quan hệ toàn cục ngay từ lớp đầu tiên nhưng thường nặng hơn CNN nhẹ đáng kể. **ViT** [15] là kiến trúc gốc, chia ảnh thành các patch cố định và xử lý như chuỗi token. **TrIncNet** [3] thay đổi cách token hóa theo kiểu khối Inception (đa tỉ lệ) trước khi đưa vào Transformer. **PMVT** [6] được thiết kế hướng tới thiết bị di động nhưng vẫn giữ toàn bộ kiến trúc ViT. **PDLC-ViT** [10] là một mô hình đa nhiệm, vừa định vị (localization) vừa phân loại bệnh, làm tăng độ phức tạp và số tham số so với các mô hình chỉ phân loại thuần túy.

## 3.4 Kiến trúc lai CNN-Transformer

Nhóm kiến trúc lai gần nhất với ChiliEdgeNet kết hợp một xương sống CNN trích xuất đặc trưng cục bộ với một khối Transformer nắm bắt quan hệ toàn cục. **GrapeLeafNet** [13] hợp nhất Inception-ResNet với Shuffle-Transformer qua hai nhánh song song. **MaizeFormerX** [2] thêm cơ chế chú ý xuyên tỉ lệ (cross-scale attention) để kết hợp đặc trưng ở nhiều độ phân giải. **LDI-NET** [9] kết hợp nhánh CNN và nhánh Transformer cho bài toán đa nhãn, dự đoán đồng thời loại cây, loại bệnh và mức độ nghiêm trọng. Cả ba mô hình này đều có số tham số trong khoảng 3-9 triệu — nặng hơn ChiliEdgeNet (671.173 tham số) từ 4 đến 13 lần.

## 3.5 Các nghiên cứu so sánh diện rộng

Một số nghiên cứu không đề xuất kiến trúc mới mà tập trung đối chuẩn (benchmark) nhiều họ mô hình sẵn có. **Mishra và cộng sự** [11] so sánh các họ CNN cổ điển (AlexNet, ResNet, EfficientNet) trên bài toán phân loại bệnh khoai tây và xoài. **Sujatha và cộng sự** [14] ghép đặc trưng sâu trích từ InceptionV3 với bộ phân loại SVM truyền thống — một cách tiếp cận lai giữa học sâu và học máy cổ điển. **Maurya và cộng sự** [1] xây dựng một mô hình meta-ensemble nhẹ, tổ hợp nhiều mô hình con nhỏ, hướng tới triển khai trên môi trường IoT.

## 3.6 Khoảng trống nghiên cứu

Từ khảo sát trên, ba khoảng trống nổi bật định hướng cho đề tài này. Thứ nhất, về **kiến trúc**: các mô hình lai hiện có đạt độ chính xác tốt nhưng đều nặng hơn đáng kể so với nhóm CNN nhẹ thuần túy, chưa khai thác các kỹ thuật tiết kiệm tham số đã được kiểm chứng trong lĩnh vực LLM. Thứ hai, về **phương pháp đánh giá**: phần lớn công trình xếp hạng mô hình chỉ bằng độ chính xác trên ảnh sạch của một lần chia dữ liệu, không có ablation kiểm soát phương sai hay kiểm định thống kê ghép cặp, và không đánh giá độ bền trước điều kiện chụp thực tế (nhoè, thiếu sáng). Thứ ba, về **tính minh bạch của thiết kế**: các công trình thường báo cáo một mô hình đã lắp ráp hoàn chỉnh mà không đo xem từng thành phần kiến trúc có thực sự xứng đáng với số tham số nó chiếm dụng hay không — nghĩa là không phân biệt được thành phần nào thật sự cần thiết và thành phần nào chỉ làm tăng độ phức tạp mà không cải thiện độ chính xác đo được.

ChiliEdgeNet, trình bày ở Chương 4, giải quyết khoảng trống thứ nhất bằng cách tích hợp ba kỹ thuật tiết kiệm tham số từ LLM vào một khối Transformer thị giác cỡ nhỏ đặt sau một xương sống MobileNetV2 được cắt ngắn có chủ đích. Chương 5 và Chương 6 giải quyết khoảng trống thứ hai và thứ ba bằng benchmark điều kiện suy giảm, kiểm định McNemar ghép cặp từng ảnh, và ablation huấn luyện lại từ đầu ở cả cấp khối lẫn cấp từng kỹ thuật.

# CHƯƠNG 4: PHƯƠNG PHÁP ĐỀ XUẤT

## 4.1 Bộ dữ liệu ChiliEdge-DS

**ChiliEdge-DS** gồm ảnh lá và quả ớt thuộc năm lớp — `anthracnose` (thán thư), `healthy` (khỏe), `leaf_curl` (xoăn lá), `leaf_spot` (đốm lá), `yellow_leaf` (vàng lá) — thu thập thực địa tại miền Nam Việt Nam, chia sẵn thành `train`/`val`/`test` (1.597 / 491 / 373; tổng 2.461) và giữ nguyên xuyên suốt toàn bộ báo cáo để kết quả phản ánh đúng khả năng tổng quát hóa trên dữ liệu chưa thấy. Ảnh được chụp trên phông nền trắng để làm nổi bật vùng bệnh, ở độ phân giải gốc khoảng 12.000×9.000 pixel rồi resize về 300×300 trước khi lưu trữ.

**Bảng 1. Phân bố theo lớp của ChiliEdge-DS trên lần chia cố định.**

| Lớp | Train | Val | Test | Tổng |
|---|---|---|---|---|
| anthracnose | 264 | 81 | 62 | 407 |
| healthy | 334 | 102 | 78 | 514 |
| leaf_curl | 328 | 104 | 82 | 514 |
| leaf_spot | 326 | 101 | 76 | 503 |
| yellow_leaf | 345 | 103 | 75 | 523 |
| **Tổng** | **1.597** | **491** | **373** | **2.461** |

![Hình 1. Phân bố số ảnh theo lớp và theo tập train/val/test của ChiliEdge-DS.](../figs/c14_class_distribution.png)

Bộ dữ liệu gần cân bằng — trên tập train, tỉ lệ lớp lớn nhất/nhỏ nhất là 345/264 = 1,31 < 1,5 (in ra trực tiếp từ code: `Balanced (ratio=1.31)`); tính trên tổng cả ba tập thì tỉ lệ là 523/407 = 1,29, cùng kết luận — nên đề tài không áp dụng class weighting khi huấn luyện, và F1 macro (Chương 4.3) không bị méo bởi một lớp chiếm ưu thế số lượng. Cần lưu ý rằng nền trắng là điều kiện thu thập **có kiểm soát**, khác với ảnh điện thoại chụp trực tiếp ngoài đồng ruộng với nền lá/đất phức tạp; mục 5.3 đánh giá một phần khoảng cách này thông qua các phép suy giảm áp ở thời điểm kiểm thử, và mục 8.1 nêu rõ phần chưa được đánh giá đầy đủ.

## 4.2 Kiến trúc ChiliEdgeNet

Trường nhận thức giới hạn của tích chập (mục 2.2) khiến MobileNetV2 chủ yếu học đặc trưng cục bộ, trong khi triệu chứng như xoăn lá, vàng lá lan tỏa toàn bộ bề mặt lá và cần quan hệ giữa các vùng cách xa nhau — đúng thế mạnh của cơ chế tự chú ý (mục 2.3). ChiliEdgeNet vì vậy cắt ngắn xương sống MobileNetV2 và thay phần đuôi bằng một khối Transformer làm việc trên các ô lưới đặc trưng như token ảnh.

### 4.2.1 Điểm cắt xương sống MobileNetV2

Đề tài cắt xương sống tại `features[1:14]`, cho bản đồ đặc trưng **96 kênh 14×14** từ ảnh đầu vào 224×224, tức **196 token** đưa vào khối Transformer. Lựa chọn này mang tính cơ học chứ không tùy tiện: trong MobileNetV2, `features[14]` là tầng có bước nhảy (stride) tổng cộng 32, nên nếu cắt *sau* tầng này, lưới đặc trưng sẽ sập xuống còn **7×7 (49 token)** — ở độ phân giải đó, các phép tích chập phía trước đã tích hợp thông tin trên gần như toàn bộ ảnh vào mỗi ô lưới, khiến khối Transformer phía sau gần như không còn quan hệ không gian thật sự nào để học thêm. Mọi điểm cắt từ `features[1:8]` đến `features[1:14]` đều giữ nguyên lưới 14×14; một phép quét sơ bộ trên các điểm cắt này đã chọn điểm cắt 14 — điểm sâu nhất trong nhóm giữ được lưới 14×14, do đó tận dụng được nhiều lớp đặc trưng tích chập nhất có thể trước khi chuyển sang xử lý bằng attention.

Lưới 14×14 còn mang lại lợi ích trực tiếp cho khả năng diễn giải: bản đồ Attention Rollout ở Chương 6 có độ phân giải **14×14 thay vì 7×7** — mịn gấp bốn lần, đủ để khoanh vùng triệu chứng thay vì chỉ chỉ ra một góc phần tư của ảnh.

### 4.2.2 Đường đi của đặc trưng qua mô hình

Luồng xử lý của ChiliEdgeNet gồm các bước sau:

1. Ảnh đầu vào 224×224×3 đi qua các khối tích chập đầu của MobileNetV2 (`features[1:14]`), cho bản đồ đặc trưng 96×14×14.
2. Một tích chập 1×1 nén 96 kênh xuống số chiều nhúng 128, chuẩn bị cho khối Transformer.
3. 196 ô lưới (14×14) được coi như 196 token ảnh, đi vào khối Tiny Transformer (một lớp, tích hợp 2D-RoPE, GQA và RMSNorm — mục 4.2.3).
4. Lấy trung bình đặc trưng theo chiều token (average pooling theo token) để thu về một vector 128 chiều duy nhất.
5. Một lớp tuyến tính (fully-connected) ánh xạ vector này sang 5 lớp đầu ra, qua softmax để có xác suất từng lớp.

### 4.2.3 Tích hợp ba kỹ thuật tiết kiệm tham số

Bất chấp tên gọi có yếu tố "Former" gợi liên tưởng ngôn ngữ, ChiliEdgeNet **hoàn toàn là một mô hình thị giác và không chứa thành phần ngôn ngữ nào** — không bộ mã hóa văn bản, không tokenizer, không trọng số ngôn ngữ tiền huấn luyện. Mô hình được huấn luyện end-to-end chỉ trên ảnh với hàm mất mát cross-entropy (mục 2.1), như một bộ phân loại thông thường. Về mặt kiến trúc, khối Tiny Transformer là một Vision Transformer tiêu chuẩn (mục 2.3), chỉ khác ở ba kỹ thuật tiết kiệm tham số trình bày lý thuyết tại mục 2.4, áp dụng cụ thể như sau:

- **2D-RoPE** (mục 2.4.1) xoay vector truy vấn/khóa theo góc phụ thuộc tọa độ trên từng trục của lưới 14×14, mã hóa vị trí hai chiều **mà không tốn một tham số học nào** — so với positional embedding học được vốn cần một bảng kích thước 196×128 = **25.088 tham số**.
- **GQA** (mục 2.4.2) cho bốn đầu truy vấn chia sẻ hai đầu khóa/giá trị, tiết kiệm **16.384 tham số** chú ý so với multi-head attention chuẩn (bốn đầu khóa/giá trị riêng biệt).
- **RMSNorm** (mục 2.4.3) bỏ phần trừ trung bình và tham số dịch của LayerNorm, tiết kiệm **384 tham số**.

Ba lựa chọn này cộng lại tiết kiệm **41.856 tham số (5,9% mô hình)**. Mục 5.5 (Chương 5) đo — từng kỹ thuật một, bằng ablation huấn luyện lại từ đầu — xem khoản tiết kiệm đó có phải trả giá bằng độ chính xác đo được hay không.

Song song với việc cắt gọn tham số ở khối Transformer, ChiliEdgeNet cũng **không giữ lại** hai khối kế thừa từ kiến trúc nền tảng [5] — Triplet Attention [17] (mục 2.5) và một khối residual có cổng chú ý không gian (RES_Block), cả hai vốn đặt ngay sau lớp tích chập đầu — vì một khảo sát thiết kế sơ bộ ở giai đoạn đầu đề tài cho thấy cả hai không xứng đáng với phần tham số chiếm dụng. `class ChiliEdgeNet` từ NB1 trở đi vì vậy không còn chứa hai khối này dưới bất kỳ hình thức nào.

### 4.2.4 Tổng số tham số mô hình

Với nhúng 128 chiều, một lớp Transformer, tỉ lệ mở rộng MLP bằng 2 và dropout 0,1, ChiliEdgeNet có tổng cộng **671.173 tham số** — **ít hơn 35%** so với kiến trúc nền tảng RTR_Lite_MobileNet [5] (1.032.568 tham số), tương ứng dung lượng lưu trữ khoảng 2,7 MB ở định dạng FP32. Bảng 13 tổng hợp lại toàn bộ siêu tham số của khối Tiny Transformer đã đề cập rải rác ở trên, tập hợp tại đây để tiện tra cứu.

**Bảng 13. Siêu tham số khối Tiny Transformer.**

| Siêu tham số | Giá trị |
|---|---|
| Số chiều nhúng (embedding dim) | 128 |
| Số lớp Transformer | 1 |
| Số token đầu vào | 196 (lưới 14×14) |
| Số đầu truy vấn (GQA) | 4 |
| Số đầu khóa/giá trị (GQA) | 2 |
| Tỉ lệ mở rộng MLP | 2 |
| Dropout | 0,1 |
| Mã hóa vị trí | 2D-RoPE (không tham số) |
| Chuẩn hóa | RMSNorm |
| Tổng tham số toàn mô hình | 671.173 |

## 4.3 Độ đo đánh giá

Báo cáo dùng các độ đo sau, thống nhất xuyên suốt Chương 5:

- **Accuracy (độ chính xác top-1)** và **F1-score trung bình macro** (để các lớp thiểu số có trọng số ngang nhau, không bị lớp đa số chi phối):

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}, \qquad \text{F1-score} = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

- **Tổng số tham số** (Total Parameters), đo bằng công cụ `torchinfo.summary()`.
- **Khoảng tin cậy Wilson 95%** (công thức tại mục 2.7.1) đi kèm mọi con số accuracy trên tập test 373 ảnh.
- **Kiểm định McNemar ghép cặp từng ảnh** (công thức tại mục 2.7.2) cho mọi so sánh giữa hai mô hình trên cùng tập ảnh.

# CHƯƠNG 5: THỰC NGHIỆM VÀ KẾT QUẢ

## 5.1 Thiết lập thực nghiệm

Thí nghiệm chạy trên Kaggle (GPU NVIDIA Tesla T4), PyTorch 2.10, huấn luyện mỗi mô hình theo hai kịch bản — **baseline** và **augmented** — theo cấu hình ở Bảng 2; tập val/test không tăng cường dữ liệu ở cả hai kịch bản. Checkpoint val tốt nhất luôn được nạp lại trước khi đánh giá trên tập test. Mọi biến thể — mô hình đề xuất và toàn bộ ablation — dùng **seed 42** và được khởi tạo lại từ seed đó trước mỗi lần chạy, nên các biến thể chỉ khác nhau đúng ở thành phần bị thay đổi có chủ đích.

**Bảng 2. Cấu hình huấn luyện.**

| Mục | Giá trị |
|---|---|
| Ảnh vào | 224×224 |
| Transform baseline | Resize, ToTensor, Normalize |
| Transform augmented | Xoay 30°, ColorJitter, lật ngang, affine |
| Epoch | 30 |
| Batch size | 32 |
| Hàm mất mát | Cross-entropy, label smoothing 0,05 |
| Lịch học | Warmup tuyến tính 10% → cosine decay |
| Tốc độ học (backbone / khối mới) | 1e-4 / 1e-3 |
| Seed | 42 (mọi biến thể) |

![Hình 2. Đường cong Loss và Accuracy qua 30 epoch, kịch bản Baseline.](../figs/c14_curve_s1.png)

![Hình 3. Đường cong Loss và Accuracy qua 30 epoch, kịch bản Augmented.](../figs/c14_curve_s2.png)

Cả hai kịch bản đều hội tụ ổn định: loss train/val giảm nhanh trong 5 epoch đầu rồi bão hòa, không xuất hiện dấu hiệu overfitting nghiêm trọng (đường val không tách xa đường train). Ở kịch bản augmented (Hình 3), đường loss và accuracy dao động nhẹ hơn ở các epoch cuối do nhiễu từ tăng cường dữ liệu, nhưng vẫn hội tụ về cùng vùng giá trị với kịch bản baseline.

**Về số lần chạy và cách kiểm định.** Kết quả của mô hình đề xuất và các ablation là **một lần chạy (seed 42)** — lựa chọn có chủ đích, bù lại bằng quy trình kiểm định chặt hơn thay vì trung bình nhiều seed. Với 373 ảnh test, mỗi ảnh trị giá 0,27 điểm phần trăm (pp), nên trung bình ± độ lệch chuẩn trên vài seed vẫn không đủ khả năng phân giải để tách các mô hình nằm trong dải 98-99% (mục 8.1). Thay vào đó, mọi so sánh giữa hai mô hình dùng **kiểm định McNemar ghép cặp từng ảnh** (mục 2.7.2) trên **đúng cùng 373 ảnh**, trả lời trực tiếp câu hỏi "chênh lệch này có nằm trong nhiễu ngẫu nhiên không" mà không cần ước lượng phương sai giữa các lần chạy độc lập. Mỗi dòng McNemar báo cáo **b / c**: số ảnh mô hình thứ nhất đúng còn mô hình thứ hai sai, và ngược lại. Mọi mô hình trong báo cáo, kể cả kiến trúc nền tảng [5] được đem ra so sánh, đều được đánh giá ở cùng seed 42 dưới cùng quy trình, nên phép so sánh ở mục 5.2 là so sánh cùng điều kiện.

**Cách đo độ trễ suy luận.** Con số CPU dùng xuyên suốt (**19,97 ms/ảnh**, 50,1 ảnh/giây) đo trên CPU của chính máy ảo Kaggle dùng để huấn luyện — Intel® Xeon® @ 2,00 GHz, 4 lõi logic — bằng PyTorch 2.10 (FP32), batch 1, 10 vòng làm nóng rồi 50 vòng đo. Trên cùng máy đó, một GPU Tesla T4 cho 5,28 ms/ảnh ở batch 1 và 0,83 ms/ảnh ở batch 32. Hai lưu ý quan trọng: đây là **CPU x86 hạng máy chủ, không phải phần cứng biên thật** (mục 8.1), và số tham số **không** phải chỉ báo gián tiếp đáng tin cậy cho tốc độ suy luận — giữ lưới đặc trưng ở 14×14 thay vì 7×7 (mục 4.2.1) khiến các tầng tích chập cuối phải xử lý trên gấp bốn lần số vị trí không gian. Số tham số quyết định dung lượng bộ nhớ cần thiết; độ phân giải bản đồ đặc trưng quyết định thời gian chạy thực tế. Báo cáo trình bày cả hai chỉ số một cách tách biệt.

## 5.2 So sánh với các mô hình SOTA

Mô hình đề xuất đạt **97,86%** (F1-macro 0,9790, recall-macro 0,9787) ở kịch bản baseline và **98,93%** (F1-macro 0,9897) ở kịch bản augmented — cả hai số đã xác nhận lại trực tiếp trên checkpoint cuối cùng (671.173 tham số, mục 4.2.4). Bảng 3 đặt kết quả này bên cạnh toàn bộ 27 cấu hình phục dựng từ 15 nghiên cứu SOTA theo cùng quy trình (Bảng 2): mô hình đề xuất nằm trong nhóm dẫn đầu về độ chính xác trong khi thuộc nhóm nhẹ nhất về số tham số. Do các baseline chỉ phục dựng một lần chạy và không được tinh chỉnh riêng cho bộ dữ liệu này, Bảng 3 nên được đọc là tính cạnh tranh dưới một quy trình chung, không phải một xếp hạng dứt khoát về bản chất các kiến trúc.

**So sánh với kiến trúc nền tảng.** Đây là phép so sánh mà luận điểm trung tâm của báo cáo dựa vào. Phục dựng ở cùng seed 42 và cùng quy trình, ChiliEdgeNet đạt **98,93%** ở kịch bản augmented, cao hơn RTR_Lite_MobileNet [5] (**98,12%**, F1-macro 0,9821) **+0,81 pp — tương đương 3 ảnh trên 373** — đồng thời chỉ dùng **671.173 so với 1.032.568 tham số, ít hơn 35%**. Đây là kết quả then chốt của đề tài: chính xác hơn và nhẹ hơn cùng lúc, không đánh đổi.

Chênh lệch 3 ảnh là nhỏ và cần được đọc đúng độ tin cậy của nó: hai khoảng tin cậy Wilson 95% ([96,18; 99,09] và [97,28; 99,58]) chồng lấn nhau khá nhiều — trần của một tập test 373 ảnh không đủ độ phân giải để tách hai mô hình cùng quanh 99%, và RTR_Lite chỉ có một lần chạy để đối chiếu (mục 8.1). Phần đóng góp **không** phụ thuộc vào độ nhiễu này, và vì vậy là điều báo cáo nhấn mạnh nhất, chính là **hiệu quả tham số** — số tham số là con số chính xác tuyệt đối, không cần kiểm định thống kê nào cả. Độ chính xác trên ảnh sạch cũng không phải trục duy nhất đáng quan tâm với một công cụ hướng tới triển khai ngoài đồng; mục 5.3 đánh giá các điều kiện suy giảm, nơi hai *kịch bản huấn luyện* tách nhau rất rõ dù hai *kiến trúc* thì không.

**Bảng 3. Độ chính xác hai kịch bản, F1-macro và số tham số trên bộ dữ liệu ớt.** *(Các dòng baseline là một lần chạy seed 42 theo cùng quy trình; mỗi họ mô hình chỉ giữ biến thể chính xác cao nhất. Chênh lệch dưới khoảng 1 pp tương ứng chưa tới 4 ảnh trên 373, nằm trong khoảng tin cậy Wilson và không nên đọc như thứ hạng đáng tin — xem mục 8.1. Hai cột của ChiliEdgeNet đều đã xác nhận trực tiếp trên checkpoint cuối cùng 671.173 tham số.)*

| Mô hình | Acc Baseline (%) | Acc Augmented (%) | F1-macro (Aug) | Tham số |
|---|---|---|---|---|
| **ChiliEdgeNet (đề xuất)** | **97,86** | **98,93** | **0,9897** | **671.173** |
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
| ViT [15] | 72,39 | 73,99 | 0,7472 | 50.013.061 |
| MRW-CNN [4] | 74,26 | 73,73 | 0,7377 | 797.413 |
| PDLC-ViT [10] | 74,26 | 70,78 | 0,7054 | 17.547.269 |
| LDI-NET [9] | 70,78 | 68,63 | 0,6839 | 8.798.597 |

**Phân tích lỗi.** Trên 373 ảnh test (kịch bản augmented), mô hình sai 4 ảnh (Hình 4, theo `classification_report`: recall `leaf_spot` 0,9868 — 1 ảnh sai; recall `yellow_leaf` 0,96 — 3 ảnh sai; các lớp còn lại recall 1,0000). Cả bốn ảnh sai đều bị gán nhầm sang `leaf_curl` (3 trường hợp, kéo precision `leaf_curl` xuống 0,9647) hoặc `healthy` (1 trường hợp, kéo precision `healthy` xuống 0,9873) — không ảnh nào bị đọc thành `yellow_leaf`. Đây vẫn đúng ranh giới úa vàng/xoăn lá dễ nhầm lẫn, chỗ mà quan sát bằng mắt người cũng khó phân định dứt khoát, dù hướng nhầm cụ thể khác với một lần chạy trước đó. Ở kịch bản baseline (Hình 5), mô hình sai 8 ảnh (2 từ `leaf_spot`, 6 từ `yellow_leaf`), với lỗi phân bố quanh cùng nhóm lớp dễ nhầm. Với số lỗi ít như vậy, tập test có năng lực phân giải thống kê hạn chế: 98,93% có khoảng tin cậy Wilson 95% là [97,28%; 99,58%], chồng lấn với mọi mô hình trong phạm vi khoảng 1 pp ở Bảng 3 (mục 8.1).

![Hình 4. Ma trận nhầm lẫn của mô hình đề xuất trên tập test, kịch bản Augmented.](../figs/c14_cm_s2.png)

![Hình 5. Ma trận nhầm lẫn của mô hình đề xuất trên tập test, kịch bản Baseline.](../figs/c14_cm_s1.png)

## 5.3 Độ bền trước điều kiện chụp suy giảm

Câu hỏi quyết định với một công cụ hướng tới triển khai ngoài đồng, như mục 5.2 đã đặt ra, là mô hình nào giữ được độ chính xác khi ảnh không còn hoàn hảo — chứ không phải mô hình nào đứng đầu trên ảnh sạch vốn đã bão hòa gần trần 99%. Đề tài bổ sung các phép suy giảm áp ở **thời điểm kiểm thử** theo tinh thần ImageNet-C: không phép suy giảm nào xuất hiện lúc huấn luyện (trừ ColorJitter thuộc kịch bản augmented — mục 5.1), và bộ ảnh nhiễu được sinh **một lần với seed cố định**, nên mọi mô hình ở mục 5.3-5.5 được chấm điểm trên đúng từng pixel giống nhau.

**Bảng 4. Hai điều kiện suy giảm và yếu tố thực tế chúng mô phỏng.** *(Mức độ đo trên toàn bộ 373 ảnh.)*

| Điều kiện | Yếu tố thực tế | Tham số | PSNR | Pixel bị đổi |
|---|---|---|---|---|
| Nhoè Gaussian | rung tay, lệch nét | kernel k = 7 | 33,4 dB | 21,41% |
| Giảm sáng | chụp dưới tán lá hoặc lúc chiều tối | hệ số ×0,4 | 9,9 dB | 99,97% |

![Hình 6. Các điều kiện kiểm thử: ảnh sạch, nhoè Gaussian (k = 7) và giảm sáng (×0,4), một mẫu mỗi lớp.](../figs/c14_bench_samples.png)

**Bảng 5. Mô hình đề xuất trên ba điều kiện, kèm khoảng tin cậy Wilson 95% (n = 373).**

| Điều kiện | Baseline (%) | Augmented (%) | Wilson 95% (Augmented) |
|---|---|---|---|
| Sạch | 97,86 | **98,93** | [97,28 - 99,58] |
| Nhoè (k=7) | 91,42 | 91,69 | [88,44 - 94,08] |
| Thiếu sáng (×0,4) | 85,25 | **98,66** | [96,90 - 99,43] |
| **Trung bình** | 91,51 | **96,43** | - |

Bảng 5 cho thấy tăng cường dữ liệu thực sự mua được gì — điều hoàn toàn bị che khuất nếu chỉ nhìn kết quả trên ảnh sạch. Hai kịch bản chênh nhau 4 ảnh trên dữ liệu sạch (97,86% so với 98,93%) và chưa tới 1 ảnh dưới điều kiện nhoè (91,42% so với 91,69%). Nhưng dưới **thiếu sáng**, chúng cách nhau **13,41 pp** — 85,25% so với 98,66%, tức khoảng 50 ảnh — và hai khoảng tin cậy Wilson ([81,30; 88,49] so với [96,90; 99,43]) còn không tới gần nhau. Thành phần ColorJitter trong kịch bản augmented (Bảng 2) dạy mô hình chịu được biến thiên cường độ sáng, một điều kiện chụp thực tế khi nông dân đứng dưới tán lá hoặc chụp vào lúc chiều tối. **Mô hình đề xuất chính thức vì vậy là bản augmented**; toàn bộ ablation ở mục 5.4-5.5 đều đo trên phiên bản này.

Kết quả này đi ngược với chính cách báo cáo tự đóng khung về kiến trúc, và cần được nói thẳng: trên bộ dữ liệu này, **độ bền dưới điều kiện thiếu sáng do công thức huấn luyện mua được, không phải do kiến trúc**. Mục 5.4-5.5 đo xem kiến trúc thêm được gì trên nền huấn luyện đó — và câu trả lời, như trình bày dưới đây, là khiêm tốn.

## 5.4 Phân tích ablation cấp khối

Mọi biến thể trong mục 5.4 và 5.5 được **huấn luyện lại từ đầu** với thành phần cần khảo sát đã bị loại bỏ hoặc thay thế, dùng cùng seed 42, cùng công thức huấn luyện (Bảng 2) và cùng 30 epoch; dòng "đầy đủ" chính là mô hình đề xuất huấn luyện trong cùng quy trình. Đề tài **không** dùng knock-out tại thời điểm suy luận (tắt một khối của mạng đã huấn luyện xong rồi đo lại): cách làm đó chỉ đo mức độ mạng đã huấn luyện *phụ thuộc* vào một khối, không đo *đóng góp thật sự* của khối đó khi mạng được phép học lại từ đầu mà không có nó — nhầm lẫn hai khái niệm này là một lỗi phương pháp luận đã được ghi nhận trong tài liệu về ablation study.

**Bảng 6. Bỏ khối Tiny Transformer rồi huấn luyện lại (kịch bản augmented, seed 42).**

| Biến thể | Tham số | Sạch | Nhoè | Thiếu sáng | TB |
|---|---|---|---|---|---|
| **Đầy đủ (đề xuất)** | 671.173 | 98,93 | 91,69 | **98,66** | **96,43** |
| Bỏ Tiny Transformer | 555.845 | **99,20** | 90,08 | 98,12 | 95,80 |

**Bảng 7. Kiểm định McNemar ghép cặp từng ảnh, mô hình đầy đủ so với biến thể bỏ khối Tiny Transformer.** *(Delta dương = mô hình đầy đủ tốt hơn, tức khối đó có đóng góp. b / c = số ảnh mô hình đầy đủ đúng còn biến thể sai, và ngược lại.)*

| Bỏ khối | Điều kiện | Delta (pp) | b / c | *p* |
|---|---|---|---|---|
| Tiny Transformer | Nhoè | +1,61 | 18 / 12 | 0,362 |
| Tiny Transformer | Thiếu sáng | +0,54 | 3 / 1 | 0,625 |
| Tiny Transformer | Sạch | -0,27 | 0 / 1 | 1,000 |

**Khối Tiny Transformer không cho thấy đóng góp đo được ở mức ý nghĩa thống kê trên bất kỳ điều kiện nào.** Bỏ khối này làm mất 1,61 pp dưới nhoè — 18 ảnh hỏng đổi lấy 12 ảnh cải thiện, *p* = 0,362 — và 0,54 pp dưới thiếu sáng (3 ảnh hỏng, 1 ảnh cải thiện, *p* = 0,625); cả hai đều xa ngưỡng ý nghĩa 0,05. Trên ảnh sạch, mô hình đầy đủ thậm chí **thua nhẹ** biến thể đã bỏ khối (-0,27 pp, đúng một ảnh, *p* = 1,000) — khác biệt nằm hoàn toàn trong nhiễu của một lần chia dữ liệu. Với dữ liệu hiện tại, khối Tiny Transformer (115.328 tham số) không chứng minh được đóng góp đo được ở mức ý nghĩa thống kê trên cả ba trục đã thử; đây là kết quả yếu hơn một lần chạy trước đó (từng cho thấy một xu hướng ở mức biên trên trục nhoè), và củng cố thêm luận điểm ở mục 8.1 rằng các kết luận ablation trong báo cáo này cần thêm nhiều seed để xác nhận chắc chắn.

## 5.5 Phân tích ablation cấp từng kỹ thuật

Đóng góp kỹ thuật cốt lõi của đề tài là việc tích hợp **ba** kỹ thuật tiết kiệm tham số vay mượn từ LLM (mục 4.2.3). Ablation ở cấp khối (mục 5.4) không tách được ba kỹ thuật này: với một lớp Transformer duy nhất, bỏ "khối Transformer" đồng nghĩa bỏ cả ba cùng lúc. Mỗi biến thể trong mục này thay **đúng một** kỹ thuật bằng phương án tiêu chuẩn, giữ nguyên phần còn lại, rồi huấn luyện lại từ đầu. Đây là bước trả lời trực tiếp câu hỏi: từng kỹ thuật có xứng đáng với khoản tham số nó tiết kiệm hay không.

**Bảng 8. Thay từng kỹ thuật LLM bằng phương án tiêu chuẩn (kịch bản augmented, seed 42).**

| Biến thể | Thay gì | Δ tham số | Sạch | Nhoè | Thiếu sáng | TB |
|---|---|---|---|---|---|---|
| **Đề xuất** | 2D-RoPE + GQA + RMSNorm | - | 98,93 | 91,69 | 98,66 | 96,43 |
| `learned_pe` | 2D-RoPE → PE học được | **+25.088** | 98,93 | 93,30 | **98,93** | **97,05** |
| `mha` | GQA → Multi-Head Attention | **+16.384** | 98,93 | 92,23 | **98,93** | 96,70 |
| `layernorm` | RMSNorm → LayerNorm | +384 | 98,39 | **94,37** | **98,93** | **97,23** |

**Bảng 9. Kiểm định McNemar ghép cặp từng ảnh, khối đề xuất so với từng phép thay một kỹ thuật.** *(Delta dương = kỹ thuật đề xuất tốt hơn.)*

| Kỹ thuật bị thay | Điều kiện | Delta (pp) | b / c | *p* |
|---|---|---|---|---|
| 2D-RoPE → PE học được | Nhoè | -1,61 | 3 / 9 | 0,146 |
| 2D-RoPE → PE học được | Thiếu sáng | -0,27 | 0 / 1 | 1,000 |
| 2D-RoPE → PE học được | Sạch | 0,00 | 0 / 0 | 1,000 |
| GQA → MHA | Nhoè | -0,54 | 7 / 9 | 0,804 |
| GQA → MHA | Thiếu sáng | -0,27 | 0 / 1 | 1,000 |
| GQA → MHA | Sạch | 0,00 | 0 / 0 | 1,000 |
| **RMSNorm → LayerNorm** | **Nhoè** | **-2,68** | 2 / 12 | **0,013** |
| RMSNorm → LayerNorm | Sạch | +0,54 | 2 / 0 | 0,500 |
| RMSNorm → LayerNorm | Thiếu sáng | -0,27 | 1 / 2 | 1,000 |

Ba kỹ thuật không hành xử giống nhau: **hai kỹ thuật gần như không đánh đổi độ chính xác, một thì có** — và cả ba đều cho thấy hiệu ứng rõ nhất ở đúng một trục: **nhoè**. Đáng chú ý, trên cả ba trục, không phương án tiêu chuẩn nào (PE học được, MHA, LayerNorm) thua kém phương án đề xuất — TB của cả ba biến thể thay thế (97,05 / 96,70 / 97,23) đều cao hơn mô hình đề xuất (96,43), dù phần lớn chênh lệch không đạt ý nghĩa thống kê.

**2D-RoPE gần như không đánh đổi độ chính xác.** Nó mã hóa vị trí **không tốn một tham số học nào**; phương án học được cần một bảng 196×128 = **25.088 tham số**, tức 3,7% mô hình. Không trục nào tách được hai phương án về mặt thống kê (*p* từ 0,146 đến 1,000); khối đề xuất kém nhẹ trên nhoè (1,61 pp, không ý nghĩa) và ngang bằng trên ảnh sạch. 2D-RoPE vì vậy mua được khoản tiết kiệm 25.088 tham số mà không mất độ chính xác đo được ở mức ý nghĩa thống kê — và khác với bảng học được, nó không lệ thuộc vào số token đã cố định lúc huấn luyện, cho phép mở rộng độ phân giải ảnh đầu vào linh hoạt hơn trong tương lai.

**GQA gần như không đánh đổi độ chính xác.** Cho bốn đầu truy vấn chia sẻ hai đầu khóa/giá trị tiết kiệm **16.384 tham số**. Trên cả ba điều kiện, khối đề xuất không tách khỏi MHA ở mức ý nghĩa thống kê (*p* từ 0,804 đến 1,000) — dưới nhoè, khối đề xuất kém 0,54 pp (*p* = 0,804), xa ngưỡng ý nghĩa. Ưu thế bộ nhớ vốn là lý do GQA ra đời cho LLM cỡ lớn không còn đáng kể ở quy mô mô hình này, nhưng với dữ liệu hiện tại, khoản tiết kiệm tham số không cho thấy phải trả giá đo được về độ chính xác.

**RMSNorm thì phải đánh đổi.** Đây là kỹ thuật duy nhất thua có ý nghĩa thống kê trong ba kỹ thuật. LayerNorm tốt hơn **2,68 pp dưới nhoè** (*p* = 0,013, 12 ảnh cải thiện so với 2 ảnh hỏng) — phép so sánh duy nhất trong mục này đạt *p* < 0,05, và là kết quả rõ ràng hơn (p nhỏ hơn) so với một lần chạy trước đó (p = 0,041) — đổi lại chỉ tốn thêm **384 tham số**. Trên ảnh sạch RMSNorm nhỉnh hơn LayerNorm 0,54 pp (không ý nghĩa, *p* = 0,500). Bỏ phần trừ trung bình và tham số dịch của LayerNorm tiết kiệm 0,06% mô hình nhưng làm giảm đo được độ bền trước điều kiện nhoè. RMSNorm vì vậy là lựa chọn yếu nhất trong ba kỹ thuật, và một bản chỉnh sửa kiến trúc trong tương lai nên cân nhắc lại: `layernorm` thực tế là cấu hình mạnh nhất trong Bảng 8 (TB 97,23 so với 96,43 của mô hình đề xuất). Đề tài báo cáo điều này ngược với chính thiên kiến thiết kế ban đầu của mình, đúng tinh thần kiểm toán trung thực đặt ra từ Chương 1.

**Giới hạn thống kê.** Toàn bộ kết quả ở mục 5.4-5.5 là **một seed**. Bảng 9 gồm 9 phép kiểm định (3 biến thể × 3 điều kiện), nên ngưỡng Bonferroni là $\alpha = 0{,}05/9 \approx 0{,}006$; kết quả RMSNorm/nhoè (*p* = 0,013) là phép so sánh duy nhất dưới 0,05 và **không** vượt qua ngưỡng hiệu chỉnh đó, dù gần ngưỡng hơn hẳn các phép so sánh còn lại (tất cả đều *p* ≥ 0,146). Mục này vì vậy được trình bày như **những quan sát định hướng thiết kế**, không phải hiệu ứng đã thiết lập chắc chắn. Điều không phụ thuộc vào bất kỳ kiểm định nào là phép tính số học: 2D-RoPE và GQA cùng nhau loại bỏ **41.472 tham số** và không phép đo nào ở Bảng 8-9 vượt qua hiệu chỉnh Bonferroni để khẳng định hai kỹ thuật này phải trả giá bằng độ chính xác.

## 5.6 Nén mô hình: cắt tỉa và lượng tử hóa

Mô hình đề xuất đã rất nhẹ (671.173 tham số, 2,84 MB ở FP32) so với kiến trúc nền tảng và toàn bộ nhóm SOTA phục dựng (Bảng 3). Mục này kiểm chứng bằng thực nghiệm liệu có thể nén thêm nữa cho mục tiêu triển khai thiết bị biên hay không, bằng hai kỹ thuật nén chuẩn: **cắt tỉa** (pruning) và **lượng tử hóa** (quantization), đo trên cùng phần cứng máy chủ ảo Kaggle đã dùng xuyên suốt Chương 5 (mục 5.1).

**Cắt tỉa không cấu trúc (unstructured pruning).** Đề tài áp dụng cắt tỉa toàn cục theo độ lớn trọng số (global magnitude pruning, chuẩn L1) ở ba mức thưa 20%, 40% và 60%, mỗi mức tinh chỉnh lại (fine-tune) trước khi đánh giá.

**Bảng 10. Đường cong độ thưa - độ chính xác của cắt tỉa không cấu trúc.**

| Độ thưa | Tham số khác không | Accuracy | F1-macro | Δ Accuracy |
|---|---|---|---|---|
| 20% | 540.370 | 98,66 | 0,9871 | -0,27 pp |
| **40%** | **409.567** | **98,93** | **0,9897** | **0,00 pp** |
| 60% | 278.763 | 97,05 | 0,9720 | -1,88 pp |

Ở mức 40%, accuracy giữ nguyên so với mô hình gốc; ở 60%, mô hình bắt đầu mất độ chính xác đo được (-1,88 pp). Nhưng cắt tỉa không cấu trúc chỉ đưa các trọng số bị cắt về giá trị 0 — nó **không** thay đổi cách lưu trữ tensor, nên dung lượng file trên đĩa **không giảm** (Bảng 11: mọi biến thể cắt tỉa vẫn 2,838 MB, bằng bản gốc). Muốn thực sự giảm dung lượng từ cắt tỉa cần định dạng lưu trữ thưa chuyên dụng hoặc cắt tỉa có cấu trúc (loại bỏ nguyên kênh/khối) — nằm ngoài phạm vi đề tài.

**Lượng tử hóa động INT8 và FP16.** Đề tài đo thêm lượng tử hóa động sau huấn luyện (dynamic post-training quantization) xuống INT8 cho các lớp Linear, và chuyển toàn bộ mô hình sang FP16 chạy trên GPU.

**Bảng 11. So sánh các phương án nén (tất cả đo trên cùng 373 ảnh test, kịch bản augmented).**

| Biến thể | Dung lượng | Độ thưa | Accuracy | F1-macro | Độ trễ CPU | Độ trễ GPU |
|---|---|---|---|---|---|---|
| FP32 (đề xuất) | 2,838 MB | 0% | 98,93 | 0,9897 | 21,37 ms | 5,23 ms |
| Cắt tỉa 40% + tinh chỉnh | 2,838 MB | 40% | 98,93 | 0,9897 | 20,91 ms | 5,51 ms |
| INT8 động | 2,494 MB | 0% | 98,93 | 0,9897 | 22,13 ms | - |
| Cắt tỉa + INT8 | 2,494 MB | 40,2% | 98,93 | 0,9897 | 21,52 ms | - |
| **FP16** | **1,462 MB** | 0% | 98,93 | 0,9897 | - | 6,27 ms |

**Không kỹ thuật nào cải thiện đáng kể so với FP32 gốc trên phần cứng đã thử — ngoại trừ dung lượng của FP16.** Ba quan sát đáng chú ý:

1. **Cắt tỉa không cấu trúc không giảm dung lượng** như đã nêu ở trên — dù độ thưa 40% "trên giấy" trông ấn tượng, file trên đĩa vẫn 2,838 MB.
2. **INT8 động chỉ giảm 12% dung lượng (2,838 → 2,494 MB) nhưng lại CHẬM HƠN FP32** trên CPU của phép đo này (22,13 ms so với 21,37 ms) — mô hình vốn đã đủ nhỏ nên chi phí chuyển đổi kiểu dữ liệu động lúc suy luận vượt quá lợi ích tiết kiệm băng thông bộ nhớ.
3. **FP16 nhỏ nhất (1,462 MB, giảm 48,5% so với FP32)** và là kỹ thuật duy nhất mang lại lợi ích dung lượng thực sự, nhưng chỉ đo được trên GPU (CPU PyTorch không hỗ trợ suy luận FP16 hiệu quả cho kiến trúc này) và độ trễ GPU cũng nhỉnh hơn FP32 (6,27 so với 5,23 ms).

Accuracy và F1-macro **giữ nguyên tuyệt đối** (98,93% / 0,9897) qua mọi biến thể ở độ thưa 40% trở xuống — cắt tỉa/lượng tử hóa ở mức vừa phải không đánh đổi độ chính xác trên bộ dữ liệu này, nhưng cũng không mang lại lợi ích tốc độ hay dung lượng rõ rệt ngoài FP16. Kết luận thực dụng: **ở quy mô 671.173 tham số, mô hình đã đủ nhỏ để triển khai trực tiếp bằng FP32** trên phần cứng đã thử; nén sâu hơn chỉ có ý nghĩa khi đo trên phần cứng biên vật lý có nhân tính toán INT8/FP16 chuyên dụng (ARM NEON, NPU di động) thay vì CPU/GPU máy chủ ảo — đây vẫn là hướng phát triển cần thiết bị thật để xác nhận (mục 8.2).

# CHƯƠNG 6: DIỄN GIẢI MÔ HÌNH

## 6.1 AI giải thích được (XAI)

Như đã lập luận ở mục 2.6, độ chính xác cao chưa đủ để tin cậy một mô hình, đặc biệt khi mọi ảnh trong ChiliEdge-DS đều chụp trên nền trắng — một manh mối giả tiềm tàng mà mô hình có thể bám vào thay vì đặc trưng bệnh thật sự. Đề tài chạy **ba** kỹ thuật diễn giải trên mô hình đã huấn luyện — Occlusion Sensitivity, Attention Rollout và Gradient SHAP (mục 2.6) — và trình bày chi tiết **hai kỹ thuật thuộc hai nhóm cơ chế xa nhau nhất**, vì chúng khó cùng sai theo một kiểu hệ thống. **Occlusion Sensitivity** [24] là kỹ thuật nhiễu loạn: che từng vùng ảnh bằng mảng xám rồi đo mức tụt xác suất của lớp đúng, hoàn toàn không nhìn vào bên trong mô hình. **Attention Rollout** [22] thì ngược lại: đọc thẳng ma trận chú ý bên trong khối Tiny Transformer và truy vết dòng chú ý từ token đầu ra ngược về lưới đầu vào.

Một kỹ thuật coi mô hình như hộp đen, một kỹ thuật đọc nội tạng của chính khối Transformer đề xuất, một kỹ thuật dựa trên gradient. Cả ba cùng khoanh vào vùng triệu chứng bệnh và bỏ qua nền (Hình 7-9): bản đồ Occlusion sáng lên đúng ở mô bệnh — vết thối với thán thư, cụm đốm với đốm lá, vùng úa vàng với vàng lá; Attention Rollout dồn chú ý vào vùng trung tâm lá/quả; còn **Gradient SHAP** [26] (Captum) — một xấp xỉ giá trị Shapley bằng gradient kỳ vọng dọc một phân phối baseline, thuộc nhóm dựa trên gradient/kích hoạt — cũng làm nổi bật đúng vùng tổn thương. Sự đồng thuận giữa ba cơ chế không chia sẻ giả định nào là bằng chứng cho thấy độ chính xác phản ánh đặc trưng bệnh có thật, không phải ảo ảnh riêng của một kỹ thuật hay một manh mối nền cụ thể. Điểm cắt xương sống ở mục 4.2.1 mang lại lợi ích trực tiếp ở đây: với lưới 14×14, bản đồ Rollout có 196 ô thay vì 49 — đủ mịn để khoanh vùng triệu chứng thay vì chỉ chỉ ra một góc phần tư của ảnh.

![Hình 7. Occlusion Sensitivity cho năm lớp bệnh (trên: ảnh gốc; dưới: bản đồ nhạy cảm chồng lên). Vùng sáng là nơi che đi làm mô hình mất tự tin nhất; kỹ thuật này coi mô hình như hộp đen.](../figs/xai_occlusion.png)

![Hình 8. Attention Rollout của khối Tiny Transformer trên lưới 14×14, chú ý dồn vào trung tâm đối tượng (lá/quả), bỏ qua nền.](../figs/xai_attn_rollout.png)

![Hình 9. Gradient SHAP (Captum) cho năm lớp bệnh (trên: ảnh gốc; dưới: bản đồ đóng góp chồng lên).](../figs/xai_shap.png)

Chương 7 (Hình 11) trình bày trực tiếp bản đồ của cả ba kỹ thuật cùng lúc trong khung XAI của ứng dụng web.

## 6.2 Đối chiếu với một LLM thị giác tổng quát

Như một đối chứng độc lập, một LLM đa phương thức tổng quát (Gemini 3.1 Flash Lite, truy cập ngày 08/07/2026) phân loại thẳng ảnh gốc ở chế độ zero-shot, tức không được huấn luyện hay tinh chỉnh gì thêm cho bài toán này; đây không phải một so sánh ngang hàng (LLM chưa fine-tune, mô hình đề xuất là mô hình chuyên biệt đã huấn luyện trực tiếp trên ChiliEdge-DS). Tại thời điểm đo, **370/373 ảnh** của tập test đã có kết quả gọi API thành công (3 ảnh còn lại chưa được xử lý — quy trình chạy có thể tiếp tục để bổ sung nốt); trên đúng 370 ảnh này, LLM đạt **78,38%**, còn mô hình đề xuất đạt **99,46%** khi đo lại trên cùng tập con (con số 98,93% dùng xuyên suốt Chương 5 là trên toàn bộ 373 ảnh — mục 5.2; hai con số không mâu thuẫn, chỉ khác mẫu số). Lỗi của Gemini dồn về ranh giới `leaf_curl`/`yellow_leaf` — đúng cặp lớp mà mô hình đề xuất cũng thấy khó nhất (mục 5.2). Mô hình chuyên biệt còn chạy offline với chi phí biên gần như bằng 0 và đầu ra có cấu trúc gói gọn trong 5 lớp — những điều một LLM đám mây không thể cung cấp ngay trên thiết bị. Hai hệ thống được chấm điểm trên **cùng 370 ảnh**.

**Về độ trễ.** Con số khoảng 106 lần đối chiếu **19,97 ms suy luận cục bộ** (mục 5.1) với **2.116 ms trung vị round-trip API đám mây** (đo trên 370 lượt gọi thành công). Hai con số này không tương đương: round-trip bao gồm độ trễ mạng, hàng đợi phía máy chủ và gộp lô (batching) phía nhà cung cấp — không phần nào trong số đó là thời gian tính toán thuần của LLM. Đây là **so sánh độ trễ mức hệ thống** — thời gian người dùng mỗi phương án thực sự phải chờ đợi — chứ **không** phải phát biểu rằng một kiến trúc tính toán nhanh hơn kiến trúc kia khoảng 106 lần. Khoảng cách độ chính xác là một so sánh sòng phẳng; khoảng cách độ trễ là một so sánh giữa hai *phương thức triển khai*. Một endpoint thương mại cũng là mục tiêu di động: phiên bản mô hình phía sau cập nhật liên tục, nên phép so sánh này chỉ tái lập được đúng với phiên bản và ngày truy cập đã nêu.

**Bảng 12. So sánh mô hình đề xuất với Gemini 3.1 Flash Lite trên 370/373 ảnh tập test đã có kết quả gọi API tại thời điểm đo (truy cập 08/07/2026).**

| Hệ thống | Accuracy (370 ảnh) | Latency/ảnh |
|---|---|---|
| **ChiliEdgeNet (CPU cục bộ)** | **99,46%** | **19,97 ms** (suy luận cục bộ) |
| Gemini 3.1 Flash Lite | 78,38% | 2.116 ms (trung vị round-trip API) |

*Ghi chú: 99,46% là accuracy của ChiliEdgeNet đo lại trên đúng 370 ảnh đã có cả hai kết quả, để so sánh công bằng cùng một tập ảnh với Gemini; không thay thế con số 98,93% trên toàn bộ 373 ảnh dùng xuyên suốt Chương 5 (mục 5.2).*

# CHƯƠNG 7: TRIỂN KHAI ỨNG DỤNG MINH HỌA

Để chứng minh mô hình không chỉ dừng lại ở kết quả trên notebook mà có thể đóng gói thành một sản phẩm chạy được, đề tài xây dựng một ứng dụng web minh họa gồm backend suy luận (FastAPI, Python) phục vụ mô hình ChiliEdgeNet trực tiếp bằng FP32 (mục 5.6 cho thấy nén không mang lại lợi ích rõ rệt trên phần cứng máy chủ, nên không cần thiết cho bản minh họa này) và frontend (Next.js, React) hiển thị kết quả, các bản đồ diễn giải XAI (Chương 6) và một khung hỏi-đáp dùng LLM. Hai thành phần giao tiếp qua REST API cục bộ.

Hình 10 đến Hình 14 dưới đây là ảnh chụp thật từ ứng dụng đang chạy, theo đúng luồng thao tác của người dùng cuối.

![Hình 10. Trang chủ ứng dụng: thẻ thông tin mô hình (tham số, accuracy, tốc độ, số lớp, thiết bị), khung tải ảnh và kết quả dự đoán kèm độ tin cậy.](../model/app/1.png)

Sau khi người dùng tải lên hoặc chọn một ảnh mẫu, hệ thống trả về lớp dự đoán cùng thanh độ tin cậy; nếu độ tin cậy thấp hoặc ảnh có dấu hiệu nằm ngoài phạm vi 5 lớp đã huấn luyện, giao diện tự động cảnh báo thay vì đưa ra kết quả sai lệch một cách im lặng.

![Hình 11. Khối giải thích trực quan (XAI): ảnh gốc cùng ba bản đồ Attention Rollout, Gradient SHAP, Occlusion, và bản đồ đồng thuận trung bình ba phương pháp.](../model/app/2.png)

Bốn bản đồ trên tái hiện trực tiếp cả ba kỹ thuật XAI trình bày ở mục 6.1 (Occlusion Sensitivity, Attention Rollout, Gradient SHAP), cho người dùng cuối — không chỉ nhà phát triển — thấy được mô hình đang "nhìn" vào đâu trên chính ảnh họ vừa chụp.

![Hình 12. Biểu đồ xếp hạng xác suất theo lớp, và khối kiểm tra độ bền (Robustness) với hai thanh trượt mờ (blur) và tối (brightness), so sánh trực tiếp dự đoán trên ảnh gốc và ảnh đã làm suy giảm.](../model/app/3.png)

Khối Robustness cho phép minh họa trực tiếp phát hiện ở mục 5.3: kéo thanh trượt tối làm ảnh giảm sáng nhưng dự đoán của bản augmented vẫn giữ nguyên trong đa số trường hợp, tương ứng với mức tăng bền do tăng cường dữ liệu đã đo định lượng ở Chương 5.

![Hình 13. Đoạn giải thích kết quả bằng ngôn ngữ tự nhiên do một LLM sinh ra, dựa trên lớp dự đoán và vùng tập trung của các bản đồ XAI.](../model/app/4.png)

![Hình 14. Khung hỏi-đáp cho phép người dùng hỏi thêm về bệnh (cách phòng trị, nguyên nhân...), LLM trả lời dựa trên ngữ cảnh chẩn đoán vừa có được.](../model/app/5.png)

Hai tính năng ở Hình 13–14 minh họa một hướng ứng dụng thực tế mà một mô hình phân loại thuần túy không có: đầu ra không chỉ là một nhãn và một con số xác suất, mà còn là lời giải thích và kênh tương tác bằng ngôn ngữ tự nhiên — phù hợp với người dùng cuối là nông dân, những người cần một khuyến nghị xử lý hơn là một con số kỹ thuật.

# CHƯƠNG 8: HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

## 8.1 Hạn chế

**Năng lực phân giải thống kê của tập test.** Với 373 ảnh, một ảnh trị giá 0,27 pp và mô hình tốt nhất chỉ sai 4 ảnh. Chênh lệch 0,3-1 pp — vốn phân tách nhiều mô hình trong Bảng 3 — tương ứng 1-4 ảnh và nằm trong dải nhiễu của một lần chia dữ liệu duy nhất. Cụ thể, mức chênh +0,81 pp (3 ảnh) của ChiliEdgeNet so với kiến trúc nền tảng [5] ở mục 5.2 nằm trong phạm vi này: khoảng tin cậy Wilson 95% của ChiliEdgeNet [97,28; 99,58] và của [5] [96,18; 99,09] chồng lấn nhau đáng kể, và [5] mới chỉ chạy một lần (không có phương sai giữa các seed để đối chiếu). Số liệu 98,93% vẫn là cao hơn thật, nhưng cần thêm nhiều seed và/hoặc kiểm định McNemar trực tiếp giữa hai mô hình mới khẳng định chắc chắn đây không phải dao động ngẫu nhiên. Luận điểm không phụ thuộc vào độ nhiễu này — ít hơn 35% tham số — là phép tính số học chính xác. Đề tài dùng một lần chia dữ liệu cố định, không có k-fold cross-validation, nên vị trí ở Bảng 3 cần đọc là *nằm trong nhóm mạnh nhất dưới một quy trình chung*, không phải một trật tự đã thiết lập vững chắc về mặt thống kê.

**Số lần chạy và năng lực thống kê.** Mô hình đề xuất và toàn bộ ablation — cùng kiến trúc nền tảng [5] được đem ra so sánh — đều đến từ một lần chạy (seed 42). Đề tài bù lại bằng kiểm định McNemar ghép cặp và khoảng tin cậy Wilson (Chương 2), nhưng tóm tắt trung thực là **không phép so sánh ablation nào trong Chương 5 vượt qua hiệu chỉnh Bonferroni**: mạnh nhất là RMSNorm-vs-LayerNorm dưới nhoè (*p* = 0,013 trong họ 9 phép kiểm định ở Bảng 9, ngưỡng hiệu chỉnh ≈ 0,006) — thấp nhất trong toàn Chương 5 nhưng vẫn không vượt qua; ablation cấp khối (Bảng 7, họ 3 phép kiểm định, ngưỡng hiệu chỉnh ≈ 0,017) có kết quả yếu hơn nhiều, mạnh nhất chỉ *p* = 0,362 (Tiny Transformer dưới nhoè). Mục 5.4-5.5 vì vậy là quan sát định hướng thiết kế, không phải hiệu ứng đã thiết lập. Khẳng định dứt điểm giá trị riêng của từng kỹ thuật cần nhiều seed và một bộ dữ liệu chưa bão hòa gần trần 99%. Các luận điểm về số tham số không bị ảnh hưởng bởi giới hạn này — chúng là con số chính xác, không cần kiểm định.

**Phạm vi phủ của benchmark suy giảm.** Lần chạy này đánh giá hai phép suy giảm: nhoè và giảm sáng. Cả hai mô phỏng lỗi thu nhận về hình học và quang học, nhưng không phép nào mô phỏng suy giảm ở **mức cảm biến** (nhiễu ISO, nén JPEG), vốn tấn công đúng phần nội dung tần số cao mà mạng tích chập dựa vào để trích xuất đặc trưng cạnh/kết cấu. Kết luận về độ bền ở đây vì vậy chỉ có phạm vi trên hai trục nhoè và thiếu sáng, chưa bao trùm toàn bộ các dạng suy giảm ảnh có thể xảy ra khi chụp bằng điện thoại thực tế.

**Khoảng cách miền.** ChiliEdge-DS chụp trên nền trắng (mục 4.1), điều kiện thu thập có kiểm soát khác với ảnh điện thoại chụp ngoài đồng ruộng. Mục 5.3 đánh giá **một phần** khoảng cách này và mô hình giữ được 91,4-99,2% trên các điều kiện suy giảm so với 98,9% trên ảnh sạch. Nhưng các phép biến đổi đó chỉ mô phỏng **suy giảm quá trình thu nhận ảnh**, không mô phỏng **chuyển miền nền cảnh**: một ảnh nền trắng bị làm mờ thì vẫn là ảnh nền trắng. Hai thuộc tính của ảnh thực địa vì vậy **chưa** được đánh giá: (i) nền lá và đất phức tạp thay cho nền trắng đồng nhất, và (ii) góc chụp không cố định như trong điều kiện thu thập có kiểm soát. Do đó **không nên** đọc độ chính xác 98,9% như một ước lượng cho hiệu năng triển khai thực tế ngoài đồng ruộng. Thu thập một tập test trên nền tự nhiên — dù quy mô nhỏ — để định lượng mức suy giảm khi chuyển miền là một bước tiếp theo cần thiết.

**Phần cứng.** Con số 19,97 ms/ảnh đo trên CPU máy ảo Kaggle hạng máy chủ (Intel® Xeon® @ 2,00 GHz, 4 lõi logic — mục 5.1), **không phải** phần cứng biên thật sự. Điện thoại thông minh hay máy tính nhúng đơn bo có ít lõi hơn nhiều, xung nhịp thấp hơn, và ngân sách nhiệt gây throttle khi suy luận liên tục trong thời gian dài, nên độ trễ đo trên thiết bị biên thật sẽ cao hơn đáng kể so với con số đã báo cáo. Báo cáo chứng minh mô hình *đủ nhỏ và đủ rẻ* để là một ứng viên biên thực tế (2,7 MB, không cần GPU); nó **không** chứng minh hiệu năng đã đo trên một thiết bị biên vật lý cụ thể.

## 8.2 Hướng phát triển

Từ các hạn chế trên, đề tài đề xuất năm hướng phát triển tiếp theo:

1. **Mở rộng benchmark suy giảm** sang nhiễu mức cảm biến (ISO noise) và nén JPEG, để đánh giá đầy đủ hơn các dạng suy giảm ảnh thực tế khi chụp bằng điện thoại.
2. **Thu thập tập test nền tự nhiên** — ảnh chụp trực tiếp ngoài đồng ruộng với nền lá/đất phức tạp và góc chụp không cố định — để định lượng khoảng cách miền giữa dữ liệu thu thập có kiểm soát và điều kiện triển khai thực tế.
3. **Xác nhận trên nhiều seed** và một bộ dữ liệu có độ khó cao hơn (chưa bão hòa gần trần 99%), để các kết luận ablation ở Chương 5 có thể vượt qua hiệu chỉnh Bonferroni và trở thành hiệu ứng đã thiết lập chắc chắn thay vì quan sát định hướng thiết kế.
4. **Đo độ trễ và bộ nhớ trên thiết bị biên vật lý** (điện thoại thông minh, board nhúng như Raspberry Pi hoặc Jetson Nano). Mục 5.6 đã thử cắt tỉa và lượng tử hóa (INT8 động, FP16) trên CPU/GPU máy chủ ảo và không thấy lợi ích tốc độ rõ rệt ngoài dung lượng của FP16 — phần còn thiếu là xác nhận trên phần cứng biên vật lý có nhân tính toán INT8/FP16 chuyên dụng, nơi lợi ích của lượng tử hóa mới có khả năng thể hiện đầy đủ.
5. **Cân nhắc thay RMSNorm bằng LayerNorm** trong một bản chỉnh sửa kiến trúc tiếp theo, dựa trên kết quả ablation cho thấy đây là lựa chọn duy nhất trong ba kỹ thuật LLM phải đánh đổi bằng độ chính xác (mục 5.5).

# KẾT LUẬN

Báo cáo đề xuất ChiliEdgeNet, một mô hình lai CNN-Transformer **671.173 tham số** cho nhận diện bệnh cây ớt, chạy hoàn toàn offline trên CPU (2,7 MB, 19,97 ms/ảnh), đạt 97,86% ở kịch bản baseline và 98,93% ở kịch bản augmented — cao hơn kiến trúc nền tảng RTR_Lite_MobileNet [5] (98,12% ở cùng seed và cùng quy trình) **+0,81 pp**, đồng thời dùng **ít hơn 35% tham số**. Đóng góp cốt lõi là đạt được cả hai mục tiêu cùng lúc: chính xác hơn và nhẹ hơn; riêng khoản tham số là con số chính xác không cần kiểm định thống kê, còn chênh lệch 3 ảnh về accuracy nên được đọc trong biên độ nhiễu của tập test (Chương 8).

Đóng góp phương pháp là kiểm toán thiết kế theo từng thành phần thay vì chỉ báo cáo một mô hình đã lắp ráp hoàn chỉnh, bằng ablation huấn luyện lại từ đầu và kiểm định ghép cặp từng ảnh trên ảnh sạch cộng hai điều kiện chụp suy giảm. Bốn kết quả nổi bật hiện lên xuyên suốt Chương 5 và Chương 6, ba trong đó đi ngược kỳ vọng ban đầu của chính đề tài:

1. **Hai trong ba kỹ thuật LLM gần như không đánh đổi độ chính xác; một thì có.** 2D-RoPE và GQA đều không tách khỏi phương án tiêu chuẩn ở mức ý nghĩa thống kê trên bất kỳ điều kiện nào (*p* ≥ 0,146), cùng nhau tiết kiệm **41.472 tham số**. Ngược lại, RMSNorm nhường LayerNorm **2,68 pp dưới nhoè** (*p* = 0,013) để tiết kiệm 384 tham số — lựa chọn yếu nhất trong ba, và là điều một bản chỉnh sửa tiếp theo nên cân nhắc lại.
2. **Khối Tiny Transformer không cho thấy đóng góp đo được ở mức ý nghĩa thống kê trên bất kỳ điều kiện nào.** Huấn luyện lại mà không có nó làm mất 1,61 pp dưới nhoè (*p* = 0,362) và 0,54 pp dưới thiếu sáng (*p* = 0,625); trên ảnh sạch, mô hình đầy đủ còn thua nhẹ biến thể đã bỏ khối (−0,27 pp, đúng một ảnh, *p* = 1,000). Nếu khối này có tác dụng thực sự, cần xác nhận trên nhiều seed hơn (mục 8.1).
3. **Không phải khối kế thừa nào cũng có ích.** Một khảo sát thiết kế sơ bộ ở giai đoạn đầu đề tài (mục 4.2.3) cho thấy Triplet Attention và RES_Block — hai khối kế thừa từ kiến trúc nền tảng [5] — không xứng đáng với phần tham số chúng chiếm dụng; đề tài hành động theo bằng cách loại bỏ hoàn toàn cả hai khối khỏi `class ChiliEdgeNet` thay vì giữ lại như thành phần trơ. Vì khảo sát này không nằm trong protocol ablation kiểm định thống kê chính thức của Chương 5, các con số cụ thể của nó không được báo cáo như một kết quả đã kiểm định.
4. **Trên bộ dữ liệu này, độ bền dưới thiếu sáng đến từ công thức huấn luyện chứ không phải kiến trúc.** Tăng cường dữ liệu đưa độ chính xác dưới thiếu sáng từ 85,25% lên 98,66% (+13,41 pp, khoảng 50 ảnh) — lớn hơn một bậc độ lớn so với bất kỳ thành phần kiến trúc nào được đo ở Chương 5.

Mục 5.6 bổ sung một kiểm chứng thực dụng: cắt tỉa không cấu trúc và lượng tử hóa INT8/FP16 trên phần cứng máy chủ ảo không mang lại lợi ích tốc độ hay dung lượng rõ rệt (trừ FP16 giảm 48,5% dung lượng) mà độ chính xác vẫn giữ nguyên — cho thấy 671.173 tham số đã là một điểm dừng hợp lý cho triển khai trực tiếp bằng FP32, và nén sâu hơn cần phần cứng biên vật lý để đánh giá đúng.

Điểm cắt xương sống vẫn là quyết định kiến trúc quan trọng nhất: `features[1:14]` giữ lưới 14×14 (196 token) thay vì để tầng stride-32 làm sập xuống 7×7, đồng thời cho bản đồ chú ý mịn gấp bốn lần — lợi ích trực tiếp cho cả độ chính xác lẫn khả năng diễn giải bằng Attention Rollout (Chương 6). Ba kỹ thuật XAI thuộc ba nhóm cơ chế khác nhau xác nhận mô hình dựa vào đúng vùng triệu chứng bệnh, và mô hình vượt một LLM thị giác tổng quát 99,46% so với 78,38% (trên 370/373 ảnh đã đo, mục 6.2) với độ trễ mức hệ thống thấp hơn khoảng 106 lần. Hướng phát triển tiếp theo được trình bày chi tiết tại mục 8.2, tập trung vào mở rộng benchmark suy giảm, thu hẹp khoảng cách miền với ảnh thực địa, xác nhận thống kê trên nhiều seed, đo hiệu năng nén trên thiết bị biên vật lý, và xác nhận lại độ chính xác Kịch bản 1 trên checkpoint cuối cùng.

# TÀI LIỆU THAM KHẢO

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

[24] M. D. Zeiler and R. Fergus, "Visualizing and understanding convolutional networks," in *Proc. Eur. Conf. Comput. Vis. (ECCV)*, 2014, pp. 818-833. DOI: 10.1007/978-3-319-10590-1_53.

[25] M. T. Ribeiro, S. Singh, and C. Guestrin, "'Why should I trust you?': Explaining the predictions of any classifier," in *Proc. ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining (KDD)*, 2016, pp. 1135-1144. DOI: 10.1145/2939672.2939778.

[26] S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2017, pp. 4765-4774. [Online]. Available: https://arxiv.org/abs/1705.07874.

[27] M. Sundararajan, A. Taly, and Q. Yan, "Axiomatic attribution for deep networks," in *Proc. Int. Conf. Machine Learning (ICML)*, 2017, pp. 3319-3328. [Online]. Available: https://arxiv.org/abs/1703.01365.

[28] H. Wang et al., "Score-CAM: Score-weighted visual explanations for convolutional neural networks," in *Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. Workshops (CVPRW)*, 2020. [Online]. Available: https://arxiv.org/abs/1910.01279.

[29] A. Chattopadhay, A. Sarkar, P. Howlader, and V. N. Balasubramanian, "Grad-CAM++: Generalized gradient-based visual explanations for deep convolutional networks," in *Proc. IEEE Winter Conf. Appl. Comput. Vis. (WACV)*, 2018, pp. 839-847. [Online]. Available: https://arxiv.org/abs/1710.11063.

[30] Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages," *Psychometrika*, vol. 12, no. 2, pp. 153-157, 1947.

[31] E. B. Wilson, "Probable inference, the law of succession, and statistical inference," *Journal of the American Statistical Association*, vol. 22, no. 158, pp. 209-212, 1927.
