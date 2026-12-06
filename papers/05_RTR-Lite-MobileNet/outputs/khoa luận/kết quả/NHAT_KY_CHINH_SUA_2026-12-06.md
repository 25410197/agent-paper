# Nhật ký quét lỗi, chỉnh sửa và đồng bộ đồ án (2026-12-06)

- **Mốc đối chiếu gốc:** commit `c9c7853` (`HEAD` sau khi pull các cập nhật IE501 của Hải)
- **Tệp báo cáo chính:**
  - `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx`
  - `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.pdf`
- **Thư mục liên quan đã đồng bộ:** `outputs/_DUNG_TRONG_BAI/` và `outputs/NopBai_SourceCode/05_SoLieu/`

---

## 1. Các lỗi cấu trúc, tham chiếu & chính tả đã sửa trong báo cáo `.docx`

| STT | Vị trí | Trước khi sửa | Sau khi sửa |
|---|---|---|---|
| 1 | Mục 6.3 (đoạn dưới Hình 6.11) | `Hai tính năng ở Hình 6.10–6.9 minh họa một hướng ứng dụng thực tế... độ chính xác y khoa/nông học trong đồ án...` | `Ngoài nhãn và xác suất, hai tính năng ở Hình 6.10–6.11 trả thêm một đoạn giải thích và một khung hỏi đáp bằng ngôn ngữ tự nhiên, vì nông dân cần biết nên xử lý thế nào hơn là đọc một con số. Nội dung do LLM sinh ra chưa được đánh giá định lượng về độ chính xác nông học trong đồ án, nên chỉ nên xem đây là tính năng hỗ trợ minh họa, không phải một kết quả thực nghiệm.` |
| 2 | Mục 6.1.1 (thứ tự Hình 6.1 & 6.2) | Đoạn `"Hình 6.2 trình bày cùng hệ thống theo các tầng..."` và ảnh `Hình 6.2` nằm xen giữa caption `Hình 6.1` và đoạn `"Hình 6.1 mô tả luồng dữ liệu..."`. | Chuyển đoạn `"Hình 6.1 mô tả luồng dữ liệu của một lượt chẩn đoán..."` lên ngay sau caption `Hình 6.1` và trước phần `Hình 6.2`. |
| 3 | Mục 4.1 (*Số lần chạy và cách kiểm định*) | `...trên cùng 373 ảnh test (Bảng 4.5–4.9), và cho phép so sánh ghép cặp giữa hai checkpoint trên cùng 1.463 ảnh truy vấn liên bộ dữ liệu (Bảng 4.13)...` | `...trên cùng 373 ảnh test (Bảng 4.5–4.8), và cho phép so sánh ghép cặp giữa hai checkpoint trên cùng 1.463 ảnh truy vấn liên bộ dữ liệu (Bảng 4.10)...` |
| 4 | Mục lục (TOC) | Thiếu mục `Phân công thực hiện` và `6.2.4. Biểu đồ hoạt động`; số trang lệch sau khi thêm 3 hình. | Đã chạy Word cập nhật toàn bộ trường TOC (`Phân công thực hiện` tr. 6; `6.2.4. Biểu đồ hoạt động` tr. 58; đồng bộ lại toàn bộ số trang). |
| 5 | Danh mục hình vẽ | Thiếu `Hình 3.1`, `Hình 6.2`, `Hình 6.6`; số thứ tự và số trang của các hình còn theo bản cũ. | Đã cập nhật đủ 22 hình (`Hình 3.1`–`Hình 6.11`) đúng số trang theo Word. |
| 6 | Danh mục bảng | Số trang cũ trước khi thêm 3 hình mới. | Đã cập nhật lại số trang cho đủ 17 bảng (`Bảng 3.1`–`Bảng 6.1`). |

---

## 2. Các điểm văn phong & tính chuẩn xác số liệu đã sửa theo review (`2026-12-06_25410197_Tô Minh Hải_review.md`)

| STT | Vị trí | Trước khi sửa | Sau khi sửa |
|---|---|---|---|
| 1 | Mục 3.2.3 | `Bất chấp tên gọi có yếu tố "Former" gợi liên tưởng ngôn ngữ, ChiliEdgeNet hoàn toàn là một mô hình thị giác...` | `Dù ba kỹ thuật dưới đây vay từ LLM, ChiliEdgeNet hoàn toàn là một mô hình thị giác...` |
| 2 | Mục 4.4 | `Các kết quả này cho thấy khối Tiny Transformer giúp duy trì biểu diễn đặc trưng dưới điều kiện suy giảm thị giác nghiêm trọng, hơn là mang lại một lợi thế ổn định trên ảnh sạch.` | `Với một lần chạy seed 42, kết quả này gợi ý khối Tiny Transformer giúp giữ độ chính xác khi ảnh suy giảm nặng, chưa đủ để khẳng định lợi thế ổn định trên ảnh sạch.` |
| 3 | Mục 6.3 (khối Robustness) | `Khối Robustness minh họa trực tiếp phát hiện ở mục 4.4: kéo thanh trượt tối làm ảnh giảm sáng nhưng dự đoán của checkpoint augmented vẫn giữ nguyên trong đa số trường hợp nhẹ, tương ứng với mức tăng bền do tăng cường dữ liệu và vai trò của khối Tiny Transformer đã đo định lượng ở Chương 4.` | `Khối Robustness cho người xem tự thử kiểu suy giảm đã dùng ở mục 4.4: kéo thanh trượt tối thì dự đoán của checkpoint augmented thường giữ nguyên ở mức nhẹ. Đây là minh họa tương tác, không phải một phép đo định lượng.` |
| 4 | Mục 7.1 | `Cả hai checkpoint đều huấn luyện với seed 42, cùng kiến trúc, cùng siêu tham số cơ sở; hồ sơ huấn luyện vẫn cần được củng cố thêm bằng log thực thi hoặc file cấu hình đầy đủ.` | `Cả hai checkpoint đều huấn luyện với seed 42, cùng kiến trúc, cùng siêu tham số cơ sở; nhật ký thực thi và tệp cấu hình đầy đủ của lần thích nghi few-shot chưa được lưu kèm, nên người đọc chưa kiểm chứng độc lập lại được cấu hình huấn luyện của checkpoint này.` |
| 5 | Kết luận | `Điểm cắt xương sống tại features[0:14] giữ được lưới đặc trưng 14×14 (196 token), nhờ đó bản đồ Attention Rollout ở Chương 5 đủ mịn để khoanh vùng triệu chứng.` | `Điểm cắt xương sống tại features[0:14] giữ được lưới đặc trưng 14×14 (196 token), nên bản đồ Attention Rollout ở Chương 5 mịn gấp bốn lần lưới 7×7; độ mịn này chưa được đối chiếu với vùng triệu chứng ground-truth.` |
| 6 | Mục 6.1.3 & 6.2.2 | `có tắt cả ba mô-đun XAI` / `và tắt cả XAI lẫn diễn giải` | `trong đó cả ba mô-đun XAI đều tắt` / `và tắt cả phần XAI lẫn phần diễn giải` |
| 7 | Mở đầu (Mục tiêu 4, Phạm vi, Đóng góp), Mục 4.1, Mục 4.7 | Cụm từ tự đánh giá (`Đánh giá mô hình một cách toàn diện:`, `trình bày minh bạch`, `minh chứng khả thi`) | Đổi thành: `Đánh giá mô hình bằng ba phép đo:`, `được nêu ở Chương 7` / `Vì hai lựa chọn này dựa trên kết quả test, mục 4.2 xem chúng là phân tích khám phá...`, `bằng chứng sơ bộ về khả năng tích hợp`. |

> **Xuất PDF:** Đã xuất lại `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.pdf` trực tiếp từ Microsoft Word sau khi cập nhật các trường TOC/Danh mục.

---

## 3. Dọn dẹp & đồng bộ các thư mục nộp bài

1. **Xóa file tạm Word:** xóa `~$AnTotNghiep_ChiliEdgeNet.docx` trong `outputs/khoa luận/kết quả/`.
2. **Đồng bộ `outputs/_DUNG_TRONG_BAI/1_ban_nop/`:**
   - Xóa bản IE400 cũ: `25410197_Tô Minh Hải.docx`, `25410197_Tô Minh Hải.pdf`.
   - Chép bản mới: `25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx` và `.pdf` (đã đối chiếu hash MD5 khớp 100% với `outputs/khoa luận/kết quả/`).
3. **Đồng bộ `outputs/_DUNG_TRONG_BAI/3_hinh_goc/`:**
   - Đánh lại số toàn bộ tệp ảnh theo đúng số hình mới (`3.1`–`6.11`), đổi `Hinh_6.2-6.4_(file_goc).drawio` → `Hinh_6.3-6.5_(file_goc).drawio`.
   - Trích xuất bổ sung 3 hình mới từ `.docx`: `Hinh_3.1_quy_trinh_thuc_hien.png`, `Hinh_6.2_kien_truc_phan_tang.png`, `Hinh_6.6_bieu_do_hoat_dong.png`.
4. **Đồng bộ `outputs/_DUNG_TRONG_BAI/4_so_lieu_do_an/` và `5_ma_nguon/`:**
   - Chép bổ sung `baseline/` từ `NopBai_SourceCode/05_SoLieu/baseline/` vào `4_so_lieu_do_an/baseline/`.
   - Đồng bộ `5_ma_nguon/README_NOP_BAI.md` từ `NopBai_SourceCode/README_NOP_BAI.md`.
5. **Cập nhật tài liệu đối chiếu:**
   - `outputs/NopBai_SourceCode/05_SoLieu/BANG_SO_LIEU.md`
   - `outputs/_DUNG_TRONG_BAI/4_so_lieu_do_an/BANG_SO_LIEU.md`
   - `outputs/_DUNG_TRONG_BAI/README.md`

---

## 4. Kết quả kiểm tra tự động sau chỉnh sửa

- **File lock `~$*` trong `papers/05_RTR-Lite-MobileNet/`:** `0` file.
- **Tài liệu tham khảo:** `44/44` mục `[1]–[44]` được trích dẫn đầy đủ trong thân bài, không có mục mồ côi.
- **Từ khóa tàn dư (`chuyên đề`, `IE400`, `Khoa Công nghệ Thông tin`, `Former` cho ChiliEdgeNet, `y khoa/nông học`):** `0` lỗi sót.
- **Độ khớp hash MD5:**
  - `khoa luận/kết quả/*.{docx,pdf}` ↔ `_DUNG_TRONG_BAI/1_ban_nop/*.{docx,pdf}`: khớp 100%.
  - `NopBai_SourceCode/` (trừ `05_SoLieu/`) ↔ `_DUNG_TRONG_BAI/5_ma_nguon/`: khớp 100%.
  - `NopBai_SourceCode/05_SoLieu/` (trừ `BANG_SO_LIEU.md` khác đường dẫn tương đối) ↔ `_DUNG_TRONG_BAI/4_so_lieu_do_an/`: khớp 100%.
- **Lưu ý chưa đụng tới (từ trước):**
  - Hai file xóa `outputs/webapp/.env.example` và `outputs/webapp/backend/.env.example` đã có sẵn trong working tree trước khi chỉnh sửa (nằm ngoài `NopBai_SourceCode/`).
  - Các mục mang tính quyết định tác giả trong review (như giữ nguyên Bảng 4.11 & 6.1 ở hai chương hay gộp về một bảng, câu mở đầu Chương 2–7, số công trình ở mục 2.8, giải thích chi tiết giá trị `122,76 ms` ở 6.4.3) vẫn giữ nguyên hiện trạng để tác giả tự cân nhắc nếu muốn chỉnh thêm.

