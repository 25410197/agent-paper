# Nhận xét đồ án của thầy

## 1. Giới thiệu / Tổng quan

### Ưu điểm
- Đặt vấn đề thực tế rõ; tổng quan tài liệu có phân nhóm CNN nhẹ, ViT, kiến trúc lai và chỉ ra khoảng trống nghiên cứu.
- Có trích dẫn [1]–[19] xuyên suốt.

### Cần bổ sung
- Nhiều lỗi chính tả/đánh máy; chưa làm rõ khác biệt so với các nghiên cứu [9], [10] trên cùng cây ớt.
- Chưa nêu rõ người dùng và bối cảnh sử dụng ngay trong phần giới thiệu.

## 2. Mục tiêu

### Ưu điểm
- Tách mục tiêu tổng quát và cụ thể; có định lượng: ~2.500 ảnh, 5 lớp, <700k tham số, độ trễ vài chục ms, 3 kỹ thuật tiết kiệm tham số, McNemar + Holm, Wilson CI, ảnh nhòe/thiếu sáng, dữ liệu Bangladesh, 3 kỹ thuật XAI, web Docker.
- Bám sát tên đề tài, khả thi.

### Cần bổ sung
- Chưa có ngưỡng accuracy/macro-F1 tối thiểu; “vài chục ms” chưa gắn cấu hình CPU cụ thể.
- Chưa nêu phân bố ảnh mỗi lớp; tiêu chí “không giảm độ chính xác” so với RTR_Lite_MobileNetV2 chưa rõ.

## 3. Phạm vi

### Ưu điểm
- Chia phạm vi dữ liệu, kỹ thuật, ứng dụng và giới hạn khá đầy đủ.
- Giới hạn nghiên cứu trung thực: nền trắng khác ruộng thực tế, Bangladesh chỉ 4 lớp, độ trễ mới đo trên CPU PC, nội dung LLM chỉ tham khảo.

### Cần bổ sung
- Chưa nêu số ảnh mỗi lớp, định dạng/kích thước ảnh, quy trình gán nhãn và kiểm tra chéo.
- Chưa rõ cấu hình máy đo độ trễ, tỷ lệ ảnh lá/quả, chi tiết bộ Bangladesh.

## 4. Đối tượng

### Ưu điểm
- Xác định người dùng cuối là người trồng ớt và cán bộ kỹ thuật nông nghiệp.
- Xác định môi trường chạy offline trên máy tính cá nhân/máy chủ nhỏ, có định hướng mở rộng mobile/Raspberry Pi.

### Cần bổ sung
- Chưa có mục “Đối tượng nghiên cứu” tách riêng; chưa mô tả kịch bản sử dụng thực tế.
- Chưa nêu yêu cầu phần cứng/trình duyệt tối thiểu và đơn vị phân tích (ảnh, lượt chẩn đoán hay lớp bệnh).

## 5. Phương pháp thực hiện

### Ưu điểm
- 6 nội dung logic, mỗi nội dung có mục tiêu và phương pháp riêng.
- Đánh giá chặt: chia dữ liệu cố định 65:20:15, loại ảnh trùng, ablation, McNemar + Holm, Wilson CI, robustness, cross-domain few-shot, đo latency CPU, pruning/quantization, nhiều seed.
- XAI dùng 3 cơ chế khác nhau; có so sánh với Gemini zero-shot.

### Cần bổ sung
- Thiếu thông số huấn luyện: epoch, batch size, learning rate, optimizer, augmentation, số layer/head, dropout.
- Chưa nêu cách đo latency (warm-up, số lần chạy, trung bình/p95), ngưỡng cảnh báo OOD/confidence, xử lý mất cân bằng lớp.
- Chưa nêu phương pháp kiểm thử web, đánh giá chất lượng diễn giải Gemini, kỹ thuật phát hiện ảnh trùng và tiêu chí so sánh công bằng với mô hình tái cài đặt.

## 6. Kiến trúc và sơ đồ

### Ưu điểm
- Có 4 hình minh họa: kiến trúc tổng thể, ChiliEdgeNet, quy trình 6 bước, use case.
- Kiến trúc tách rõ frontend, backend, tầng AI, dữ liệu và Gemini API tùy chọn; có Docker Compose.

### Cần bổ sung
- PDF bị cắt ở trang 8, thiếu sơ đồ hoạt động/tuần tự/DFD; Hình 4 lỗi hiển thị actor.
- Chưa làm rõ luồng dữ liệu XAI trả về backend, logging/bảo mật ảnh người dùng, cơ chế load model và xử lý đồng thời.

## 7. Kết quả mong đợi

### Ưu điểm
- Kết quả kỳ vọng thể hiện qua mục tiêu và 6 nội dung: dataset, mô hình, đánh giá, XAI, web Docker offline, demo camera.
- Có định hướng sản phẩm phục vụ người dùng thực tế.

### Cần bổ sung
- Chưa có mục “Kết quả mong đợi” tách riêng với bảng sản phẩm bàn giao.
- Chưa có tiêu chí nghiệm thu định lượng cho từng sản phẩm và phương án khi không có Gemini API key.

