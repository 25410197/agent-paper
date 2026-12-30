# Các phần đã sửa theo nhận xét đề cương của thầy

- **File đã sửa:** `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx` (báo cáo), ngày 29/12/2026, làm tiếp trên commit `b8638cb`. Chưa commit.
- **Nhận xét gốc:** `outputs/nhận xét đồ án của thầy.md`
- **Xem từng chỗ thay đổi:** `so_sanh/SO_SANH_co_danh_dau_thay_doi.docx`, tab Review trong Word

Cột "Tình trạng":
- **Mới sửa:** bổ sung ngày 29/12/2026.
- **Có sẵn:** báo cáo đã có từ trước.
- **Còn thiếu:** chưa giải quyết xong.

## 1. Giới thiệu / Tổng quan

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Lỗi chính tả, đánh máy | Có sẵn | Đã đọc lại toàn văn, không thấy lỗi đáng kể. Chỉ thống nhất vài chữ "Mục" thành "mục" |
| Chưa làm rõ khác biệt với [9], [10] | Mới sửa | Thêm 1 đoạn ở "Lý do chọn đề tài", viết lại mục 2.6, thêm Bảng 2.1. Hai bài này là [21] và [30] trong báo cáo |
| Chưa nêu người dùng và bối cảnh sử dụng | Mới sửa | Thêm 1 đoạn ở "Lý do chọn đề tài" |

## 2. Mục tiêu

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Chưa có ngưỡng accuracy/macro-F1 | Mới sửa | Mục tiêu 2: accuracy ≥ 97%, macro-F1 ≥ 0,97 trên 373 ảnh test |
| "Vài chục ms" chưa gắn CPU cụ thể | Mới sửa | Mục tiêu 2: dưới 50 ms/ảnh, đo trên Intel Xeon 2,00 GHz (Kaggle) và Core i7-13650HX |
| Chưa nêu phân bố ảnh mỗi lớp | Mới sửa | Mục tiêu 1: 407 / 514 / 514 / 503 / 523 ảnh. Bảng 3.1 đã có sẵn |
| Tiêu chí "không giảm độ chính xác" chưa rõ | Mới sửa | Mục tiêu 2: trung bình 5 seed không thấp hơn RTR_Lite_MobileNet ở cả hai kịch bản |

Ngoài ra đã thêm mục tiêu tổng quát và mục tiêu 7 (ứng dụng web).

## 3. Phạm vi

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Số ảnh mỗi lớp, định dạng, kích thước | Mới sửa | "Phạm vi nghiên cứu" và mục 3.1: JPG, lưu 300×300, vào mô hình 224×224 |
| Quy trình gán nhãn và kiểm tra chéo | Mới sửa, **cần xác nhận** | Mục 3.1: hai thành viên cùng rà soát lại các mẫu khó |
| Cấu hình máy đo độ trễ | Mới sửa | "Phạm vi nghiên cứu", ý về ứng dụng. Mục 4.1 và 4.7 đã có sẵn |
| Tỷ lệ ảnh lá/quả | Mới sửa | "Phạm vi nghiên cứu": 2.054 ảnh lá (83,46%), 407 ảnh quả (16,54%) |
| Chi tiết bộ Bangladesh | Mới sửa | "Phạm vi nghiên cứu": 1.856 ảnh gốc, dùng 1.505, gồm 42 ảnh hỗ trợ và 1.463 ảnh truy vấn. Mục 4.6 đã có sẵn |

## 4. Đối tượng

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Chưa có mục "Đối tượng nghiên cứu" riêng | Mới sửa | Tách mục cũ thành 3 mục: Đối tượng nghiên cứu, Người dùng và kịch bản sử dụng, Phạm vi nghiên cứu |
| Chưa có kịch bản sử dụng | Mới sửa | 2 kịch bản: người trồng ớt và cán bộ kỹ thuật |
| Yêu cầu phần cứng, trình duyệt | Mới sửa | CPU x86-64, tối thiểu 4 GB RAM (nên có 8 GB), không cần GPU rời, trình duyệt được Next.js 14 hỗ trợ |
| Đơn vị phân tích | Mới sửa | "Đối tượng nghiên cứu": theo ảnh, theo lớp bệnh, theo lượt chẩn đoán |

## 5. Phương pháp thực hiện

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Thông số huấn luyện | Mới sửa | Bảng 4.1: thêm bộ tối ưu Adam, trọng số lớp, cách chọn checkpoint; ghi rõ tham số augmentation. Epoch, batch size, learning rate đã có sẵn |
| Số layer/head, dropout | Có sẵn | Bảng 3.2; Bảng 4.1 thêm dòng dẫn sang |
| Cách đo latency | Có sẵn | Mục 4.1: 10 vòng làm nóng, 50 vòng đo. Mục 4.7, 6.4: trung bình, trung vị, p95 |
| Ngưỡng cảnh báo OOD/confidence | Có sẵn, bổ sung | Mục 6.1.2 đã có ngưỡng 0,15 / 0,60 / 0,45. Thêm kết quả đo: cờ uncertain chỉ trúng 1 trong 4 ảnh sai |
| Xử lý mất cân bằng lớp | Có sẵn, bổ sung | Mục 3.1: tỉ lệ 1,29, không dùng trọng số lớp. Bảng 4.1 thêm 1 dòng |
| Phương pháp kiểm thử web | Mới sửa | Mục 6.5, Bảng 6.2: 11 trường hợp trên 4 endpoint |
| Kỹ thuật phát hiện ảnh trùng | Mới sửa | Mục 3.1: SHA-256 và dHash. Không có ảnh trùng hoàn toàn, có ảnh gần trùng giữa các tập |
| So sánh công bằng với mô hình tái cài đặt | Có sẵn | Mục 2.1 và 4.1, Bảng 4.2 |
| Đánh giá chất lượng diễn giải Gemini | **Còn thiếu** | Chưa đánh giá. Đã ghi là hạn chế (7.1) và đề xuất cách chấm (7.2) |

## 6. Kiến trúc và sơ đồ

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Thiếu sơ đồ hoạt động, tuần tự, DFD | Có sẵn | Hình 6.4, 6.5, 6.6 |
| Hình use case lỗi hiển thị actor | Có sẵn | Hình 6.3 trong báo cáo hiển thị đúng hai actor |
| Luồng dữ liệu XAI trả về | Mới sửa | Mục 6.1.2: ảnh PNG base64 nằm trong JSON của `/predict` |
| Logging, bảo mật ảnh người dùng | Mới sửa | Mục 6.1.2: ảnh chỉ nằm trong RAM, không lưu, không gửi sang Gemini. Nêu rõ chưa có đăng nhập và HTTPS |
| Cơ chế load model | Có sẵn | Mục 6.1.2: nạp một lần khi khởi động |
| Xử lý đồng thời | Mới sửa | Mục 6.1.2: xử lý lần lượt từng yêu cầu, kèm số đo và hướng mở rộng |

## 7. Kết quả mong đợi

| Nhận xét của thầy | Tình trạng | Nội dung và vị trí |
|---|---|---|
| Chưa có mục riêng và bảng bàn giao | Mới sửa | Mục "Kết quả mong đợi" ở Mở đầu; bảng bàn giao ở mục 6.6 |
| Chưa có tiêu chí nghiệm thu định lượng | Mới sửa | Mục 6.6, Bảng 6.3 |
| Phương án khi không có Gemini API key | Có sẵn, bổ sung | Mục 6.1.4 đã có. Bảng 6.2 thêm kết quả thử: vẫn trả đủ chẩn đoán và XAI |

## Sửa kèm theo

- **Mục 7.1:** thêm hạn chế về ảnh gần trùng (bỏ 16 ảnh test liên quan thì accuracy từ 98,93% còn 98,88%) và về ứng dụng web.
- **Mục 7.2:** đổi hướng 2 thành chia lại dữ liệu theo từng mẫu lá, quả; thêm hướng 6 về hoàn thiện ứng dụng.
- Cập nhật câu giới thiệu Chương 6, mục lục, danh mục hình và danh mục bảng.

## Việc còn lại

- [ ] Hải và Tiến xác nhận đoạn rà soát nhãn ở mục 3.1 đúng với thực tế.
- [ ] Đánh giá chất lượng diễn giải của Gemini, hoặc giữ là hạn chế.
- [ ] Sửa lỗi `/predict` trả mã 500 khi nhận tệp hỏng, rồi cập nhật Bảng 6.2, 6.3 và mục 6.5, 7.1, 7.2.
- [ ] Chạy thử `docker compose up` (chưa kiểm tra trong đợt sửa này).
- [x] Đối chiếu đề cương với báo cáo: đã đồng bộ Mục 1.1, 4.1, đầu Chương 4, Mục 4.2 (giải thích lệch S1/S2 và augmentation) trên cả hai bản báo cáo Word và mục Nội dung 4 / Bảng 2 của Đề cương chi tiết (30/12/2026).
- [ ] Tự chạy lại các script trong `kiem_chung/` trước khi bảo vệ.
- [ ] Xuất lại PDF và cập nhật `_DUNG_TRONG_BAI/1_ban_nop/`.
