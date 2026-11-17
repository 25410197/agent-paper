# Ảnh mẫu cho demo (Example gallery)

Đặt 5 ảnh vào thư mục này, đặt tên **đúng theo lớp** để nút "ảnh mẫu" trên web chạy được:

- `anthracnose.jpg`
- `healthy.jpg`
- `leaf_curl.jpg`
- `leaf_spot.jpg`
- `yellow_leaf.jpg`

Gợi ý: lấy mỗi lớp 1 ảnh đẹp từ tập test trên Kaggle
(`dataset_smartcrop_plit_300/test/<lớp>/...`) — nên chọn ảnh model đoán đúng, rõ triệu chứng,
để demo trực tiếp thuyết phục.

Nút nào thiếu ảnh sẽ tự ẩn (không lỗi). Có thể đổi danh sách trong `frontend/app/page.tsx` (mảng `SAMPLES`).
