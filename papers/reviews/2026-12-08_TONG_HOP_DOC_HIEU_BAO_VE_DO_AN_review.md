# Review humanizer-vi: TONG_HOP_DOC_HIEU_BAO_VE_DO_AN.md

- **Ngày review:** 2026-12-08
- **File nguồn:** `papers/05_RTR-Lite-MobileNet/outputs/TONG_HOP_DOC_HIEU_BAO_VE_DO_AN.md`
- **Skill:** humanizer-vi v1.0.0
- **Phạm vi:** Đã đọc toàn bộ 216 dòng (8 mục chính) từ đầu đến cuối. Bảng số liệu, khối trích tên tệp, mã lệnh, công thức và thuật ngữ chuyên ngành giữ nguyên theo quy tắc bỏ qua của skill.

## Tóm tắt
Mức độ "giọng AI" tổng thể: **thấp**. Văn bản đi thẳng vào số liệu, cấu trúc mô hình, kết quả ablation và chi tiết mã nguồn, không dùng lời mở đầu rào đón, không chèn gạch ngang nối mệnh đề, không in đậm danh sách làm cảnh và không có từ sáo thổi phồng. Không phát hiện đoạn cần viết lại bắt buộc.

## Thống kê theo mẫu
| Mẫu (§) | Số lần | Mức |
|---|---|---|
| §1–§5 Dàn dựng / đối xứng thừa / câu chốt / rào đón | 0 (chỉ có 3 chỗ phủ định trực tiếp để giải đáp hiểu nhầm ở Mục 7, hợp lệ) | sạch |
| §6–§10 Nhịp theo luật / gạch ngang nối mệnh đề | 0 | sạch |
| §11–§14 Văn dịch ("được... bởi", danh hóa, "một cách + tính từ") | 0 | sạch |
| §15–§21 Thổi phồng / từ sáo / uy tín mượn | 0 | sạch |
| §22–§24 In đậm làm cảnh / tiêu đề trang trí / ngoặc cong | 0 | sạch |
| §25–§29 Dư thừa chatbot / giới hạn kiến thức / viết về tài liệu | 0 | sạch |

## Các ý review
Không có dấu hiệu cần sửa. Các phép phủ định xuất hiện ở Mục 7 (câu 2, 8, 11) đều trả lời trực tiếp cho câu hỏi phản biện cụ thể và đi kèm số liệu đối chiếu ngay sau đó, thuộc trường hợp giữ nguyên theo mục "Khi nào không sửa" của skill `humanizer-vi`. Tương tự, các gạch nối `–` chỉ dùng trong khoảng số hoặc khoảng mục (`0–100%`, `4.4–4.6`, `6.1–6.5`), không dùng nối mệnh đề.

## Điểm giữ nguyên
- Văn phong kỹ thuật trung tính, giữ nguyên thuật ngữ tiếng Anh chuyên ngành (`accuracy`, `macro-F1`, `backbone`, `seed`, `checkpoint`, `round-trip`, `debounce`, `baseline`) và định dạng dấu thập phân phẩy thống nhất theo bản đồ án tiếng Việt.
- Các chi tiết cụ thể đối chiếu từ mã nguồn và `BANG_SO_LIEU.md`: lỗi `WEBAPP_ROOT` trỏ `"webapp"` thay vì `"03_WebApp"` trong `realtime_webcam_demo.py`, dòng trùng `IMG_20260207_164930.jpg` trong file JSONL đối chiếu Gemini, và lý do không đưa `56,45%` accuracy của phiên demo webcam vào Bảng 4.11/6.1.
