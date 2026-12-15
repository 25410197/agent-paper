# Hướng dẫn chạy multi-seed và các file cần gửi lại

## 1. Hai notebook cần chạy

| Mô hình | Notebook | Vị trí |
|---|---|---|
| ChiliEdgeNet (đề xuất) | `cay-ot-1_multiseed.ipynb` | `NopBai_SourceCode/01_Model_DeXuat/model đề xuất/` |
| RTR_Lite_MobileNet (gốc) | `RTR_Lite_MobileNet_multiseed.ipynb` | `notebooks/` |

Mỗi notebook train `5 seed × 2 kịch bản = 10 lần` (30 epoch mỗi lần). Chạy **Run All đúng 1 lần**.

## 2. Việc cần làm trước khi chạy

- [ ] Add đủ dataset vào Input trên Kaggle:
  - `ot-21-06/dataset_smartcrop_plit_300` (cả hai notebook)
  - `chili-fewshot-learning/5shot` (chỉ notebook ChiliEdgeNet)
- [ ] Bật GPU (T4 x2 hoặc P100).
- [ ] Kiểm tra `DATASET_PATH` của notebook RTR. File gốc ghi placeholder `YOUR-DATASET-NAME`, bản multi-seed đã đổi sang bộ `smartcrop_plit_300`.
- [ ] Chốt `SEEDS = [42, 1, 2, 3, 4]` trước khi chạy. **Không đổi seed sau khi thấy kết quả.**
- [ ] Hết giờ GPU thì đặt `RUN_SCENARIOS = ['S2']` (chỉ chạy kịch bản augmented). Ghi lại là đã rút gọn.
- [ ] Bị ngắt session: chạy lại cell vòng lặp. Các cặp (seed, scenario) đã xong sẽ được bỏ qua.

## 3. File cần gửi lại (nằm trong `/kaggle/working`)

### ChiliEdgeNet
| File | Nội dung |
|---|---|
| `chili_multiseed_raw.csv` | Mỗi dòng là một seed × kịch bản: acc, precision, recall, F1 macro, params, best_val_acc, F1 từng class |
| `chili_multiseed_summary.csv` | mean, std (ddof=1), min, max theo kịch bản |
| `chili_multiseed_preds.npz` | Dự đoán trên tập test của từng seed, nhãn thật, tên file ảnh test |

### RTR_Lite_MobileNet (gốc)
| File | Nội dung |
|---|---|
| `orig_multiseed_raw.csv` | Như trên |
| `orig_multiseed_summary.csv` | Như trên |
| `orig_multiseed_preds.npz` | Như trên |

### Kèm theo
- [ ] Phần log in ra của **cell cuối** mỗi notebook (bảng RAW và dòng MEAN ± STD).
- [ ] Nếu có lỗi hoặc run nào bị bỏ: gửi dòng lỗi và ghi rõ seed, kịch bản nào.

Không cần gửi các file `.pth`.

## 4. Mình sẽ làm gì khi nhận kết quả

1. Tính mean ± std của accuracy và macro-F1 cho từng mô hình và từng kịch bản.
2. Kiểm tra `test_paths` của hai mô hình có trùng nhau không, rồi chạy McNemar/Holm theo từng seed.
3. Đánh giá chênh lệch ChiliEdgeNet và RTR (trước đây 0.80 pp, tức 3 ảnh) so với độ lệch giữa các seed.
4. Cập nhật `body.tex`, `xac_nhan_lai.md` và đề cương:
   - Các câu "single run, seed 42" (dòng 16, 187, 195, 215, 219, 558).
   - Mục hướng phát triển (dòng 562) chuyển thành kết quả thực.
   - Đề cương: bỏ Phương án B, ghi đúng số seed đã chạy.

## 5. Lưu ý khi viết báo cáo

- Hai mô hình có thể không cùng điều kiện dữ liệu: ChiliEdgeNet ghép thêm ảnh few-shot `leaf_curl` vào train, RTR gốc thì không. Cần nói rõ trong báo cáo, hoặc chạy lại RTR với cùng dữ liệu.
- Std tính trên n=5 chỉ mang tính tham khảo. Không dùng để kết luận "ổn định tuyệt đối".
- Nếu mean ± std của hai mô hình chồng lấn, giữ cách diễn giải thận trọng ("xu hướng", không phải "xếp hạng").
