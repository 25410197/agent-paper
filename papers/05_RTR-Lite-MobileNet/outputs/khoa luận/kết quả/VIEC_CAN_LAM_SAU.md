# Việc cần làm sau

Ghi ngày 30/12/2026, sau khi đối chiếu báo cáo với nhận xét đề cương của thầy: 32/34 ý đạt, 2 ý đạt một phần.
Danh sách này thay cho mục "Việc còn lại" trong `DA_SUA_THEO_NHAN_XET_CUA_THAY.md`.

## Bắt buộc trước khi nộp

- [x] Xuất lại PDF từ file Word. Đã xuất ngày 31/12, 101 trang.
- [x] Chép Word và PDF mới vào `outputs/_DUNG_TRONG_BAI/1_ban_nop/`.
- [ ] Commit các thay đổi (Word, code web, notebook đo độ trễ).

## Nên làm

- [ ] Mục 6.1.5 (tr. 60): câu "chỉ cần một lệnh docker compose up" chỉ đúng khi đã có tệp `backend/.env` (khóa Gemini để trống được).

## Làm nếu còn thời gian

- [ ] Hai thành viên đọc lại vài đoạn trong `Cham_dien_giai_Gemini.xlsx` để tự tin khi bị hỏi.

## Trả lời khi bảo vệ

- **Gemini diễn giải có đúng không?** Đã chấm sơ bộ 25 đoạn bằng một mô hình khác hãng (Claude Opus 5.6), thang 0–2: khớp mô hình 1,60; triệu chứng 1,76; khuyến nghị 1,68. Lỗi chính: tả thán thư là bệnh trên lá, suy diễn quá mức từ XAI. Chưa có chuyên gia nông học. Chẩn đoán do ChiliEdgeNet làm hoàn toàn, Gemini có thể tắt đi.
- **Đưa ảnh không phải ớt vào thì sao?** Web so đặc trưng của ảnh với ảnh ớt đã học (khoảng cách Mahalanobis) và cảnh báo nếu quá xa. Ngưỡng là bách phân vị 99 trên tập val, không dùng tập test. Bắt được 949/1.000 ảnh lá vải, báo nhầm 3/373 ảnh ớt. Chưa bắt hết: khi ảnh có viền xám giống ảnh huấn luyện thì còn 72,3%.
- **Vì sao có hai số 20,24 ms và khoảng 25,6 ms?** Đo trên hai máy Kaggle khác nhau (Xeon 2,00 GHz và 2,20 GHz), môi trường cũng khác. Không ghép p95 của máy này với trung bình của máy kia.
- **Đã thử với người dùng thật chưa?** Chưa; đồ án kiểm thử chức năng và API, phần này là hướng phát triển.

## Đã xong ngày 31/12/2026

- [x] Cờ `ood` mới trong web (`model/ood.py`, `ood_stats.npz`, `tao_ood_stats.py`), chép vào cả hai thư mục mã nguồn. Đổi checkpoint thì phải chạy lại `tao_ood_stats.py`.
- [x] Word: mục 6.1.2, 6.2.4, 6.3, 7.1, 7.2, Bảng 6.2, bảng viết tắt; thêm tài liệu [23], [31] và đánh số lại.
- [x] Thay Hình 6.1, 6.2, 6.5, 6.7; sửa số trang trong mục lục và các danh mục.
- [x] Chấm sơ bộ đoạn diễn giải của Gemini, thêm vào mục 6.3, sửa 6.1.4, 7.1, 7.2.

## Đã xong ngày 30/12/2026

- [x] Tệp ảnh hỏng trả mã 400 kèm thông báo, thay vì 500.
- [x] Chạy thử Docker từ bản sao của mã nguồn nộp.
- [x] Đồng bộ code web giữa `NopBai_SourceCode/03_WebApp` và `_DUNG_TRONG_BAI/5_ma_nguon/03_WebApp`.
- [x] Đo p95 trên Kaggle và thêm vào mục 4.1.
- [x] Cập nhật Bảng 6.2, 6.3, mục 6.2.2, 6.2.3, 6.5, 7.1, 7.2.

Tắt Docker khi xem xong: `docker compose -p chilireview down`
