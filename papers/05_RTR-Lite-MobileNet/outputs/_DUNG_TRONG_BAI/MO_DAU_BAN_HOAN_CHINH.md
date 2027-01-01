# MỞ ĐẦU

## Lý do chọn đề tài

Cây ớt được trồng phổ biến ở nhiều vùng nông nghiệp Việt Nam và là nguồn thu nhập của nhiều nông dân. Tuy nhiên, cây dễ mắc các bệnh như thán thư, xoăn lá, đốm lá và vàng lá. Nếu chẩn đoán trễ, bệnh có thể ảnh hưởng tới cả mùa vụ, làm giảm năng suất lẫn chất lượng thu hoạch.

Đề tài hướng tới nông dân trồng ớt và cán bộ kỹ thuật nông nghiệp. Khi thấy lá hoặc quả có dấu hiệu lạ, người trồng có thêm một công cụ để tham khảo, bên cạnh kinh nghiệm của mình. Internet không phải vùng nào cũng ổn định, nên phần chẩn đoán phải chạy được khi không có mạng.

Mạng nơ-ron tích chập (CNN) đã cho kết quả tốt trong phân loại bệnh cây trồng từ ảnh [28], [37]. Mỗi lớp tích chập chỉ xét một vùng nhỏ của ảnh, phù hợp để nhận ra các dấu hiệu cục bộ như đốm lá. Với xoăn lá và vàng lá, triệu chứng trải khắp bề mặt lá, nên mô hình cần liên hệ được những vùng ở xa nhau. Vision Transformer làm được việc này nhờ cơ chế tự chú ý (self-attention), nhưng các cấu hình tiêu chuẩn tốn nhiều tính toán hơn CNN nhẹ. Vì vậy, đề tài dùng một CNN nhẹ để trích đặc trưng, rồi thêm một khối Transformer nhỏ phía sau.

Các công trình khảo sát ở Chương 2 dùng bộ dữ liệu và quy trình huấn luyện khác nhau, nên khó so sánh trực tiếp. Có bài phân tích từng thành phần của mô hình, có bài đo độ bền với ảnh suy giảm, có bài xét khả năng chuyển sang dữ liệu khác. Đề tài thực hiện cả ba phân tích này cho một mô hình lai CNN-Transformer đủ nhẹ để chạy trên CPU. Độ chính xác cao trên ảnh nền trắng chưa bảo đảm mô hình chạy tốt trong điều kiện khác, nên đề tài đánh giá thêm trên một bộ dữ liệu độc lập từ Bangladesh.

Trên cùng cây ớt, hai công trình gần với đề tài nhất là của Kanaparthi và Ilango [21] và của Odounfa cùng cộng sự [32]. Công trình đầu tiên phát hiện bệnh và sâu hại trên lá bằng họ YOLO, công trình thứ hai so sánh 13 mô hình học sâu trên ảnh lá thu tại Benin. Đề tài này khác ở chỗ phân loại cả lá lẫn quả, đo độ trễ trên CPU, đánh giá chuyển miền, diễn giải dự đoán bằng XAI và đóng gói thành ứng dụng web chạy cục bộ (Bảng 2.1). Mô hình đề xuất, ChiliEdgeNet, kế thừa kiến trúc RTR_Lite_MobileNet [7], vốn dựa trên MobileNetV2 [35].

## Mục tiêu nghiên cứu

Mục tiêu tổng quát của đề tài là xây dựng một ứng dụng web nhận diện và phân loại bệnh trên lá và quả ớt, với phần lõi là một mô hình học sâu nhẹ chạy ngoại tuyến trên CPU. Các mục tiêu cụ thể gồm:

1. Thu thập và công bố bộ dữ liệu ảnh bệnh ở cây ớt (ChiliEdge-DS), dùng để huấn luyện và đánh giá mô hình.
2. Đề xuất một mô hình lai CNN-Transformer dưới 700 nghìn tham số cho bài toán phân loại năm lớp. Các ngưỡng cần đạt về độ chính xác và độ trễ nêu ở Bảng 0.1.
3. Tích hợp ba kỹ thuật tiết kiệm tham số vay mượn từ mô hình ngôn ngữ lớn (LLM), gồm 2D-RoPE, GQA và RMSNorm, vào khối Transformer thị giác và đo tác động của từng kỹ thuật.
4. So sánh mô hình với các mô hình SOTA được phục dựng, đo độ bền khi ảnh bị suy giảm và phân tích vai trò của từng thành phần.
5. Đánh giá khả năng chuyển miền bằng thích nghi few-shot trên một bộ dữ liệu bệnh cây ớt độc lập, thu thập ở một quốc gia khác.
6. Diễn giải dự đoán của mô hình bằng các kỹ thuật AI giải thích được (XAI), và đối chiếu kết quả phân loại với một mô hình đa phương thức tổng quát.
7. Xây dựng ứng dụng web hiển thị kết quả chẩn đoán, bản đồ XAI, phần kiểm tra độ bền và phần diễn giải tiếng Việt, đóng gói bằng Docker và chẩn đoán được khi không có mạng.

## Đối tượng nghiên cứu và người dùng

Đối tượng nghiên cứu là ảnh lá và quả ớt thuộc năm lớp: thán thư (anthracnose), khỏe (healthy), xoăn lá (leaf_curl), đốm lá (leaf_spot) và vàng lá (yellow_leaf). Bên cạnh dữ liệu ảnh, đề tài nghiên cứu kiến trúc ChiliEdgeNet, các kỹ thuật XAI áp dụng trên kiến trúc này và ứng dụng web chẩn đoán. Kết quả được tính trên từng ảnh, từng lớp hoặc từng lượt chẩn đoán, tùy phép đo.

Ứng dụng phục vụ hai nhóm người dùng:

- **Người trồng ớt** chụp lá hoặc quả có triệu chứng lạ bằng điện thoại, rồi tải ảnh lên ứng dụng web trên máy tính. Ứng dụng trả về nhãn bệnh, xác suất và cảnh báo nếu mô hình chưa chắc chắn. Khi máy có mạng và có khóa API, người dùng có thể đọc thêm phần diễn giải và đặt câu hỏi.
- **Cán bộ kỹ thuật** dùng ứng dụng để xem kỹ hơn một mẫu: xem bản đồ XAI để biết mô hình dựa vào vùng nào của ảnh, kéo thanh trượt làm mờ hoặc làm tối ảnh để xem dự đoán có đổi hay không, rồi mới đưa ra nhận định của mình.

Ứng dụng chạy trên máy tính cá nhân có CPU x86-64 và một trình duyệt phổ biến, không cần GPU rời. Máy cần tối thiểu 4 GB RAM, nên có 8 GB nếu chạy qua Docker (mục 6.1.5).

## Phạm vi nghiên cứu

- **Về dữ liệu:** ChiliEdge-DS gồm 2.461 ảnh tự thu thập tại khu vực Củ Chi, Thành phố Hồ Chí Minh, trong đó bốn lớp là ảnh lá và lớp thán thư là ảnh quả. Ảnh được chụp trên phông nền trắng, khác với ảnh chụp trực tiếp ngoài đồng ruộng có nền phức tạp. Ảnh nền tự nhiên chưa được đánh giá đầy đủ (Chương 7). Nhãn được gán thủ công theo triệu chứng quan sát bằng mắt, không qua xét nghiệm tác nhân gây bệnh.
- **Về bộ dữ liệu Bangladesh [30]:** chỉ dùng bốn lớp tương ứng với ChiliEdge-DS; bộ này không có lớp thán thư (mục 4.6).
- **Về mô hình:** tập trung vào bài toán phân loại ảnh, không mở rộng sang phát hiện đối tượng hay phân vùng.
- **Về đánh giá:** đối chứng chính giữa ChiliEdgeNet và RTR_Lite_MobileNet được lặp lại trên 5 seed. Các baseline còn lại và phần ablation chỉ chạy một lần với seed 42; giới hạn này được nêu ở Chương 7.
- **Về ứng dụng:** web chạy trên máy tính cá nhân hoặc máy chủ nhỏ. Độ trễ chỉ đo trên CPU Intel Xeon của Kaggle và CPU laptop Core i7-13650HX; điện thoại và bo mạch nhúng nằm ngoài phạm vi. Nội dung do Gemini sinh ra chỉ để tham khảo.

## Phương pháp nghiên cứu

Đề tài kết hợp nghiên cứu lý thuyết và thực nghiệm định lượng:

- **Nghiên cứu lý thuyết:** tìm hiểu các kiến trúc và kỹ thuật dùng trong mô hình, đồng thời khảo sát các nghiên cứu gần đây về phân loại bệnh cây trồng.
- **Nghiên cứu thực nghiệm:** huấn luyện mô hình đề xuất cùng 17 baseline phục dựng từ 15 nghiên cứu, dùng chung dữ liệu, lần chia, seed và bộ độ đo. Siêu tham số riêng của từng baseline giữ theo bài gốc (mục 4.1).
- **Ablation:** huấn luyện lại từ đầu từng biến thể thay vì chỉ tắt thành phần lúc suy luận, nhằm đo đúng đóng góp của từng thành phần.
- **Kiểm định thống kê:** dùng kiểm định McNemar để so sánh hai mô hình trên cùng tập ảnh, khoảng tin cậy Wilson 95% cho độ chính xác, và hiệu chỉnh Holm khi kiểm định nhiều giả thuyết (mục 1.7).
- **Đánh giá chuyển miền:** thích nghi mô hình bằng một tập hỗ trợ nhỏ từ bộ dữ liệu độc lập, kiểm tra bằng mã băm SHA-256 để tập hỗ trợ và tập truy vấn không trùng ảnh.

## Đóng góp của đề tài

- **Mô hình ChiliEdgeNet** đạt 98,93% độ chính xác (seed 42) với 671.173 tham số, ít hơn khoảng 35% so với kiến trúc nền tảng RTR_Lite_MobileNet [7]. Mô hình nặng 2,7 MB và suy luận mất 20,24 ms/ảnh trên CPU máy chủ.
- **Bộ dữ liệu ChiliEdge-DS** về bệnh trên lá và quả ớt, chia sẵn train/val/test và công bố trên Kaggle [13].
- **Bộ đánh giá nhiều mặt cho mô hình:** ablation ở cấp khối và cấp từng kỹ thuật, thử vai trò của khối Tiny Transformer khi ảnh bị suy giảm, và đánh giá chuyển miền. Trên 1.463 ảnh từ Bangladesh, độ chính xác tăng từ 30,96% lên 89,75% sau khi thích nghi bằng 42 ảnh hỗ trợ.
- **Phần diễn giải mô hình** bằng ba kỹ thuật XAI thuộc ba nhóm cơ chế khác nhau (Occlusion Sensitivity, Gradient SHAP, Attention Rollout), kèm đối chiếu với Gemini chạy zero-shot trên toàn bộ 373 ảnh test.
- **Ứng dụng web** tích hợp mô hình, bản đồ XAI và phần kiểm tra độ bền, chạy trên máy tính cá nhân; kèm một chương trình demo camera để đo độ trễ trên CPU laptop.

## Kết quả mong đợi

Đề tài bàn giao các sản phẩm ở Bảng 0.1, kèm mã nguồn, trọng số mô hình và hướng dẫn cài đặt. Kết quả đối chiếu với từng tiêu chí nằm ở mục 6.6 (Bảng 6.3).

**Bảng 0.1. Sản phẩm bàn giao và tiêu chí nghiệm thu.** *(giữ nguyên bảng trong Word)*

## Phân công thực hiện

Đề tài do hai sinh viên thực hiện. Tô Minh Hải phụ trách phần dữ liệu, mô hình, thực nghiệm và diễn giải mô hình. Nguyễn Hoài Tiến phụ trách phân tích thiết kế hệ thống, xây dựng ứng dụng web, chương trình demo camera, đóng gói và kiểm thử, đồng thời đo độ trễ và khảo sát nén mô hình. Các phần chung như khảo sát tài liệu, viết báo cáo và chuẩn bị bảo vệ do cả hai cùng làm.

## Bố cục đồ án

Phần còn lại của đồ án gồm bảy chương và phần kết luận. Chương 1 trình bày cơ sở lý thuyết. Chương 2 khảo sát các nghiên cứu liên quan và xác định khoảng trống nghiên cứu. Chương 3 trình bày bộ dữ liệu ChiliEdge-DS và kiến trúc ChiliEdgeNet. Chương 4 trình bày thực nghiệm, gồm so sánh với các mô hình SOTA, ablation, độ bền, chuyển miền, độ trễ và nén mô hình. Chương 5 diễn giải mô hình bằng XAI và đối chiếu với Gemini. Chương 6 giới thiệu ứng dụng web, từ thiết kế đến kiểm thử và nghiệm thu. Chương 7 nêu các hạn chế và hướng phát triển.

---

# Đoạn cần thêm vào cuối mục 6.1.5 (không thuộc Mở đầu)

Khi đo trên laptop Core i7-13650HX, tiến trình backend dùng tối đa khoảng 2,3 GB RAM, nên máy cần tối thiểu 4 GB RAM và nên có 8 GB nếu chạy qua Docker. Trình duyệt cần là Chrome, Edge, Firefox hoặc Safari từ các phiên bản Next.js 14 hỗ trợ mặc định trở lên (Chrome 64, Edge 79, Firefox 67, Safari 12).
