# Nội dung đăng ký đề tài đồ án tốt nghiệp

## Tên đề tài (tiếng Việt)

Xây dựng web nhận diện và phân loại bệnh lý cho cây ớt

## Tên đề tài (tiếng Anh)

Developing a web application for chili plant disease detection and classification

## Mô tả ngắn gọn đề tài

Đề tài hướng tới xây dựng một ứng dụng web giúp người trồng ớt nhận diện sớm các bệnh thường gặp trên lá và quả ớt (thán thư, xoăn lá, đốm lá, vàng lá) chỉ từ một ảnh chụp. Phần lõi của hệ thống là một mô hình học sâu lai CNN-Transformer được thiết kế gọn nhẹ, dưới 700 nghìn tham số, có thể chạy ngoại tuyến trên CPU của máy tính thông thường mà không cần GPU hay kết nối mạng.

Nhóm sẽ tự thu thập bộ dữ liệu ảnh bệnh ớt tại Củ Chi, xây dựng mô hình dựa trên MobileNetV2 kết hợp một khối Transformer cỡ nhỏ, sau đó so sánh với các mô hình từ những nghiên cứu gần đây, phân tích vai trò từng thành phần bằng kiểm định thống kê và thử nghiệm với ảnh nhòe, thiếu sáng cũng như dữ liệu từ nguồn khác. Ứng dụng web (FastAPI, Next.js) sẽ hiển thị kết quả chẩn đoán kèm bản đồ giải thích vùng ảnh mà mô hình dựa vào, đồng thời sinh lời giải thích và hỗ trợ hỏi đáp về bệnh bằng tiếng Việt.

Kết quả dự kiến là một mô hình đạt độ chính xác trên 97% với độ trễ dưới 50 ms mỗi ảnh trên CPU, cùng một ứng dụng web hoàn chỉnh, dễ triển khai bằng Docker.

### Bản rút gọn (dùng nếu ô mô tả giới hạn số ký tự)

Xây dựng ứng dụng web nhận diện năm lớp bệnh trên lá và quả ớt từ ảnh chụp. Phần lõi là một mô hình lai CNN-Transformer gọn nhẹ, chạy ngoại tuyến trên CPU, huấn luyện trên bộ dữ liệu tự thu thập tại Củ Chi. Mô hình sẽ được so sánh với các phương pháp gần đây, đánh giá bằng kiểm định thống kê và thử nghiệm độ bền. Ứng dụng web hiển thị kết quả chẩn đoán, bản đồ giải thích và lời giải thích bằng tiếng Việt.

## Thông tin khác (nếu form hỏi thêm)

- Cán bộ hướng dẫn: ThS. Đỗ Minh Tiến
- Sinh viên thực hiện:
  - Tô Minh Hải – MSSV: 25410197
  - Nguyễn Hoài Tiến – MSSV: 25410316
- Thời gian thực hiện: 05/11/2026 đến 17/01/2027
