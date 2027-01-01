# Kế hoạch viết lại phần MỞ ĐẦU

Dựa trên file Word lưu lúc 12:15 ngày 01/01/2027 và đề cương chi tiết (bản cập nhật).

## 1. Nhận xét chung

Phần Mở đầu dài khoảng 2.600 chữ (chưa tính Bảng 0.1). Lặp nhiều vì mục nào cũng kể lại cả đề tài: dữ liệu, mô hình, ablation, chuyển miền, XAI, web. Mục tiêu sau khi sửa: **khoảng 1.600–1.700 chữ**.

Cách sửa: mỗi mục chỉ trả lời **một câu hỏi**, mỗi thông tin chỉ nói kỹ ở **một chỗ**.

| Mục | Câu hỏi duy nhất | Chữ hiện tại | Nên còn |
|---|---|---|---|
| Lý do chọn đề tài | Vì sao cần làm? | 564 | 400 |
| Mục tiêu nghiên cứu | Làm những gì? | 438 | 240 |
| Đối tượng nghiên cứu và người dùng (gộp 2 mục) | Nghiên cứu cái gì, cho ai? | 293 | 210 |
| Phạm vi nghiên cứu | Giới hạn tới đâu? | 382 | 200 |
| Phương pháp nghiên cứu | Làm bằng cách nào? | 293 | 170 |
| Đóng góp của đề tài | Cuối cùng có được gì? | 261 | 180 |
| Kết quả mong đợi | Bàn giao gì, đạt ngưỡng nào? | 129 + bảng | 50 + bảng |
| Phân công thực hiện | Ai làm gì? | 86 | giữ nguyên |
| Bố cục đồ án | Chương nào nói gì? | 175 | 120 |

Gộp "Người dùng và kịch bản sử dụng" vào "Đối tượng nghiên cứu" là hợp với đề cương, vì đề cương cũng xếp người dùng trong mục Đối tượng.

## 2. Các ý đang bị lặp

| Ý | Đang có ở | Chỉ nói kỹ ở |
|---|---|---|
| Chuyển miền / Bangladesh / few-shot | Lý do (2 lần), Mục tiêu 5, Phạm vi (2 lần), Phương pháp, Đóng góp | Phạm vi (dữ liệu nào), Đóng góp (kết quả) |
| Chạy ngoại tuyến / không có mạng | Lý do, Mục tiêu (3 lần), Đối tượng, Đóng góp, Kết quả mong đợi | Lý do (vì sao), Mục tiêu 7 (yêu cầu) |
| Huấn luyện lại từ đầu, ablation | Lý do, Mục tiêu 4, Phương pháp, Đóng góp | Phương pháp |
| Ba kỹ thuật XAI, ba nhóm cơ chế | Mục tiêu 6, Đối tượng, Phương pháp, Đóng góp | Đóng góp (nêu tên) |
| Dưới 700 nghìn tham số | Lý do (2 lần), Mục tiêu 2, Bảng 0.1 | Mục tiêu 2 và Bảng 0.1 |
| Ngưỡng 97%, 0,97, 50 ms, 5 seed | Mục tiêu 2, Bảng 0.1 | Bảng 0.1 |
| Tên CPU đo độ trễ | Mục tiêu 2, Người dùng, Phạm vi | Phạm vi |
| 2.461 ảnh, năm lớp | Mục tiêu 1, Đối tượng, Phạm vi, Đóng góp | Phạm vi; chỗ khác chỉ gọi tên bộ dữ liệu |
| Hiệu chỉnh Holm | Mục tiêu 4, Phạm vi, Phương pháp | Phương pháp |
| SHA-256 | Phương pháp, Đóng góp | Phương pháp |
| Phần Gemini là tùy chọn | Người dùng, Phạm vi, Kết quả mong đợi | Người dùng |

## 3. Việc cần làm ở từng mục

Câu không có trong bảng thì giữ. Ý nghĩa cột Xử lý: **Bỏ** = xóa hẳn; **Chuyển** = chép sang chỗ mới rồi mới xóa; **Rút gọn** = giữ ý, cắt bớt; **Viết lại** = ý còn cần nhưng câu đang sai hoặc khó hiểu; **Giữ** = dễ cắt nhầm, đừng xóa.

### 3.1. Lý do chọn đề tài
Giữ 5 đoạn, mỗi đoạn một ý:
1. Cây ớt, bốn bệnh, hậu quả khi chẩn đoán trễ.
2. Người trồng cần công cụ tham khảo, mạng không ổn định nên phải chạy được khi không có mạng. Chuyển chi tiết thao tác (chụp, chuyển ảnh, mở web) sang mục Người dùng.
3. CNN mạnh ở chi tiết cục bộ, Transformer mạnh ở quan hệ xa nhưng nặng, nên kết hợp hai loại.
4. Các nghiên cứu trước ít khi làm đủ ablation, độ bền và chuyển miền. Bỏ câu "Các thành phần được kiểm tra bằng cách huấn luyện lại…" (thuộc Phương pháp).
5. Hai công trình trên cây ớt [21], [32], đề tài khác họ ở đâu, dẫn Bảng 2.1. Nối luôn câu kế thừa RTR_Lite_MobileNet [7] vào cuối đoạn.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| Họ chụp ảnh bằng điện thoại, chuyển sang máy tính và mở ứng dụng web chạy ngay trên máy đó. | **Chuyển** | Là thao tác dùng, đưa sang mục Người dùng |
| Viêc tạo ra một ứng dụng có thể về nhãn bệnh, xác suất của từng lớp và vùng ảnh mà mô hình dựa vào là một nhu cầu cần thiết. | **Bỏ** | Chức năng đã có ở Mục tiêu 7 và mục Người dùng; câu còn lỗi gõ |
| Đề tài thực hiện cả ba phân tích này cho một mô hình lai CNN-Transformer đủ nhẹ để chạy trên CPU. | **Giữ** | Đây là câu trả lời cho khoảng trống vừa nêu |
| Các thành phần được kiểm tra bằng cách huấn luyện lại từ đầu và kiểm định thống kê. | **Bỏ** | Trùng mục Phương pháp |
| nên đề tài đánh giá thêm trên một bộ dữ liệu độc lập từ Bangladesh. | **Giữ** | Chỗ duy nhất giải thích vì sao cần chuyển miền |
| Đề tài này được xây dựng dựa trên: phân loại cả lá lẫn quả, môt mô hình nhẹ dưới 700 nghìn tham số và đo độ trễ trên CPU, đánh giá chuyển miền và khả năng thích nghi kèm diễn giải bằng XAI, và đóng gói thành ứng dụng web chạy cục bộ. | **Viết lại** | Đổi thành điểm khác với [21], [32]; "chuyển miền" và "khả năng thích nghi" là một ý, chỉ giữ một; thêm "xem Bảng 2.1" |
| đề tài này đề xuất ChiliEdgeNet, một mô hình lai CNN-Transformer dưới 700 nghìn tham số. | **Rút gọn** | Giữ ý kế thừa [7], [35]; bỏ "dưới 700 nghìn tham số" vì câu ngay trên đã có |

### 3.2. Mục tiêu nghiên cứu
Giữ câu tổng quát và 7 mục tiêu, **mỗi mục tiêu 1–2 câu**.
- Mục tiêu 1: thu thập và **công bố** bộ dữ liệu. Bỏ số ảnh từng lớp (đã có ở Bảng 3.1).
- Mục tiêu 2: mô hình lai dưới 700 nghìn tham số, chạy trên CPU; các ngưỡng khác ghi "xem Bảng 0.1". Bỏ tên CPU và 5 seed.
- Mục tiêu 3: ba kỹ thuật 2D-RoPE, GQA, RMSNorm. Giữ nguyên.
- Mục tiêu 4: so sánh với mô hình khác, đo độ bền, ablation. Bỏ phần Holm.
- Mục tiêu 5: chuyển miền. Giữ nguyên.
- Mục tiêu 6: diễn giải bằng XAI và đối chiếu với Gemini.
- Mục tiêu 7: ứng dụng web. Giữ nguyên.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| Bộ dữ liệu có 2.461 ảnh: thán thư 407, khỏe 514, xoăn lá 514, đốm lá 503 và vàng lá 523. | **Bỏ** | Đã có ở Bảng 3.1; tổng số ảnh để ở Phạm vi |
| độ chính xác tối thiểu 97% và macro-F1 tối thiểu 0,97 trên tập test cố định 373 ảnh, độ trễ trung bình dưới 50 ms/ảnh ở batch size 1. | **Bỏ** | Trùng Bảng 0.1; thay bằng "các ngưỡng cần đạt nêu ở Bảng 0.1" |
| Độ trễ được đo trên hai CPU chính: Intel Xeon 2,00 GHz (4 lõi logic, máy ảo Kaggle) và Intel Core i7-13650HX (laptop); một phép đo bổ sung trên Intel Xeon 2,20 GHz dùng để xem độ dao động (mục 4.1). | **Bỏ** | Là cách đo; đã có ở Phạm vi và mục 4.1 |
| Mô hình cũng không giảm độ chính xác so với RTR_Lite_MobileNet [7] khi độ chính xác trung bình qua 5 seed không thấp hơn ở cả hai kịch bản huấn luyện. | **Bỏ** | Trùng Bảng 0.1, câu sai logic |
| kèm kiểm định thống kê có hiệu chỉnh Holm cho việc kiểm định nhiều giả thuyết trên cùng dữ liệu. | **Bỏ** | Trùng Phương pháp, và chưa đúng với mục 4.5 |
| Đánh giá khả năng đưa ra quyết định của mô hình bằng các kỹ thuật XAI thuộc ba cơ chế khác nhau. | **Viết lại** | Đổi sang "diễn giải dự đoán"; thêm đối chiếu với Gemini |

### 3.3. Đối tượng nghiên cứu và người dùng
- 1 đoạn đối tượng: ảnh năm lớp, ghi kèm tên tiếng Anh (`anthracnose`, `healthy`, `leaf_curl`, `leaf_spot`, `yellow_leaf`) vì mục sau dùng các tên này; kiến trúc ChiliEdgeNet; ứng dụng web.
- 1 câu đơn vị phân tích: từng ảnh, từng lớp, từng lượt chẩn đoán. **Nên giữ vì đề cương có ghi.**
- 2 gạch đầu dòng: người trồng ớt, cán bộ kỹ thuật.
- 1–2 câu cấu hình tối thiểu: CPU x86-64, không cần GPU, **RAM tối thiểu 4 GB, nên có 8 GB nếu chạy Docker** (đề cương có ghi, bản hiện tại đã mất).
- Chuyển số phiên bản trình duyệt và 2,3 GB RAM sang mục 6.1.5. Hai thông tin này chưa có ở chương nào khác, nên phải chép sang trước rồi mới xóa.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| Bên cạnh dữ liệu ảnh, đề tài nghiên cứu kiến trúc lai ChiliEdgeNet, ba kỹ thuật XAI áp dụng trên kiến trúc này, và ứng dụng web chẩn đoán có khả năng chạy ngoại tuyến. | **Rút gọn** | Bỏ "có khả năng chạy ngoại tuyến", đã có ở Lý do và Mục tiêu |
| Đề tài xét hai kịch bản sử dụng: | **Giữ** | Câu dẫn |
| Khi máy có mạng và có khóa API, có thêm một chức năng bổ sung người dùng đọc thêm phần diễn giải và đặt câu hỏi. | **Viết lại** | Giữ ý, sửa câu; đây là chỗ duy nhất nói phần Gemini là tùy chọn |
| dùng bản đồ XAI để đánh giá tổng quan về mức độ bệnh hiện tại, | **Viết lại** | Sai nội dung, XAI không đo mức độ bệnh |
| Khi tiến hành đo trên laptop Core i7-13650HX, ứng dụng dùng tối đa khoảng 2,3 GB RAM. | **Chuyển** | Sang mục 6.1.5; ở đây thay bằng RAM tối thiểu 4 GB, nên có 8 GB |
| Trình duyệt hỗ trợ gồm có Chrome, Edge, Firefox hoặc Safari từ các phiên bản Next.js 14 hỗ trợ mặc định trở lên (Chrome 64, Edge 79, Firefox 67, Safari 12). | **Chuyển** | Sang mục 6.1.5; ở đây chỉ cần "trình duyệt phổ biến" |
| Chương trình demo camera cần thêm một webcam. | **Bỏ** | Đã rõ ở mục 6.4 |

### 3.4. Phạm vi nghiên cứu
Mỗi gạch đầu dòng 1–3 câu, chỉ nói giới hạn:
- **Dữ liệu:** 2.461 ảnh chụp tại Củ Chi trên nền trắng, bốn lớp ảnh lá và một lớp ảnh quả; nhãn gán bằng mắt, không xét nghiệm. Kích thước ảnh và cách rà soát nhãn đã có ở mục 3.1.
- **Bangladesh [30]:** dùng bốn lớp, không có thán thư. Các con số 1.856, 1.505, 42, 1.463 đã có ở mục 4.6.
- **Mô hình:** chỉ phân loại, không phát hiện hay phân vùng.
- **Đánh giá:** đối chứng chính chạy 5 seed, phần còn lại chạy một seed (Chương 7).
- **Ứng dụng:** máy tính cá nhân hoặc máy chủ nhỏ; độ trễ đo trên CPU Kaggle và laptop; không gồm điện thoại và bo mạch nhúng.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| lưu ở kích thước 300×300 pixel và đưa về 224×224 khi vào mô hình. | **Bỏ** | Đã có ở mục 3.1 |
| Trong đó 2.054 ảnh lá (83,46%) thuộc bốn lớp healthy, leaf_curl, leaf_spot, yellow_leaf và 407 ảnh quả (16,54%) thuộc lớp anthracnose; số ảnh từng lớp ở Bảng 3.1. | **Rút gọn** | Chỉ cần "bốn lớp ảnh lá và một lớp ảnh quả". Hai tỉ lệ % chưa có ở chỗ khác; muốn giữ thì chép sang mục 3.1 |
| khác với ảnh điện thoại chụp trực tiếp ngoài đồng ruộng với nền lá/đất phức tạp. | **Giữ** | Giới hạn quan trọng nhất của dữ liệu |
| Đề tài đánh giá một phần khoảng cách miền này qua benchmark suy giảm (mục 4.4) và qua thích nghi trên bộ dữ liệu độc lập từ Bangladesh (mục 4.6). | **Bỏ** | Mục 3.1 đã có câu tương tự |
| Ảnh nền tự nhiên chưa được đánh giá đầy đủ; hạn chế này nêu ở Chương 7. | **Giữ** | Là giới hạn của đề tài |
| và được hai thành viên rà soát lại (mục 3.1) | **Bỏ** | Đã có ở mục 3.1; giữ phần "gán bằng mắt, không xét nghiệm" |
| bộ gốc có 1.856 ảnh lá thuộc sáu nhãn. Đề tài dùng 1.505 ảnh của bốn nhãn tương ứng với healthy, leaf_curl, leaf_spot và yellow_leaf, tách thành 42 ảnh hỗ trợ và 1.463 ảnh truy vấn; | **Rút gọn** | Các con số đã có ở mục 4.6; chỉ giữ "dùng bốn lớp tương ứng, không có thán thư" |
| kèm kiểm định thống kê ghép cặp có hiệu chỉnh Holm; | **Bỏ** | Không đúng với 17 baseline và mục 4.5 |
| Nội dung do Gemini sinh ra chỉ để tham khảo. | **Giữ** | Giới hạn có ghi trong đề cương |

### 3.5. Phương pháp nghiên cứu
Giữ 5 gạch đầu dòng, mỗi gạch 1–2 câu:
- **Lý thuyết:** một câu, không liệt kê lại tên kỹ thuật.
- **Thực nghiệm:** 17 baseline từ 15 nghiên cứu, cùng dữ liệu, cùng lần chia, cùng độ đo. Chi tiết siêu tham số đã có ở mục 4.1.
- **Kiểm định:** McNemar, Wilson, Holm; mỗi cái dùng để làm gì, dẫn mục 1.7.
- **Ablation:** huấn luyện lại từ đầu từng biến thể.
- **Chuyển miền:** thích nghi bằng tập hỗ trợ nhỏ, kiểm tra không trùng ảnh bằng SHA-256.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| khảo sát cơ sở lý thuyết về CNN, MobileNetV2, Vision Transformer, các kỹ thuật tiết kiệm tham số trong LLM (2D-RoPE, GQA, RMSNorm), và các kỹ thuật XAI thuộc nhiều nhóm cơ chế khác nhau. | **Rút gọn** | Danh sách này lặp lại ở Bố cục, Chương 1 |
| theo cùng một quy trình chung (cùng dữ liệu, cùng lần chia, cùng seed, cùng bộ độ đo). | **Giữ** | Cốt lõi của cách so sánh |
| Riêng kích thước ảnh vào, batch size, epoch, optimizer và cường độ tăng cường dữ liệu của mỗi baseline giữ theo mô tả gốc của từng nghiên cứu. | **Rút gọn** | Còn "siêu tham số riêng của từng mô hình giữ theo bài gốc (mục 4.1)"; đừng bỏ hẳn vì ảnh hưởng tới độ công bằng |
| để đánh giá ý nghĩa thống kê của chênh lệch giữa hai mô hình trên cùng tập test, khoảng tin cậy Wilson 95% để định lượng độ bất định của từng giá trị độ chính xác, | **Rút gọn** | Giải thích đầy đủ đã có ở mục 1.7 |
| nhằm đo đúng đóng góp của từng thành phần thay vì mức độ phụ thuộc của mạng đã huấn luyện vào thành phần đó. | **Giữ** | Lý do chọn cách này, chưa nêu ở chỗ khác |
| (few-shot supervised domain adaptation) | **Bỏ** | Thuật ngữ đã giải thích ở mục 4.6 |

### 3.6. Đóng góp của đề tài
Đây là chỗ **duy nhất** trong Mở đầu nêu kết quả bằng số.
1. ChiliEdgeNet: 98,93%, 671.173 tham số, ít hơn khoảng 35% so với [7], 20,24 ms/ảnh.
2. ChiliEdge-DS đã công bố trên Kaggle.
3. Đánh giá: ablation, độ bền, chuyển miền 30,96% → 89,75% sau khi thích nghi bằng 42 ảnh.
4. Ba kỹ thuật XAI (nêu tên) và đối chiếu với Gemini.
5. **Ứng dụng web** và demo camera. Bản hiện tại chỉ nhắc camera, thiếu web, trong khi web là tên đề tài.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| (1.032.568 tham số) cùng quy trình seed 42. | **Rút gọn** | Bỏ số tham số của [7], đã có ở mục 3.2.5; giữ "seed 42" |
| (5 lớp, 2.461 ảnh, chia sẵn cố định train/val/test). | **Bỏ** | Đã có ở Phạm vi; thay bằng "công bố trên Kaggle [13]" |
| ablation huấn luyện lại từ đầu ở cấp khối và cấp từng kỹ thuật dưới điều kiện suy giảm tổng hợp, | **Viết lại** | Sai nội dung, xem phần 4 |
| tập hỗ trợ và tập truy vấn không giao nhau (xác nhận bằng băm SHA-256). | **Bỏ** | Trùng Phương pháp |
| Tích hợp mô hình vào một ứng dụng camera laptop và đo độ trễ tiền xử lý cộng suy luận trên phần cứng CPU tiêu dùng, như một bằng chứng sơ bộ về khả năng tích hợp. | **Viết lại** | Thêm ứng dụng web lên trước, camera nói sau |

### 3.7. Kết quả mong đợi
Bỏ đoạn liệt kê sáu sản phẩm vì Bảng 0.1 đã có. Chỉ giữ 1–2 câu dẫn vào Bảng 0.1 và mục 6.6. **Không xóa hay đổi số Bảng 0.1**, vì mục 6.6 có dẫn tới.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| Đề tài bàn giao sáu sản phẩm: bộ dữ liệu ChiliEdge-DS; mô hình ChiliEdgeNet gồm mã nguồn và trọng số; bộ kết quả thực nghiệm có kiểm định thống kê; phần diễn giải bằng XAI và đối chiếu với Gemini; ứng dụng web đóng gói Docker; chương trình demo camera kèm báo cáo và hướng dẫn cài đặt. | **Bỏ** | Trùng cột "Sản phẩm" của Bảng 0.1. Nên ghi "mã nguồn, trọng số, hướng dẫn cài đặt" vào câu dẫn vì bảng không có |
| Bảng 0.1 liệt kê tiêu chí nghiệm thu của từng sản phẩm; kết quả đối chiếu nằm ở mục 6.6 (Bảng 6.3). | **Giữ** | Câu dẫn vào bảng |
| Riêng ứng dụng web phải dùng được khi không có khóa Gemini API: phần chẩn đoán và bản đồ XAI vẫn trả về đầy đủ, chỉ phần diễn giải và hỏi đáp bị ẩn. | **Bỏ** | Trùng dòng Ứng dụng web trong Bảng 0.1 |

### 3.8. Phân công thực hiện
Giữ nguyên (trùng khớp với đề cương).

### 3.9. Bố cục đồ án
Mỗi chương một câu ngắn. Chương 1 và 4 không cần liệt kê hết các mục con.

**Chi tiết từng câu:**

| Câu trong bài | Xử lý | Lý do |
|---|---|---|
| Chương 1 trình bày cơ sở lý thuyết về CNN, MobileNetV2, Vision Transformer, ba kỹ thuật tiết kiệm tham số vay mượn từ LLM, cơ chế Triplet Attention, các kỹ thuật XAI và phương pháp kiểm định thống kê. | **Rút gọn** | Còn "Chương 1 trình bày cơ sở lý thuyết" |
| so sánh SOTA, ablation cấp khối và cấp kỹ thuật, benchmark suy giảm, đánh giá chuyển miền few-shot, đo độ trễ trên ứng dụng camera, và khảo sát nén mô hình. | **Rút gọn** | Chỉ nêu 2–3 nhóm thí nghiệm chính |

## 4. Lỗi cần sửa, dù có viết lại hay không

### Sai nội dung
| Chỗ | Vấn đề | Hướng sửa |
|---|---|---|
| Người dùng, cán bộ kỹ thuật: "dùng bản đồ XAI để đánh giá tổng quan về **mức độ bệnh**" | XAI không đo mức độ bệnh | "để xem mô hình dựa vào vùng nào của ảnh" |
| Đóng góp 3: ablation "cấp khối và cấp từng kỹ thuật **dưới điều kiện suy giảm**" | Chỉ khối Tiny Transformer được thử trên ảnh suy giảm (4.4); ablation từng kỹ thuật chỉ làm trên ảnh sạch (4.5) | Tách thành hai ý: ablation trên ảnh sạch; thử độ bền của khối Tiny Transformer |
| Phạm vi, đánh giá: 17 baseline và **toàn bộ** ablation "kèm kiểm định… Holm" | 17 baseline không kiểm định McNemar (4.1); Holm chỉ dùng ở 4.3 và 4.4 | Bỏ phần kiểm định ở câu này |
| Mục tiêu 4: Holm cho "cả cấp khối lẫn cấp từng kỹ thuật" | Mục 4.5 không dùng Holm | Bỏ phần Holm |
| Mục tiêu 2: "Mô hình cũng không giảm độ chính xác… khi…" | Câu sai logic sau khi sửa | Bỏ, Bảng 0.1 đã có tiêu chí này |
| Mục tiêu 2: "5 lớp bệnh" | Chỉ có bốn bệnh và một lớp khỏe | "năm lớp" |
| Mục tiêu 6: "đánh giá khả năng đưa ra quyết định" | XAI là để diễn giải; cũng mất phần Gemini, dù Bảng 0.1 và mục 5.2 vẫn có | "Diễn giải dự đoán của mô hình bằng XAI… và đối chiếu với Gemini" |
| Lý do, đoạn 1: "giá trị kinh tế cao", "thu nhập chính" | Chưa có nguồn | Thêm trích dẫn, hoặc viết "là nguồn thu nhập của nhiều nông dân" |
| Lý do: "Đề tài này được xây dựng dựa trên: phân loại cả lá lẫn quả…" | Mất ý khác với [21], [32] và mất dẫn Bảng 2.1 | "Đề tài này khác hai công trình trên ở…" |

### Chính tả và câu chữ
- "**Nhưng dễ mắc** các bệnh": thiếu chủ ngữ → "Tuy nhiên, cây dễ mắc các bệnh".
- "**Viêc** tạo ra" → "Việc tạo ra".
- "có thể **về** nhãn bệnh" → "có thể **trả về** nhãn bệnh".
- "**môt** mô hình nhẹ" → "một mô hình nhẹ".
- "thích nghi␣␣kèm": thừa một dấu cách.
- "cây ớt(ChiliEdge-DS)": thiếu dấu cách trước ngoặc.
- "có thêm một chức năng bổ sung người dùng đọc thêm": → "người dùng có thể đọc thêm phần diễn giải và đặt câu hỏi".

## 5. Thứ tự làm

- [ ] 1. Sửa các lỗi ở phần 4.
- [ ] 2. Chép phiên bản trình duyệt và 2,3 GB RAM sang mục 6.1.5.
- [ ] 3. Viết lại Mục tiêu, Phạm vi, Phương pháp (lặp nhiều nhất).
- [ ] 4. Viết lại Đóng góp, Kết quả mong đợi.
- [ ] 5. Gộp Đối tượng và Người dùng.
- [ ] 6. Rút gọn Lý do và Bố cục.
- [ ] 7. Đọc liền một lượt, đối chiếu bảng ở phần 2 xem còn ý nào lặp.
- [ ] 8. Cập nhật mục lục trong Word, xuất lại PDF.

## 6. Kiểm tra khi viết xong

- [ ] Kết quả bằng số (98,93%, 20,24 ms, 89,75%) chỉ nằm ở Đóng góp.
- [ ] Ngưỡng nghiệm thu chỉ nằm ở Bảng 0.1, trừ "dưới 700 nghìn tham số" ở Mục tiêu 2.
- [ ] Còn đủ trích dẫn [7], [21], [28], [30], [32], [35], [37].
- [ ] Bảng 0.1 giữ nguyên số và tên.
- [ ] Ứng dụng web có mặt ở Mục tiêu, Đối tượng, Đóng góp.
