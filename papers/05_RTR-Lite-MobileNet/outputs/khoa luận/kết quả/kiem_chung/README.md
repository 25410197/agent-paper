# Script kiểm chứng số liệu bổ sung (29/12/2026)

| Script | Dùng cho | Chạy (từ thư mục này) |
|---|---|---|
| `kiem_tra_anh_trung.py` | Mục 3.1, 7.1: ảnh trùng, độ chính xác sau khi bỏ ảnh gần trùng | `python kiem_tra_anh_trung.py <đường dẫn outputs> <thư mục xuất ảnh>` |
| `kiem_thu_api.py` | Bảng 6.2 | `python kiem_thu_api.py <đường dẫn outputs>` |
| `do_ram_dong_thoi_nguong.py` | RAM 2,3 GB, 4 giây, 54 ms, 3,6 giây (mục 6.1.2); cờ uncertain/ood | `python do_ram_dong_thoi_nguong.py <đường dẫn outputs>` |

- Dùng đường dẫn tuyệt đối dạng `E:/...`.
- Dữ liệu đọc từ `C:/Users/lenov/Downloads/ChiliEdge-DS.zip` (khớp đúng Bảng 3.1); đổi đường dẫn trong script nếu chuyển chỗ.
- Script thứ ba cần `pywin32`, `uvicorn`, `httpx`. Khóa Gemini bị tắt nên không gọi ra ngoài.
- Thời gian phản hồi thay đổi theo máy và theo lần chạy.
