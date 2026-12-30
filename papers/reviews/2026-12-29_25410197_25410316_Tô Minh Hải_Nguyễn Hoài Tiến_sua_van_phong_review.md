# Review humanizer-vi: 25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến_sua_van_phong.docx

- **Ngày review:** 2026-12-29
- **File nguồn:** `papers/05_RTR-Lite-MobileNet/outputs/khoa luận/kết quả/25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến_sua_van_phong.docx`
- **Skill:** humanizer-vi v1.1.0
- **Phạm vi:** Đã đọc toàn bộ văn xuôi từ bìa đến hết Kết luận, đối chiếu câu chữ với các bảng ở Chương 4, 5 và 6. Đã kiểm tra in đậm và quét ký tự đặc biệt (gồm cả bảng, tài liệu tham khảo). Chưa kiểm tra chữ trong hình và công thức. Vị trí ghi theo số mục.
- **Lưu ý:** Claude đã viết hoặc sửa một phần văn bản này trong cùng phiên làm việc, nên đây là lượt **tự kiểm tra**, dễ bỏ sót lỗi của chính nó. Mức "giọng AI" là nhận định biên tập, không phải phần trăm.

## Tóm tắt

Mức "giọng AI" tổng thể: **thấp đến vừa**, từ ngữ đã gọn hơn lần trước. Dấu hiệu còn lại rõ nhất là **câu quá dài** (183 trên 737 câu từ 40 từ trở lên) và **cùng một ý viết lại ở nhiều mục**. Đáng sửa nhất về văn phong là mục 2.1 và đoạn đầu Kết luận.

Quan trọng hơn văn phong: có **9 điểm nội dung mới** cần xác nhận, trong đó hai câu không khớp với bảng số liệu (mục 4.8 và Kết luận). Xem phần "Cần người viết xác nhận".

## Thống kê theo mẫu

| Mẫu (§) | Số ý | Mức |
|---|---|---|
| §1, §4, §5 Dàn dựng, rào đón | 3 | mạnh |
| §16 Nói mạnh hơn bằng chứng | 2 | mạnh |
| §30 Câu quá dài | 7 | vừa |
| §32, §18 Lặp ý giữa các mục | 3 | vừa |
| §28 Viết về tài liệu | 2 | vừa |
| §2, §3, §9, §19, §22, §25 | 0 | không có ý cần sửa |

## Các ý review

### 1. §1/§5 Chuỗi phủ định: mục 3.2.3
- **Trích nguyên văn:** > "Dù ba kỹ thuật dưới đây vay từ LLM, ChiliEdgeNet hoàn toàn là một mô hình thị giác và không chứa thành phần ngôn ngữ nào: không bộ mã hóa văn bản, không tokenizer, không trọng số ngôn ngữ tiền huấn luyện."
- **Vấn đề:** Ý chính đáng giữ, vì người đọc có thể hiểu nhầm. Nhưng câu nhấn bốn lần ("hoàn toàn", "nào", ba chữ "không" nối nhau).
- **Gợi ý viết lại:** Ba kỹ thuật dưới đây vay từ LLM, nhưng ChiliEdgeNet chỉ xử lý ảnh, không có bộ mã hóa văn bản hay trọng số ngôn ngữ tiền huấn luyện.

### 2. §4 Rào đón trước khi vào ý: Kết luận, đoạn đầu
- **Trích nguyên văn:** > "hai lợi ích cần được đọc khác nhau: khoản giảm khoảng 35% tham số là một phép đếm chính xác, còn qua 5 seed đối chứng"
- **Vấn đề:** Báo trước cách đọc rồi mới đưa kết quả. Cả câu dài 82 từ.
- **Gợi ý viết lại:** ChiliEdgeNet có ít hơn khoảng 35% tham số so với RTR_Lite_MobileNet [7]. Qua 5 seed [42, 1, 2, 3, 4], ChiliEdgeNet cho độ chính xác cao hơn ở kịch bản baseline S1 (+0,59 ± 0,29 pp, p = 0,0109). Ở kịch bản augmented S2 chưa thấy khác biệt có ý nghĩa; độ lệch chuẩn của ChiliEdgeNet thấp hơn (98,93 ± 0,33% so với 98,77 ± 0,45%).

### 3. §4 Rào đón, §30 câu dài: mục 2.8
- **Trích nguyên văn:** > "Phương pháp đánh giá cũng là một vấn đề: một số công trình xếp hạng mô hình chỉ bằng độ chính xác trên ảnh sạch của một lần chia dữ liệu"
- **Vấn đề:** "Cũng là một vấn đề" không mang thông tin; phần sau gom bốn thiếu sót vào một câu 81 từ.
- **Gợi ý viết lại:** Về đánh giá, một số công trình xếp hạng mô hình chỉ bằng độ chính xác trên ảnh sạch của một lần chia dữ liệu. Các công trình này không có ablation kiểm soát phương sai và không kiểm định ghép cặp có hiệu chỉnh cho nhiều phép so sánh. Độ bền khi ảnh nhòe, thiếu sáng và khả năng chuyển sang bộ dữ liệu khác cũng chưa được đo.

### 4. §16 Nói mạnh hơn bằng chứng: mục 3.2.1
- **Trích nguyên văn:** > "khiến khối Transformer phía sau gần như không còn quan hệ không gian thật sự nào để học thêm"
- **Vấn đề:** Đồ án không đo điều này, và lưới 7×7 vẫn còn 49 vị trí. Hội đồng dễ hỏi lại.
- **Gợi ý viết lại:** nên khối Transformer phía sau còn ít vị trí hơn để học quan hệ không gian

### 5. §16 Nói mạnh hơn bằng chứng: mục 1.6
- **Trích nguyên văn:** > "là bằng chứng mạnh hơn nhiều so với các kỹ thuật cùng nhóm (vốn dễ cùng sai theo một kiểu hệ thống)"
- **Vấn đề:** "Mạnh hơn nhiều" không có trích dẫn. Nếu có nguồn thì thêm, không thì hạ mức.
- **Gợi ý viết lại:** đáng tin hơn so với khi chỉ dùng các kỹ thuật cùng nhóm, vì các kỹ thuật cùng nhóm có thể mắc cùng một kiểu sai

### 6. §30 Câu 126 từ: mục 2.1, đoạn đầu
- **Trích nguyên văn:** > "được chọn theo bốn tiêu chí: (i) công trình bình duyệt công bố 2023-2026 về phân loại bệnh cây trồng dựa trên ảnh;"
- **Vấn đề:** Câu dài nhất bài, bốn tiêu chí lồng ngoặc đơn.
- **Gợi ý viết lại:** Đổi bốn tiêu chí thành danh sách bốn dòng, mỗi dòng một tiêu chí, giữ nguyên chữ. Câu dẫn: "Nhóm so sánh ở Bảng 4.3 gồm 17 baseline từ 15 nghiên cứu, chọn theo bốn tiêu chí:"

### 7. §30 Câu 100 từ: mục 2.1, đoạn cuối
- **Trích nguyên văn:** > "Nhóm baseline vì vậy đại diện cho dòng nghiên cứu hướng triển khai trong ba năm gần đây, không phải một khảo sát toàn diện của toàn bộ lĩnh vực; mỗi mô hình đều tự phục dựng theo một khung đánh giá chung"
- **Vấn đề:** Phần sau lặp gần nguyên văn mục 4.1 ("Khung đánh giá chung").
- **Gợi ý viết lại:** Nhóm baseline vì vậy đại diện cho dòng nghiên cứu hướng triển khai trong ba năm gần đây, không phải một khảo sát toàn diện của lĩnh vực. Khung đánh giá chung và các thiết lập riêng của từng mô hình được nêu ở mục 4.1.

### 8. §30 Câu 97 từ: mục 2.5
- **Trích nguyên văn:** > "khi phục dựng, mười tổ hợp giữa backbone và bộ phân loại được đánh giá trên cùng lần chia dữ liệu, và cấu hình InceptionV3 kết hợp SVM (đạt độ chính xác test cao nhất trong số đó) được chọn làm đại diện ở Bảng 4.3"
- **Vấn đề:** Một câu ôm cả bài gốc, cách phục dựng và lời lưu ý.
- **Gợi ý viết lại:** Khi phục dựng, đồ án đánh giá mười tổ hợp giữa backbone và bộ phân loại trên cùng lần chia dữ liệu. Cấu hình InceptionV3 kết hợp SVM đạt độ chính xác test cao nhất nên được chọn làm đại diện ở Bảng 4.3. Vì lựa chọn này dựa trên kết quả test, đây là một phân tích khám phá và không dùng để xếp hạng.

### 9. §30 Câu 97 từ: Đóng góp, ý thứ ba
- **Trích nguyên văn:** > "độ chính xác tăng từ 30,96% ở checkpoint gốc lên 89,75% sau thích nghi bằng chỉ 42 ảnh hỗ trợ, với tập hỗ trợ và tập truy vấn không giao nhau (xác nhận bằng băm SHA-256)."
- **Vấn đề:** Hai đóng góp khác nhau bị gộp vào một gạch đầu dòng, có hai dấu hai chấm trong cùng câu.
- **Gợi ý viết lại:** Tách hai ý. "Đánh giá độ bền: ablation huấn luyện lại từ đầu ở cấp khối và cấp từng kỹ thuật, cùng stress test trên ảnh suy giảm tổng hợp." và "Đánh giá chuyển miền trên 1.463 ảnh thuộc bốn lớp của bộ dữ liệu Mendeley Data: độ chính xác tăng từ 30,96% lên 89,75% sau khi thích nghi bằng 42 ảnh hỗ trợ. Hai tập không giao nhau (kiểm tra bằng băm SHA-256)."

### 10. §30 Câu 89 từ: mục 6.2, đoạn mở
- **Trích nguyên văn:** > "biểu đồ use case cho biết người dùng làm được gì với hệ thống, biểu đồ tuần tự cho biết các thành phần phối hợp ra sao trong một lượt chẩn đoán"
- **Vấn đề:** Định nghĩa lại bốn loại sơ đồ mà bốn mục con sẽ trình bày ngay sau đó (§28).
- **Gợi ý viết lại:** Mục này phân tích thiết kế hệ thống bằng bốn sơ đồ: use case, tuần tự, luồng dữ liệu (DFD) và hoạt động.

### 11. §30 Câu 88 từ: mục 3.2.2
- **Trích nguyên văn:** > "Luồng xử lý của ChiliEdgeNet gồm các bước sau: ảnh đầu vào đi qua các khối tích chập đầu của MobileNetV2 (features[0:14]);"
- **Vấn đề:** Các bước nối bằng dấu chấm phẩy, đọc khó theo.
- **Gợi ý viết lại:** Đổi thành danh sách đánh số sáu bước, giữ nguyên thông số từng bước.

### 12. §30 Câu dài, viết như ghi chú: mục 6.1.2
- **Trích nguyên văn:** > "Hai ngưỡng này chọn theo kinh nghiệm, chỉ nhằm tránh việc giao diện khẳng định chắc chắn một nhãn trên ảnh lạ, không phải kết quả của một quy trình hiệu chuẩn xác suất hay một phép kiểm định ngoài phân bố nào, vì vậy chúng không nằm trong các con số đã đo ở Chương 4."
- **Vấn đề:** Bốn mệnh đề nối bằng dấu phẩy, hai tầng phủ định.
- **Gợi ý viết lại:** Hai ngưỡng này được chọn theo kinh nghiệm để giao diện không khẳng định chắc chắn một nhãn trên ảnh lạ. Chúng chưa qua hiệu chuẩn xác suất hay kiểm định ngoài phân bố, nên không nằm trong các kết quả ở Chương 4.

### 13. §32 Cùng một lời rào, văn dịch: mục 1.4.3 và 3.2.3
- **Trích nguyên văn:** > "Đây là một khác biệt cấu trúc chính xác về mặt số tham số; tác động của RMSNorm lên độ chính xác vẫn cần được xác nhận bằng ablation thay vì suy luận trực tiếp từ số tham số tiết kiệm được."
- **Trích nguyên văn:** > "Đây là các khác biệt cấu trúc chính xác về mặt đếm tham số; tác động của từng kỹ thuật lên độ chính xác được đo riêng bằng ablation huấn luyện lại từ đầu ở mục 4.5 (Chương 4), không được suy luận trực tiếp từ số tham số tiết kiệm được."
- **Vấn đề:** Gần như một câu viết hai lần. "Khác biệt cấu trúc chính xác về mặt" là xương tiếng Anh.
- **Gợi ý viết lại:** Mục 1.4.3: bỏ câu này, câu sau đã dẫn tới mục 4.5. Mục 3.2.3: "Số tham số tiết kiệm được là đếm trực tiếp từ kiến trúc; ảnh hưởng của từng kỹ thuật lên độ chính xác được đo ở mục 4.5."

### 14. §32 Câu nối lặp lại: mục 5.1
- **Trích nguyên văn:** > "Như đã lập luận ở mục 1.6, độ chính xác cao chưa đủ để tin cậy một mô hình"
- **Vấn đề:** Lặp lại lập luận của mục 1.6, kể cả ý nền trắng và manh mối giả.
- **Gợi ý viết lại:** Phần lớn ảnh trong ChiliEdge-DS chụp trên nền trắng, nên mô hình có thể bám vào nền thay vì vết bệnh (mục 1.6). Đồ án áp dụng ba kỹ thuật XAI trên checkpoint gốc, mỗi kỹ thuật dùng một ảnh đại diện cho mỗi lớp:

### 15. §18 Đuôi "phản ánh...", §32: mục 5.1
- **Trích nguyên văn:** > "phản ánh cách lan truyền chú ý nội tại của khối Transformer (Hình 5.3)"
- **Trích nguyên văn:** > "Ba bản đồ mang lại ba góc nhìn khác nhau: Occlusion cho thấy độ nhạy ở cấp vùng, Gradient SHAP cho phân bố đóng góp ở cấp pixel trên bề mặt đối tượng, còn Attention Rollout phản ánh sự lan truyền chú ý nội tại của Transformer."
- **Vấn đề:** Câu thứ hai nhắc lại đúng ba gạch đầu dòng ở đầu mục.
- **Gợi ý viết lại:** Bỏ câu "Ba bản đồ mang lại ba góc nhìn khác nhau..."; mở đoạn bằng "Trên năm ảnh minh họa, các vùng phản hồi cao nhìn chung giao với vùng lá/quả hoặc vùng bệnh...".

### 16. §28 Câu chuyển chương: cuối mục 4.8
- **Trích nguyên văn:** > "Các kết quả định lượng trong chương này cho biết mô hình đạt được gì trên dữ liệu thử nghiệm. Chương 5 tiếp theo xem xét mô hình dựa vào những vùng nào của ảnh để đưa ra quyết định"
- **Vấn đề:** Chỉ báo trước nội dung Chương 5, mà câu mở Chương 5 nói lại y như vậy.
- **Gợi ý viết lại:** Bỏ cả đoạn.

### 17. §28 Hai câu cùng việc: cuối mục 4.8
- **Trích nguyên văn:** > "Hình 4.5 tổng hợp trực quan các phương án nén nói trên."
- **Vấn đề:** Trùng gần nguyên văn với chú thích hình ngay dưới.
- **Gợi ý viết lại:** Các phương án nén được so sánh ở Hình 4.5.

## Ký tự đặc biệt

| Loại | Số lần | Vị trí | Xử lý |
|---|---|---|---|
| Ký tự ẩn, khoảng trắng lạ, chữ Kirin, dấu vết chatbot, Markdown sót, emoji, gạch dài (—) | 0 | | |
| Ngoặc cong | 0 | Toàn bài dùng ngoặc thẳng | Nhất quán, giữ |
| Gạch vừa (–) giữa hai chữ | 5 | Bìa (tên và MSSV), tài liệu [16] | Giữ |
| Dấu ba chấm liền (…) | 6 | Dòng ngày tháng, hai công thức | Giữ |
| Mũi tên (→) | 9 | Bảng 4.1, 4.8, ánh xạ nhãn mục 4.6, dung lượng INT8 | Giữ |

## So với lần review trước

- **Đã sửa:** cả 17 ý văn phong của lần trước.
- **Còn lại:** 6 câu hỏi nội dung (phần B bên dưới) và phần lặp ở cấp tài liệu. Câu "một góc phần tư của ảnh" đã bỏ.
- **Mới:** 17 ý văn phong, chủ yếu nhờ đếm độ dài câu và so câu giữa các mục; 9 điểm nội dung nhờ đối chiếu với bảng.

## Dấu hiệu cấp đoạn / cấp tài liệu

- **"Thay vì" 22 lần, "không phải" 22 lần.** Từng câu phần lớn ổn. Nên bớt "thay vì" ở hướng phát triển 1, 3 và 4 của mục 7.2, và hai lần trong cùng một câu ở mục 1.6 (nhóm Attention Rollout).
- **Ảnh không gửi sang Gemini:** nhắc ở 6.1.1, 6.1.2, 6.1.4, 6.2.2 và 6.2.3. Giữ ở 6.1.2 và 6.2.3.
- **Độ trễ 29,70 ms và 46,49 ms:** mục 4.7 và 6.4.3 viết gần cùng một câu. Ở 6.4.3 chỉ cần giữ ý về giá trị lớn nhất 122,76 ms.
- **Ảnh chụp nền trắng, khác ảnh ngoài đồng ruộng:** gần nguyên văn ở Phạm vi và 3.1. Giữ ở 3.1.
- **Đoạn mở chương chỉ liệt kê mục:** Chương 2, 3, 5 và 7. Mỗi chỗ nên còn một câu.
- **Đoạn quá dài:** mục 6.2.2 nên tách theo ba khung của sơ đồ (XAI, diễn giải, hỏi đáp); mục 2.5 nên tách theo từng công trình.
- **Cách tự gọi:** Chương 3 viết "do tác giả tự thu thập" trong khi đồ án có hai người; nên đổi thành "do nhóm tự thu thập".

## Điểm giữ nguyên

- **Số liệu bất lợi nêu thẳng:** cờ uncertain chỉ trúng 1 trong 4 ảnh sai, /health phải đợi 3,6 giây, lỗi 500 với tệp hỏng, 5 cặp ảnh gần trùng.
- **Giải thích có lý do cụ thể ở Chương 6:** "giao diện sẽ giật", "nhãn và độ tin cậy sẽ nhảy theo từng rung tay".
- **Câu nêu giới hạn dạng "không phải X":** ví dụ "không phải FPS của một ứng dụng camera". Chúng ngăn hiểu nhầm thật.
- **In đậm:** chỉ dùng cho nhãn đầu đoạn và đầu mục, nhất quán.
- **Lời cam đoan, Lời cảm ơn:** văn mẫu theo quy định. Riêng câu "do chính chúng em thực hiện": hỏi giảng viên có cần khai báo phần dùng AI hỗ trợ không.

## Cần người viết xác nhận

Các ý này thuộc về nội dung, không tự sửa số.

### A. Mới phát hiện

1. **Câu ở mục 4.8 sai so với Bảng 4.12 (nên sửa trước).** "Accuracy và F1-macro giữ nguyên tuyệt đối qua mọi biến thể ở độ thưa 40% trở xuống"
   Bảng 4.12 cho thấy ở độ thưa 20%, accuracy là 98,66% và F1-macro 0,9871, tức giảm 0,27 điểm. Chỉ mức 40% giữ nguyên 98,93%. Có thể viết: "Ở độ thưa 20% và 40%, accuracy lệch không quá 0,27 điểm phần trăm (một ảnh) so với bản gốc." Nhóm xác nhận lại số ở mức 20%.
2. **Câu trong Kết luận, ý 1, không khớp Bảng 4.7.** "ưu thế của khối này chỉ xuất hiện và đạt ý nghĩa thống kê ở mức suy giảm ánh sáng nghiêm trọng nhất"
   Bảng 4.7 có chênh lệch dương cả ở nhòe kernel 5, 7, 9 và giảm sáng ×0,4. Đúng hơn là: "ưu thế của khối này chỉ đạt ý nghĩa thống kê ở mức giảm sáng ×0,2".
3. **Khoảng tin cậy Wilson.** "Mọi giá trị độ chính xác trong Chương 4 đều kèm khoảng tin cậy Wilson 95% ở n = 373"
   Các Bảng 4.3, 4.4, 4.7, 4.8, 4.12 và 4.13 không có cột này; mục 4.6 còn dùng n = 1.463. Mục 3.3 cũng viết "đi kèm mọi giá trị". Thêm khoảng tin cậy vào bảng, hay sửa câu thành "các kết quả chính"?
4. **Phạm vi dùng McNemar.** "cho mọi so sánh giữa hai mô hình trên cùng tập ảnh"
   Mục 4.1 nói McNemar không dùng để xếp hạng 17 baseline, và so sánh với RTR_Lite_MobileNet dùng kiểm định t ghép cặp. Nên đổi thành "cho các so sánh ablation và chuyển miền" và thêm kiểm định t vào danh sách độ đo.
5. **Cách huấn luyện baseline ở mục 1.1.** "Toàn bộ mô hình trong đồ án này (bao gồm ChiliEdgeNet và 17 baseline phục dựng) đều được huấn luyện end-to-end với hàm mất mát này"
   InceptionV3 + SVM dùng backbone đóng băng và SVM, Meta-Ensemble dùng bộ phân loại meta SVM (Bảng 4.2), nên không phải end-to-end với cross-entropy. Nhóm kiểm tra cả việc 17 baseline có cùng dùng label smoothing không.
6. **Demo camera chạy từng khung hình hay theo phím bấm?** "kích hoạt dự đoán trên từng khung hình"
   Mục 6.4.1 viết mô hình không chạy trên mọi khung hình, chỉ chạy khi bấm phím cách. Nên sửa mục 4.7 thành "bấm phím để dự đoán trên khung hình hiện tại".
7. **Chia dữ liệu và khả năng tổng quát hóa ở mục 3.1.** "để kết quả phản ánh đúng khả năng tổng quát hóa trên dữ liệu chưa thấy"
   Cùng mục này cho biết có ảnh chụp cùng một mẫu nằm ở hai tập, và mục 7.1 nói kết quả có thể hơi lạc quan. Nên bỏ vế này.
8. **Tiêu chí nghiệm thu dẫn vòng.** "Bảng 6.3 đối chiếu từng sản phẩm bàn giao với tiêu chí đặt ra ở phần Mở đầu."
   Phần Mở đầu lại viết tiêu chí nằm ở mục 6.6. Các tiêu chí như "ít nhất 15 baseline" hay "khoảng 2.500 ảnh" chỉ có trong Bảng 6.3. Nên bỏ "đặt ra ở phần Mở đầu" hoặc đưa tiêu chí vào Mở đầu.
9. **Phép quét chọn điểm cắt ở mục 3.2.1.** "Điểm cắt cut = 14 được chọn thông qua một phép quét sơ bộ trên các điểm cắt còn giữ được lưới 14×14"
   Phép quét này chọn theo tập val hay tập test? Nếu theo test thì cần nêu, như đã làm với lựa chọn baseline.

### B. Còn lại từ lần trước

1. **Số liệu S1 seed 42 lệch nhau: 97,86% (Bảng 4.3) nằm ngoài khoảng 98,66–99,20% của 5 seed có cả seed 42 (Bảng 4.3b).** "ChiliEdgeNet giữ nguyên mức trung bình 98,93%"
   Câu này chỉ đúng với S2 và bỏ qua chênh lệch ở S1. Nguyên nhân "do khác phiên bản môi trường thực thi" cũng chưa có bằng chứng. Nên ghi chú dưới Bảng 4.3 rằng đây là lần chạy trước, kết luận dựa trên trung bình 5 seed.
2. **Lợi ích của augmentation.**
   Trung bình 5 seed của S1 và S2 đều là 98,93% (Bảng 4.3b), tức không thấy lợi ích trên ảnh sạch. Văn bản chưa bàn tới.
3. **Câu mở Chương 4.** "Mọi thí nghiệm trong chương dùng cùng một lần chia dữ liệu và seed 42."
   Không còn đúng vì có đối chứng 5 seed, và mục 4.6 dùng bộ dữ liệu khác. Gợi ý: "Trừ đối chứng 5 seed ở mục 4.2, các mô hình trong chương được huấn luyện với seed 42."
4. **Cài đặt ở mục 6.1.** "không cần cài đặt cục bộ ngoài trình duyệt"
   Trái với mục 6.1.5 (cần Docker). Nên bỏ vế này.
5. **Rà soát nhãn ở mục 3.1.** "hai thành viên cùng rà soát lại các mẫu khó"
   Việc này có thật sự diễn ra như mô tả không?
6. **Lệnh Docker ở mục 6.1.5.** "chỉ cần một lệnh docker compose up"
   Đã chạy thử trên máy sạch chưa? Bảng 6.3 cũng chưa ghi "Đạt" cho tiêu chí này.
