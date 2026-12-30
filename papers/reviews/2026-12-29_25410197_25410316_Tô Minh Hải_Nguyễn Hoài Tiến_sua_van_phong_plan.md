# Plan chỉnh sửa: 25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến_sua_van_phong.docx

- **Ngày:** 2026-12-29
- **Dựa trên:** `papers/reviews/2026-12-29_25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến_sua_van_phong_review.md`
- **Trạng thái:** chờ duyệt, **chưa sửa file Word**

**Cách duyệt:** ghi vào cột Duyệt `x` (sửa theo đề xuất), `bỏ` (giữ nguyên) hoặc `tự viết` (bạn viết lại). Cũng có thể nhắn, ví dụ: "duyệt hết A, C trừ C1, C14".

**Khi sửa:** làm trên bản sao mới, chỉ sửa ý đã duyệt, không đổi số liệu trong bảng, sau đó so với bản cũ. "..." nghĩa là câu còn tiếp, phần không trích được giữ nguyên hoặc nằm trong phạm vi tách câu.

## A. Lỗi nội dung, sửa được ngay

| # | Mục | Câu gốc | Đề xuất | Lý do | Ưu tiên | Duyệt |
|---|---|---|---|---|---|---|
| A1 | 4.8 | Accuracy và F1-macro giữ nguyên tuyệt đối qua mọi biến thể ở độ thưa 40% trở xuống | Ở độ thưa 20% và 40%, accuracy lệch không quá 0,27 điểm phần trăm (một ảnh) so với bản gốc | Sai so với Bảng 4.12: mức 20% là 98,66% | Cao | |
| A2 | Kết luận, ý 1 | ưu thế của khối này chỉ xuất hiện và đạt ý nghĩa thống kê ở mức suy giảm ánh sáng nghiêm trọng nhất | ưu thế của khối này chỉ đạt ý nghĩa thống kê ở mức suy giảm ánh sáng nghiêm trọng nhất | Bảng 4.7 có chênh lệch dương cả ở nhòe kernel 5, 7, 9 | Cao | |
| A3 | 4 (câu mở) | Mọi thí nghiệm trong chương dùng cùng một lần chia dữ liệu và seed 42. | Trừ đối chứng 5 seed ở mục 4.2, các mô hình trong chương được huấn luyện với seed 42. | Không còn đúng: có 5 seed, mục 4.6 dùng dữ liệu khác | Cao | |
| A4 | 1.1 | Toàn bộ mô hình trong đồ án này (bao gồm ChiliEdgeNet và 17 baseline phục dựng) đều được huấn luyện end-to-end với hàm mất mát này, có làm mượt nhãn (label smoothing, xem Bảng 4.1). | ChiliEdgeNet được huấn luyện end-to-end với hàm mất mát này, có làm mượt nhãn (label smoothing, xem Bảng 4.1). Các baseline theo cách huấn luyện của từng kiến trúc; InceptionV3 + SVM và Meta-Ensemble dùng SVM ở bước phân loại (Bảng 4.2). | Trái với Bảng 4.2 | Cao | |
| A5 | 6.1 | không cần cài đặt cục bộ ngoài trình duyệt | (bỏ vế này) | Trái với mục 6.1.5: máy cần Docker | Cao | |
| A6 | 4.7 | kích hoạt dự đoán trên từng khung hình | bấm phím để dự đoán trên khung hình hiện tại | Trái với mục 6.4.1 | Cao | |
| A7 | 1.7.1 | Mọi giá trị độ chính xác trong Chương 4 đều kèm khoảng tin cậy Wilson 95% ở n = 373 | Các kết quả chính của ChiliEdgeNet và kiến trúc nền tảng ở Chương 4 và mục 7.1 đi kèm khoảng tin cậy Wilson 95% ở n = 373 | Phần lớn bảng Chương 4 không có khoảng này | Vừa | |
| A8 | 3.3 | đi kèm mọi giá trị độ chính xác trên tập test 373 ảnh | dùng cho các kết quả chính trên tập test 373 ảnh | Như trên | Vừa | |
| A9 | 3.3 | cho mọi so sánh giữa hai mô hình trên cùng tập ảnh | cho các so sánh ablation và chuyển miền; kiểm định t ghép cặp cho đối chứng 5 seed (mục 4.2) | Mục 4.1 giới hạn phạm vi McNemar; so với RTR dùng kiểm định t | Vừa | |
| A10 | 3.1 | , và giữ nguyên xuyên suốt toàn bộ đồ án để kết quả phản ánh đúng khả năng tổng quát hóa trên dữ liệu chưa thấy | , và giữ nguyên trong toàn bộ đồ án | Có ảnh gần trùng giữa các tập (mục 3.1, 7.1) | Vừa | |
| A11 | 6.6 | Bảng 6.3 đối chiếu từng sản phẩm bàn giao với tiêu chí đặt ra ở phần Mở đầu. | Bảng 6.3 liệt kê tiêu chí nghiệm thu của từng sản phẩm bàn giao và kết quả. | Mở đầu lại dẫn về mục 6.6 | Thấp | |

## B. Lỗi nội dung, cần bạn trả lời trước

| # | Vấn đề | Đoạn liên quan | Đề xuất | Câu hỏi cho bạn | Ưu tiên | Trả lời |
|---|---|---|---|---|---|---|
| B1 | Bảng 4.3 và mục 4.2: seed 42 ở S1 lệch 97,86% và 98,93% | do khác phiên bản môi trường thực thi | Giữ số trong Bảng 4.3, thêm ghi chú: "Ở lần chạy lại trong đối chứng 5 seed, seed 42 của kịch bản S1 đạt 98,93% (ChiliEdgeNet) và 98,66% (RTR_Lite_MobileNet); kết luận dựa trên trung bình 5 seed." Đổi câu nguyên nhân thành "có thể do khác phiên bản môi trường thực thi". | Lần chạy 97,86% dùng seed 42 hay 123? Hai bộ dữ liệu trên Kaggle có giống nhau không? | Cao | |
| B2 | Mục 4.2: lợi ích của augmentation | (chưa có trong bài) | Thêm một câu sau Bảng 4.3b: "Trung bình 5 seed của ChiliEdgeNet ở S1 và S2 đều là 98,93%, nên đối chứng này không cho thấy tăng cường dữ liệu làm tăng độ chính xác trên ảnh sạch." | Đồng ý thêm câu này không? | Cao | |
| B3 | Mục 3.1: rà soát nhãn | hai thành viên cùng rà soát lại các mẫu khó | Đúng thì giữ. Không đúng thì bỏ cả đoạn, và bỏ vế tương ứng ở Phạm vi. | Hai bạn có thật sự làm bước này không? | Cao | |
| B4 | Mục 3.2.1: chọn điểm cắt | một phép quét sơ bộ trên các điểm cắt còn giữ được lưới 14×14 | Thêm "dựa trên độ chính xác tập val" nếu đúng. Nếu chọn theo tập test thì nêu rõ là phân tích khám phá. | Phép quét chọn theo val hay test? | Vừa | |
| B5 | Mục 6.1.5: Docker | chỉ cần một lệnh docker compose up | Chạy được thì giữ, và ghi "Đạt" ở Bảng 6.3. Chưa thử thì không khẳng định. | Đã chạy trên máy sạch chưa? | Vừa | |
| B6 | Lời cam đoan | là công trình nghiên cứu do chính chúng em thực hiện | Giữ mẫu của khoa; thêm phần khai báo nếu giảng viên yêu cầu. | Đã hỏi thầy về khai báo dùng AI chưa? | Vừa | |

## C. Văn phong

| # | Mục | Câu gốc | Đề xuất | Lý do | Ưu tiên | Duyệt |
|---|---|---|---|---|---|---|
| C1 | mục 3.2.3 | Dù ba kỹ thuật dưới đây vay từ LLM, ChiliEdgeNet hoàn toàn là một mô hình thị giác và không chứa thành phần ngôn ngữ nào: không bộ mã hóa văn bản, không tokenizer, không trọng số ngôn ngữ tiền huấn luyện. | Ba kỹ thuật dưới đây vay từ LLM, nhưng ChiliEdgeNet chỉ xử lý ảnh, không có bộ mã hóa văn bản hay trọng số ngôn ngữ tiền huấn luyện. | Ý chính đáng giữ, vì người đọc có thể hiểu nhầm. Nhưng câu nhấn bốn lần ("hoàn toàn", "nào", ba chữ "không" nối nhau). | Thấp | |
| C2 | Kết luận, đoạn đầu | hai lợi ích cần được đọc khác nhau: khoản giảm khoảng 35% tham số là một phép đếm chính xác, còn qua 5 seed đối chứng... | ChiliEdgeNet có ít hơn khoảng 35% tham số so với RTR_Lite_MobileNet [7]. Qua 5 seed [42, 1, 2, 3, 4], ChiliEdgeNet cho độ chính xác cao hơn ở kịch bản baseline S1 (+0,59 ± 0,29 pp, p = 0,0109). Ở kịch bản augmented S2 chưa thấy khác biệt có ý nghĩa; độ lệch chuẩn của ChiliEdgeNet thấp hơn (98,93 ± 0,33% so với 98,77 ± 0,45%). | Báo trước cách đọc rồi mới đưa kết quả. Cả câu dài 82 từ. | Cao | |
| C3 | mục 2.8 | Phương pháp đánh giá cũng là một vấn đề: một số công trình xếp hạng mô hình chỉ bằng độ chính xác trên ảnh sạch của một lần chia dữ liệu... | Về đánh giá, một số công trình xếp hạng mô hình chỉ bằng độ chính xác trên ảnh sạch của một lần chia dữ liệu. Các công trình này không có ablation kiểm soát phương sai và không kiểm định ghép cặp có hiệu chỉnh cho nhiều phép so sánh. Độ bền khi ảnh nhòe, thiếu sáng và khả năng chuyển sang bộ dữ liệu khác cũng chưa được đo. | "Cũng là một vấn đề" không mang thông tin; phần sau gom bốn thiếu sót vào một câu 81 từ. | Vừa | |
| C4 | mục 3.2.1 | khiến khối Transformer phía sau gần như không còn quan hệ không gian thật sự nào để học thêm... | nên khối Transformer phía sau còn ít vị trí hơn để học quan hệ không gian | Đồ án không đo điều này, và lưới 7×7 vẫn còn 49 vị trí. Hội đồng dễ hỏi lại. | Cao | |
| C5 | mục 1.6 | là bằng chứng mạnh hơn nhiều so với các kỹ thuật cùng nhóm (vốn dễ cùng sai theo một kiểu hệ thống)... | đáng tin hơn so với khi chỉ dùng các kỹ thuật cùng nhóm, vì các kỹ thuật cùng nhóm có thể mắc cùng một kiểu sai | "Mạnh hơn nhiều" không có trích dẫn. Nếu có nguồn thì thêm, không thì hạ mức. | Vừa | |
| C6 | mục 2.1, đoạn đầu | được chọn theo bốn tiêu chí: (i) công trình bình duyệt công bố 2023-2026 về phân loại bệnh cây trồng dựa trên ảnh;... | Đổi bốn tiêu chí thành danh sách bốn dòng, mỗi dòng một tiêu chí, giữ nguyên chữ. Câu dẫn: "Nhóm so sánh ở Bảng 4.3 gồm 17 baseline từ 15 nghiên cứu, chọn theo bốn tiêu chí:" | Câu dài nhất bài, bốn tiêu chí lồng ngoặc đơn. | Cao | |
| C7 | mục 2.1, đoạn cuối | Nhóm baseline vì vậy đại diện cho dòng nghiên cứu hướng triển khai trong ba năm gần đây, không phải một khảo sát toàn diện của toàn bộ lĩnh vực; mỗi mô hình đều tự phục dựng theo một khung đánh giá chung... | Nhóm baseline vì vậy đại diện cho dòng nghiên cứu hướng triển khai trong ba năm gần đây, không phải một khảo sát toàn diện của lĩnh vực. Khung đánh giá chung và các thiết lập riêng của từng mô hình được nêu ở mục 4.1. | Phần sau lặp gần nguyên văn mục 4.1 ("Khung đánh giá chung"). | Cao | |
| C8 | mục 2.5 | khi phục dựng, mười tổ hợp giữa backbone và bộ phân loại được đánh giá trên cùng lần chia dữ liệu, và cấu hình InceptionV3 kết hợp SVM (đạt độ chính xác test cao nhất trong số đó) được chọn làm đại diện ở Bảng 4.3... | Khi phục dựng, đồ án đánh giá mười tổ hợp giữa backbone và bộ phân loại trên cùng lần chia dữ liệu. Cấu hình InceptionV3 kết hợp SVM đạt độ chính xác test cao nhất nên được chọn làm đại diện ở Bảng 4.3. Vì lựa chọn này dựa trên kết quả test, đây là một phân tích khám phá và không dùng để xếp hạng. | Một câu ôm cả bài gốc, cách phục dựng và lời lưu ý. | Vừa | |
| C9 | Đóng góp, ý thứ ba | độ chính xác tăng từ 30,96% ở checkpoint gốc lên 89,75% sau thích nghi bằng chỉ 42 ảnh hỗ trợ, với tập hỗ trợ và tập truy vấn không giao nhau (xác nhận bằng băm SHA-256). | Tách hai ý. "Đánh giá độ bền: ablation huấn luyện lại từ đầu ở cấp khối và cấp từng kỹ thuật, cùng stress test trên ảnh suy giảm tổng hợp." và "Đánh giá chuyển miền trên 1.463 ảnh thuộc bốn lớp của bộ dữ liệu Mendeley Data: độ chính xác tăng từ 30,96% lên 89,75% sau khi thích nghi bằng 42 ảnh hỗ trợ. Hai tập không giao nhau (kiểm tra bằng băm SHA-256)." | Hai đóng góp khác nhau bị gộp vào một gạch đầu dòng, có hai dấu hai chấm trong cùng câu. | Vừa | |
| C10 | mục 6.2, đoạn mở | biểu đồ use case cho biết người dùng làm được gì với hệ thống, biểu đồ tuần tự cho biết các thành phần phối hợp ra sao trong một lượt chẩn đoán... | Mục này phân tích thiết kế hệ thống bằng bốn sơ đồ: use case, tuần tự, luồng dữ liệu (DFD) và hoạt động. | Định nghĩa lại bốn loại sơ đồ mà bốn mục con sẽ trình bày ngay sau đó (§28). | Vừa | |
| C11 | mục 3.2.2 | Luồng xử lý của ChiliEdgeNet gồm các bước sau: ảnh đầu vào đi qua các khối tích chập đầu của MobileNetV2 (features[0:14]);... | Đổi thành danh sách đánh số sáu bước, giữ nguyên thông số từng bước. | Các bước nối bằng dấu chấm phẩy, đọc khó theo. | Vừa | |
| C12 | mục 6.1.2 | Hai ngưỡng này chọn theo kinh nghiệm, chỉ nhằm tránh việc giao diện khẳng định chắc chắn một nhãn trên ảnh lạ, không phải kết quả của một quy trình hiệu chuẩn xác suất hay một phép kiểm định ngoài phân bố nào, vì vậy chúng không nằm trong các con số đã đo ở Chương 4. | Hai ngưỡng này được chọn theo kinh nghiệm để giao diện không khẳng định chắc chắn một nhãn trên ảnh lạ. Chúng chưa qua hiệu chuẩn xác suất hay kiểm định ngoài phân bố, nên không nằm trong các kết quả ở Chương 4. | Bốn mệnh đề nối bằng dấu phẩy, hai tầng phủ định. | Vừa | |
| C13 | mục 1.4.3 và 3.2.3 | Đây là một khác biệt cấu trúc chính xác về mặt số tham số; tác động của RMSNorm lên độ chính xác vẫn cần được xác nhận bằng ablation thay vì suy luận trực tiếp từ số tham số tiết kiệm được. // Đây là các khác biệt cấu trúc chính xác về mặt đếm tham số; tác động của từng kỹ thuật lên độ chính xác được đo riêng bằng ablation huấn luyện lại từ đầu ở mục 4.5 (Chương 4), không được suy luận trực tiếp từ số tham số tiết kiệm được. | Mục 1.4.3: bỏ câu này, câu sau đã dẫn tới mục 4.5. Mục 3.2.3: "Số tham số tiết kiệm được là đếm trực tiếp từ kiến trúc; ảnh hưởng của từng kỹ thuật lên độ chính xác được đo ở mục 4.5." | Gần như một câu viết hai lần. "Khác biệt cấu trúc chính xác về mặt" là xương tiếng Anh. | Vừa | |
| C14 | mục 5.1 | Như đã lập luận ở mục 1.6, độ chính xác cao chưa đủ để tin cậy một mô hình... | Phần lớn ảnh trong ChiliEdge-DS chụp trên nền trắng, nên mô hình có thể bám vào nền thay vì vết bệnh (mục 1.6). Đồ án áp dụng ba kỹ thuật XAI trên checkpoint gốc, mỗi kỹ thuật dùng một ảnh đại diện cho mỗi lớp: | Lặp lại lập luận của mục 1.6, kể cả ý nền trắng và manh mối giả. | Thấp | |
| C15 | mục 5.1 | phản ánh cách lan truyền chú ý nội tại của khối Transformer (Hình 5.3)... // Ba bản đồ mang lại ba góc nhìn khác nhau: Occlusion cho thấy độ nhạy ở cấp vùng, Gradient SHAP cho phân bố đóng góp ở cấp pixel trên bề mặt đối tượng, còn Attention Rollout phản ánh sự lan truyền chú ý nội tại của Transformer. | Bỏ câu "Ba bản đồ mang lại ba góc nhìn khác nhau..."; mở đoạn bằng "Trên năm ảnh minh họa, các vùng phản hồi cao nhìn chung giao với vùng lá/quả hoặc vùng bệnh...". | Câu thứ hai nhắc lại đúng ba gạch đầu dòng ở đầu mục. | Thấp | |
| C16 | cuối mục 4.8 | Các kết quả định lượng trong chương này cho biết mô hình đạt được gì trên dữ liệu thử nghiệm. Chương 5 tiếp theo xem xét mô hình dựa vào những vùng nào của ảnh để đưa ra quyết định... | Bỏ cả đoạn. | Chỉ báo trước nội dung Chương 5, mà câu mở Chương 5 nói lại y như vậy. | Thấp | |
| C17 | cuối mục 4.8 | Hình 4.5 tổng hợp trực quan các phương án nén nói trên. | Các phương án nén được so sánh ở Hình 4.5. | Trùng gần nguyên văn với chú thích hình ngay dưới. | Thấp | |

## D. Lặp ý và bố cục đoạn

| # | Mục | Việc cần làm | Lý do | Duyệt |
|---|---|---|---|---|
| D1 | 7.2, hướng 1 | Bỏ " thay vì dừng ở mức quan sát định hướng thiết kế từ một lần chạy" | Đã nêu ở 7.1 | |
| D2 | 7.2, hướng 3 | Bỏ ", thay vì chỉ dựa trên suy giảm tổng hợp" | Đã nêu ở 7.1 | |
| D3 | 7.2, hướng 4 | Bỏ ", thay vì chỉ đo trên CPU/GPU máy chủ ảo" | Đã nêu ở 7.1 | |
| D4 | 6.1.1, 6.1.4, 6.2.2 | Bớt câu nhắc ảnh không gửi sang Gemini; giữ ở 6.1.2 và 6.2.3 | Một ý nhắc 5 nơi | |
| D5 | 6.4.3 | Bỏ câu nhắc lại 29,70 ms và 46,49 ms; giữ ý về giá trị lớn nhất 122,76 ms | Trùng mục 4.7 và Bảng 6.1 | |
| D6 | Phạm vi, "Về dữ liệu" | Rút ý nền trắng còn một câu, dẫn tới mục 3.1 | Gần nguyên văn với 3.1 | |
| D7 | Mở Chương 2, 3, 5, 7 | Rút mỗi đoạn mở còn một câu | Mục lục và Bố cục đồ án đã có | |
| D8 | 2.5, 6.2.2 | Tách đoạn: 2.5 theo từng công trình, 6.2.2 theo ba khung của sơ đồ | Đoạn quá dài | |
| D9 | 3 (câu mở) | "do tác giả tự thu thập" đổi thành "do nhóm tự thu thập" | Đồ án có hai người | |

## Thứ tự làm

1. Nhóm A và các ý B đã có câu trả lời.
2. Nhóm C ưu tiên Cao, rồi Vừa.
3. Nhóm D và các ý ưu tiên Thấp.
4. Cập nhật mục lục, xuất lại PDF, chạy lại script quét và so với bản cũ.
