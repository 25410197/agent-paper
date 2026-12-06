Review văn bản tiếng Việt trong một file bằng skill `humanizer-vi`, xuất các ý review ra file markdown theo ngày trong `papers/reviews/`.

**Đường dẫn file cần review:** $ARGUMENTS

---

**Quy tắc cứng:** Chỉ REVIEW, không sửa file nguồn. Không ghi gì vào file đầu vào.

**Bước 1 — Kiểm tra đầu vào**

- Nếu `$ARGUMENTS` rỗng → dừng và hỏi người dùng đường dẫn file.
- Nếu file không tồn tại → dừng và báo:
  ```
  ❌ Không tìm thấy file: $ARGUMENTS
  ```
- Chấp nhận đường dẫn tuyệt đối hoặc tương đối so với thư mục gốc project. File là văn bản (`.md`, `.txt`, ...). Nếu là `.docx` hoặc `.pdf`, trích văn bản ra thư mục scratchpad trước rồi review bản trích đó (với PDF dùng `pdftotext -layout`).

**Bước 2 — Đọc và áp dụng skill**

1. Gọi skill `humanizer-vi` (qua Skill tool) để nạp quy tắc.
2. Đọc TOÀN BỘ file từ đĩa; file dài thì đọc từng đoạn đến khi phủ hết.
3. Chạy bước "Đánh dấu" của skill trên toàn văn bản, mạnh trước. Bỏ qua khối code, code nội dòng, lệnh, đường dẫn, YAML, công thức, bảng số liệu, trích dẫn. Giữ nguyên thuật ngữ tiếng Anh chuyên ngành.
4. Áp dụng mục "Khi nào không sửa": một mẫu yếu đứng một mình thì không báo; mẫu mạnh (§1 đến §5, §25) báo ngay khi gặp một lần.

**Bước 3 — Xác định file đầu ra**

- Thư mục: `papers/reviews/` (tạo nếu chưa có).
- Lấy ngày hôm nay (`YYYY-MM-DD`, chạy `date +%F` để chắc chắn).
- Tên file: `YYYY-MM-DD_<tên-file-nguồn-không-đuôi>_review.md`.
- Nếu file đó đã tồn tại (review nhiều lần trong ngày) → thêm hậu tố `_2`, `_3`... Không ghi đè.

**Bước 4 — Ghi file review** với cấu trúc sau:

```markdown
# Review humanizer-vi: <tên file nguồn>

- **Ngày review:** YYYY-MM-DD
- **File nguồn:** <đường dẫn>
- **Skill:** humanizer-vi v<version trong SKILL.md>
- **Phạm vi:** <số dòng/số phần đã rà; phần nào chưa phủ được nếu có>

## Tóm tắt
<2-3 câu: mức độ "giọng AI" tổng thể (thấp / vừa / cao), nhóm dấu hiệu nổi bật nhất, đoạn đáng sửa nhất>

## Thống kê theo mẫu
| Mẫu (§) | Số lần | Mức |
|---|---|---|
| §1 Không phải X mà là Y | 3 | mạnh |

## Các ý review
Sắp xếp mạnh trước. Mỗi ý gồm:

### <số>. <§ tên mẫu> — dòng <n> (hoặc mục "<tiêu đề>")
- **Trích nguyên văn:** > "<câu gốc>"
- **Vấn đề:** <1 câu vì sao nghe như AI/dịch máy>
- **Gợi ý viết lại:** > "<bản đề xuất, giữ nguyên mọi số liệu, tên, trích dẫn>"

## Dấu hiệu cấp đoạn / cấp tài liệu
<các lỗi cần nhìn ở quy mô lớn: câu chốt lặp sau mỗi mục, mục "Thách thức và triển vọng" rập khuôn, ba ý song song lặp lại, đổi ngôi xưng giữa chừng... Bỏ mục này nếu không có>

## Điểm giữ nguyên
<những chỗ đã có giọng người viết, chi tiết cụ thể nên giữ>

## Cần người viết xác nhận
<chỗ cần chi tiết cụ thể mà reviewer không có; câu hỏi bằng tiếng Việt. Không bịa số liệu, tên, trích dẫn. Bỏ mục này nếu không có>
```

Nếu văn bản không có dấu hiệu đáng kể (ví dụ văn đời thường đã tự nhiên) → vẫn ghi file, phần "Các ý review" ghi rõ "Không có dấu hiệu cần sửa" kèm lý do.

**Bước 5 — Báo kết quả cho người dùng**

Trả về ngắn gọn: đường dẫn file review vừa tạo, mức độ tổng thể, 3 dấu hiệu nổi bật nhất. Không dán lại toàn bộ review vào chat. Xác nhận file nguồn không bị thay đổi. Nếu người dùng muốn áp dụng các sửa đổi, hỏi lại rồi mới sửa, và khi đó dùng chế độ tệp của skill.
