# Việc cần làm sau

Ghi ngày 30/12/2026, sau khi đối chiếu báo cáo với nhận xét đề cương của thầy: 32/34 ý đạt, 2 ý đạt một phần.
Danh sách này thay cho mục "Việc còn lại" trong `DA_SUA_THEO_NHAN_XET_CUA_THAY.md`.

## Bắt buộc trước khi nộp

- [ ] Xuất lại PDF từ file Word. PDF hiện tại là bản cũ, chưa có các sửa đổi ngày 30/12.
- [ ] Chép Word và PDF mới vào `outputs/_DUNG_TRONG_BAI/1_ban_nop/`.
- [ ] Commit các thay đổi (Word, code web, notebook đo độ trễ).

## Nên làm

- [ ] Hình 6.1 (tr. 55): đường nét đứt cắt qua chữ.
- [ ] Hình 6.2 (tr. 56): chữ tràn khỏi ô ChiliEdgeNet.
- [ ] Hình 6.5 (tr. 63): mũi tên giữa D2 và 6.0 bị nhãn che.
- [ ] Tr. 65: câu "giao diện cảnh báo thay vì đưa ra kết quả sai lệch một cách im lặng" chưa đúng với ảnh lạ. Thử 3 ảnh lá xoài, cả 3 đều không bị cảnh báo. Hiện quyết định để nguyên, web đã ghi "Chỉ dùng cho ảnh lá hoặc quả ớt."
- [ ] Tr. 60: câu "chỉ cần một lệnh docker compose up" chỉ đúng khi đã có tệp `backend/.env` (khóa Gemini để trống được).

## Làm nếu còn thời gian

- [ ] **Chấm diễn giải của Gemini.** Lấy 25 ảnh test (mỗi lớp 5), sinh 25 đoạn, hai người chấm riêng 0/1/2 theo ba tiêu chí ở mục 7.2: khớp với mô hình, đúng triệu chứng, khuyến nghị an toàn. Không có chuyên gia thì ghi rõ "nhóm tự chấm, đối chiếu tài liệu". Xong thì sửa mục 6.1.4, 6.3, 7.1, 7.2.
- [ ] **Đo cảnh báo ảnh lạ (OOD).** Gom 50–100 ảnh không phải ớt (lá cây khác, đồ vật, đất, có cả nền trắng), đếm số ảnh bị gắn cờ `ood`. Trên 373 ảnh test ớt, cờ này bật ở 1 ảnh. Xong thì sửa mục 6.1.2, 7.1.
- [ ] Chụp lại Hình 6.7 để có dòng nhắc mới trên web.

## Trả lời khi bảo vệ

- **Vì sao chưa đánh giá Gemini?** Chẩn đoán do ChiliEdgeNet làm hoàn toàn; Gemini chỉ diễn đạt lại kết quả và có thể tắt đi.
- **Đưa ảnh không phải ớt vào thì sao?** Ứng dụng chỉ dùng cho lá và quả ớt, có ghi trên giao diện. Cảnh báo dựa vào ngưỡng xác suất nên chưa nhận ra hết ảnh lạ.
- **Vì sao có hai số 20,24 ms và khoảng 25,6 ms?** Đo trên hai máy Kaggle khác nhau (Xeon 2,00 GHz và 2,20 GHz), môi trường cũng khác. Không ghép p95 của máy này với trung bình của máy kia.
- **Đã thử với người dùng thật chưa?** Chưa; đồ án kiểm thử chức năng và API, phần này là hướng phát triển.

## Đã xong ngày 30/12/2026

- [x] Tệp ảnh hỏng trả mã 400 kèm thông báo, thay vì 500.
- [x] Chạy thử Docker từ bản sao của mã nguồn nộp.
- [x] Đồng bộ code web giữa `NopBai_SourceCode/03_WebApp` và `_DUNG_TRONG_BAI/5_ma_nguon/03_WebApp`.
- [x] Đo p95 trên Kaggle và thêm vào mục 4.1.
- [x] Cập nhật Bảng 6.2, 6.3, mục 6.2.2, 6.2.3, 6.5, 7.1, 7.2.

Tắt Docker khi xem xong: `docker compose -p chilireview down`
