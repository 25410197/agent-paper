# Các ý cần sửa (theo 3 ý của `xac_nhan_lai.md`)

**Phạm vi:** chưa có yêu cầu sửa đề cương ngay. Các ý dưới đây chỉ cần hoàn thiện trong **báo cáo cuối kì** (`.docx` IE501 và `body.tex`). Đề cương để nguyên.

| Ý | Nội dung | Trạng thái |
|---|---|---|
| 1 | Quy trình gán nhãn và kiểm tra chéo | Nhóm đã làm, chỉ cần **viết vào mục 3.1** của báo cáo |
| 2 | Thí nghiệm nhiều seed | Nhóm chạy lại, **chờ kết quả Kaggle** rồi cập nhật báo cáo |
| 3 | Các điểm phụ (hai bài báo ớt, PDF mất trang, few-shot) | Đã kiểm chứng xong, có 1 điểm cần nhóm xác nhận |

---

## Ý 1. Quy trình gán nhãn và kiểm tra chéo (báo cáo, mục 3.1)

**Nhận xét của thầy** (`nhận xét đồ án của thầy.md`, dòng 30): *"Chưa nêu số ảnh mỗi lớp, định dạng/kích thước ảnh, quy trình gán nhãn và kiểm tra chéo."*

**Báo cáo mục 3.1 đã có:**
- Số ảnh mỗi lớp (Bảng 3.1): anthracnose 407, healthy 514, leaf_curl 514, leaf_spot 503, yellow_leaf 523. Tổng 2.461 = 1.597 / 491 / 373.
- Kích thước: gốc khoảng 12.000×9.000 px, lưu 300×300, resize 224×224.
- Điều kiện chụp: camera điện thoại, phông nền trắng, thu ở Củ Chi.
- Tiêu chí gán nhãn theo triệu chứng từng lớp, và câu nói nhãn chưa xác nhận bằng xét nghiệm.

**Báo cáo mục 3.1 còn thiếu:**
1. **Quy trình kiểm tra chéo.** Thêm đoạn sau vào sau đoạn mô tả tiêu chí nhãn (điền phần trong ngoặc vuông theo đúng việc nhóm đã làm):

> Sau khi gán nhãn, hai thành viên cùng ngồi rà soát lại [toàn bộ ảnh / các mẫu khó và mẫu ở ranh giới giữa các lớp, đặc biệt `leaf_curl` và `yellow_leaf`], đối chiếu với đặc trưng triệu chứng của từng lớp và thống nhất nhãn khi có bất đồng. Quy trình này chưa có chuyên gia bệnh cây xác nhận.

2. **Định dạng file ảnh (JPG hay PNG).** Chỉ có kích thước, chưa ghi định dạng. Thêm vài chữ.

**Lưu ý khi viết:**
- Nhóm ngồi cùng nhau xem thì ghi "cùng rà soát", **không** ghi "độc lập".
- Chỉ ghi số ảnh bị đổi nhãn nếu nhớ chính xác. Không ước chừng.
- Không ghi "độ tin cậy cao" khi chưa có chỉ số đồng thuận.

---

## Ý 2. Thí nghiệm nhiều seed

**Quyết định:** chạy lại 5 seed. Hướng dẫn chạy: `huong_dan_chay_multiseed.md` (cùng cấp với `xac_nhan_lai.md`). Đề cương giữ nguyên câu "lặp lại các thí nghiệm chính với nhiều seed".

**Sau khi có kết quả**, sửa ở `body.tex` các chỗ đang ghi "single run, seed 42":

| Dòng | Hiện tại | Cần sửa |
|---|---|---|
| 16 | "...same seed-42 protocol" | Mean ± std qua 5 seed |
| 162, 182 | Cấu hình "Seed 42" | Ghi danh sách seed đã chạy |
| 187 | "single run with seed 42... does not report mean or standard deviation" | Viết lại thành mean ± std (n = 5) |
| 195, 215 | "each architecture was still run only once" | Cập nhật theo kết quả đa seed |
| 205, 213 | 97.86% / 98.93% / chênh 0.80 pp | Thay bằng mean ± std, so với độ lệch giữa các seed |
| 219 | Chú thích Table 4 "single seed-42 run" | Cập nhật chú thích |
| 558 | Kết luận "seed 42... each run once" | Cập nhật kết luận |
| 562 | "Future directions include repeating across multiple seeds" | Bỏ khỏi hướng phát triển |

Cập nhật tương ứng trong báo cáo IE501 (`.docx`): mục 7.2 và mọi chỗ ghi seed 42.

**Lưu ý trung thực:**
- Số liệu seed 42 cũ nằm trong 5 seed, dùng lại được.
- Nếu chỉ chạy được S2 (hết giờ GPU) thì ghi rõ chỉ chạy kịch bản augmented.
- Nếu mean ± std của hai mô hình chồng lấn, giữ cách nói "xu hướng", không viết "xếp hạng".

---

## Ý 3. Các điểm phụ

### 3a. Hai bài báo cây ớt (đã kiểm chứng toàn văn, PDF nằm trong thư mục này)

| Số trong đề cương | Số trong báo cáo | Bài | File |
|---|---|---|---|
| [9] | [21] | Kanaparthi & Ilango, Sci. Rep. 16:4360 (2026) | `09_Kanaparthi_Ilango_2026_SciRep.pdf` |
| [10] | [30] | Odounfa et al., Discover AI 5:315 (2025) | `10_Odounfa_2025_DiscoverAI.pdf` |

DOI của cả hai đều đúng, khớp Crossref và `refs.tex`.

- **[9]:** bài toán **phát hiện (detection)** bằng họ YOLO. YOLOv5 mAP@0.5 86.1%, YOLOv7 67.5%, YOLOv8 95.1%, Modified YOLOv8 99.5%. 20 lớp bệnh và sâu hại, Guntur (Ấn Độ). Không báo cáo tham số, độ trễ, XAI, ứng dụng web hay chuyển miền. Số ảnh gốc ghi không thống nhất trong bài (8.000 và hơn 28.800), nên không trích số này.
- **[10]:** 534 ảnh ba lớp (213 anthracnose, 202 TYLCV, 119 khỏe), Benin, so sánh 13 mô hình. YOLOv8: mAP@0.5 = 0.995, 3.1M tham số, 8.7 GFLOPs, 1.2 ms (GPU T4). MobileNetV2: 96.25%, 3.54M tham số, 0.32 GFLOPs, 12.8 ms. Không có XAI, ứng dụng web, chuyển miền hay chạy ngoại tuyến trên CPU.

**Báo cáo mục 2.6** (hiện chỉ nhận xét chung, không số liệu, vẫn đúng). Nếu muốn chính xác hơn, thay bằng:

> Riêng với cây ớt, Kanaparthi và Ilango [21] dùng họ YOLO để phát hiện bệnh và sâu hại trên lá ớt (20 lớp), còn Odounfa và cộng sự [30] so sánh 13 mô hình học sâu trên 534 ảnh ba lớp tại Benin, trong đó mô hình nhẹ nhất được báo cáo (MobileNetV2) có khoảng 3,54 triệu tham số. Cả hai chưa đặt trọng tâm vào kiến trúc siêu nhẹ để chạy ngoại tuyến trên CPU phổ thông, chưa tích hợp XAI đa cơ chế, đánh giá chuyển miền hay triển khai thành ứng dụng web đóng gói sẵn.

Câu này **không nhắc ngưỡng 700 nghìn tham số**. Đó là mục tiêu thiết kế của riêng đề tài, hai bài kia không đặt ra ngưỡng này, và con số đã có ở phần mục tiêu của báo cáo.

### 3b. PDF đề cương bị mất trang: đã xong
File `DeCuongDATN(DonDATN)_...pdf` hiện có đủ 17 trang, đến trang chữ ký. Trang 9–12 ít chữ vì là trang hình. Không còn là việc cần xác nhận.

### 3c. Điểm cần nhóm xác nhận: few-shot `leaf_curl` và tập train
- Báo cáo (Bảng 3.1) ghi train = **1.597 ảnh**, "chia một lần, giữ cố định".
- Notebook `cay-ot-1.ipynb` ghép thêm ảnh few-shot `leaf_curl` từ bộ ngoài (ChiliBD) vào train khi `USE_FEWSHOT_JOIN = True`.
- Nếu lần chạy báo cáo có bật tùy chọn này thì train lớn hơn 1.597 và cần ghi rõ trong báo cáo. Nếu không bật thì khớp.
- RTR gốc **không** ghép few-shot. Nếu hai mô hình khác dữ liệu train thì phải nói rõ khi so sánh, hoặc chạy RTR với cùng dữ liệu.

---

## Việc cần sửa trong `xac_nhan_lai.md`
- Xóa ý PDF mất trang (3b).
- Mục hai bài báo ớt: ghi "đã kiểm chứng từ toàn văn, xem thư mục `tai_lieu_tham_khao_9_10`".
- Ghi chú đề cương đánh số [9], [10] còn báo cáo đánh số [21], [30] cho cùng một bài.
- Ghi rõ phạm vi: sửa ở báo cáo cuối kì, chưa sửa đề cương.
