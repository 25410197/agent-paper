# Việc cần chạy lại trên Kaggle

Ghi ngày 31/12/2026. Notebook nằm trong `5_ma_nguon/01_Model_DeXuat/`. Đã chạy xong ngày 01/01/2027, kết quả đã chuyển vào `5_ma_nguon/05_SoLieu/`.

**Làm chung cho cả 4 file:** New Notebook → File → Import Notebook → Add Input → GPU T4, Internet On →
**Save Version → Save & Run All**. Có thể bấm chạy rồi tắt máy. Import lại file trong máy, đừng dùng bản cũ trên Kaggle.

## Bắt buộc

### [x] 1. Ablation + stress test + nén mô hình
- File: `model đề xuất/ChiliEdgeNet_3_Ablation_Compress.ipynb`
- Input: `chiliedge-ds` và `checkpoint` (bộ đã tạo từ `chiliedge-ckpt-seed42.zip`)
- Kiểm tra: dòng `clean` ra **98.93 / 99.20**; log **không** có `train lai 30 epoch`
- Tải về `1_ablation/`: mọi file `.csv`, `.png`, `.npz` và notebook đã có output
- Dùng cho: mục 4.4, Bảng 4.12, 4.13

### [x] 2. RTR_Lite_MobileNet (có train, lâu nhất)
- File: `notebooks/RTR_Lite_MobileNet_Experiment.ipynb`
- Input: `chiliedge-ds`
- Tải về `2_RTR/`: `results_summary.xlsx`, `best_model_s1.pth`, `best_model_s2.pth` và notebook đã có output
- Số cũ trong bài: S1 97,32%, S2 98,12%. Ra số khác là bình thường, **cứ lấy số mới, đừng chạy lại nhiều lần cho khớp**
- Dùng cho: Bảng 4.3, mục 4.2, mục 7.1

### [x] 3. Độ trễ p95 (không train)
- File: `notebooks/Do_do_tre_CPU_p95.ipynb`
- Input: không cần
- Tải về `3_p95/`: notebook đã có output
- Dùng cho: mục 4.1

## Nên làm nếu còn thời gian

### [x] 4. Đánh giá + XAI (không train)
- File: `model đề xuất/ChiliEdgeNet_2_Eval_XAI.ipynb`
- Input: `chiliedge-ds`, `checkpoint`, và **thêm** `c14_s1_seed42.pth` (trong `model đề xuất/model/`, bộ `checkpoint` chưa có file này)
- Kiểm tra: ảnh sạch S1 **97,86%**, S2 **98,93%**
- Tải về `4_eval_xai/`: notebook đã có output và các file `.csv`, `.png`

> Tải notebook có output: mở phiên bản đã chạy xong → ⋮ → Download code. File kết quả ở tab Output.

## Không cần chạy lại
`ChiliEdgeNet_1_Train`, `ChiliEdgeNet_1b_Train_5Seed`, `ChiliEdgeNet_4_CrossDataset_Local`, 16 baseline còn lại.

## Giữ lại
Ảnh chụp kết quả stress test 5 phép ngày 31/12. Lần chạy mới không còn hai phép này, nhưng mục 4.4 cần nêu:

| Phép | Có Transformer | Không Transformer | Chênh lệch |
|---|---|---|---|
| Nhiễu Gauss, độ lệch chuẩn 30 | 16,89% | 28,95% | −12,06 |
| Che khuất 40% | 42,90% | 51,74% | −8,85 |

## Việc nhỏ, không cần chạy
- [ ] Ngày ở Lời cam đoan và Lời cảm ơn đang là 31/12/2026: sửa nếu nộp ngày khác
- [ ] Trang Kaggle `chiliedge-ds`: thêm giấy phép và mô tả
- [ ] Google Drive cũ: gỡ, hoặc thay bằng bộ 2.461 ảnh
- [ ] Checkpoint demo camera `c14_s2_seed44.pth` có vẻ đã train kèm ảnh few-shot: cần đối chiếu với phần demo trong bài

## Nhắn Claude khi xong
> Tôi chạy xong rồi, kết quả ở `_DUNG_TRONG_BAI/5_ma_nguon/05_SoLieu`, đọc `VIEC_CAN_CHAY_LAI.md` rồi đối chiếu và cập nhật báo cáo Word, PDF.

Claude sẽ: đối chiếu số mới với bài; sửa Bảng 4.3, 4.12, 4.13; viết lại mục 4.4, chuyển Bảng 4.7 cũ xuống phụ lục;
sửa các câu kết luận liên quan; cập nhật `BANG_SO_LIEU.md`; xuất lại PDF.
