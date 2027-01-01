# Bảng nào trong đồ án lấy số liệu từ file nào

Đối chiếu với `1_ban_nop/25410197_25410316_Tô Minh Hải_Nguyễn Hoài Tiến.docx` (cập nhật ngày 31/12/2026). Đường dẫn tính từ thư mục này.

| Bảng | Nội dung | File số liệu |
|---|---|---|
| 3.1 | Phân bố lớp (test = 373 ảnh) | `c2_danh_gia_xai/c14_class_distribution.csv` |
| 3.2 | Siêu tham số Tiny Transformer | Không có file số liệu, lấy từ cấu hình mô hình (`5_ma_nguon`) |
| 4.1 | Cấu hình huấn luyện | Không có file số liệu, lấy từ `5_ma_nguon/01_Model_DeXuat/notebooks/C14_1_Train.ipynb` |
| 4.2 | Thay đổi khi thích nghi baseline | Không có file số liệu (bảng mô tả) |
| 4.3 | Độ chính xác S1/S2, F1, số tham số | ChiliEdgeNet: `c1_huan_luyen/c14_results.csv` (khoảng tin cậy ở `c2_danh_gia_xai/c14_bench_results.csv`). 16 baseline: `baseline/*_results_summary.xlsx`; bảng tổng hợp đã đối chiếu ở `baseline/bang_4.3_tong_hop.csv` (xem lưu ý 4) |
| 4.3b | Đối chứng 5 seed `[42, 1, 2, 3, 4]` ChiliEdgeNet vs RTR_Lite_MobileNet | `multiseed/chili_multiseed_summary.csv`, `multiseed/orig_multiseed_summary.csv` |
| 4.4 | Ablation kiến trúc | `c3_ablation_nen/c14_ablation_results.csv` |
| 4.5 | McNemar hai phép cắt | `c3_ablation_nen/c14_ablation_mcnemar.csv` |
| 4.6 | Bỏ Triplet Attention / RES_Block | `c3_ablation_nen/c14_cnn_blocks_removal_mcnemar.csv` |
| 4.7 | Stress test Tiny Transformer | `stress_test/c14_tf_stress_results.csv`, `c14_tf_stress_mcnemar.csv` |
| 4.8 | Ablation từng kỹ thuật | `c3_ablation_nen/c14_tech_results.csv`, `c14_tech_mcnemar.csv` |
| 4.9 | Chia tập hỗ trợ/truy vấn | `cross_dataset/manifests_v2/cross_dataset_split_summary.csv` |
| 4.10 | Trước/sau few-shot (30,96% → 89,75%) | `cross_dataset/manifests_v2/cross_dataset_evaluation_results.csv`, `cross_dataset/ket_qua_*.txt` |
| 4.11 | Độ trễ trên CPU laptop (62 lượt) | `demo_camera/session_20260803_100648.csv` và `_summary.md` |
| 4.12 | Đường cong độ thưa–độ chính xác | `c3_ablation_nen/c14_prune_sweep.csv` |
| 4.13 | So sánh các phương án nén | `c3_ablation_nen/c14_compression_summary.csv` (xem lưu ý 1) |
| 5.1 | ChiliEdgeNet so với Gemini | 20,24 ms: `c2_danh_gia_xai/c14_latency_cpu_vs_gpu.csv`; Gemini: `so_sanh_gemini/full_test_progress__gemini-3.1-flash-lite.jsonl` (xem lưu ý 2) |
| 6.1 | Tổng hợp phiên demo camera | Như Bảng 4.11 |
| Mục 4.1 | p95 độ trễ trên Kaggle (27,35–27,74 ms) | Đo bằng `5_ma_nguon/01_Model_DeXuat/notebooks/Do_do_tre_CPU_p95.ipynb`, chạy trên Kaggle; notebook chưa lưu kèm kết quả chạy |
| 6.2, mục 6.1.2, 7.1 | Cờ ood và uncertain | `thu_ood/ket_qua_ood.csv` (từng ảnh), tạo bởi `thu_ood/do_ood.py` |
| Mục 6.3 | Chấm đoạn diễn giải của Gemini | `danh_gia_dien_giai_gemini/Cham_dien_giai_Gemini.xlsx` |

## Lưu ý khi đối chiếu

1. **Bảng 4.13:** dung lượng, độ thưa, accuracy và F1 khớp với file csv. Riêng cột độ trễ lấy từ một "phiên đo riêng"
   (như chú thích bảng), và không có file nào trên máy khớp với các số này. Ví dụ FP32 trong bài là 21,37 ms / 5,23 ms,
   còn trong csv là 20,76 ms / 5,28 ms. Chỉ có Cắt tỉa 40% trên CPU (20,91 ms) là khớp.
2. **Bảng 5.1:** file jsonl có 374 dòng, vì ảnh `IMG_20260207_164930.jpg` nằm ở cả hai thư mục `leaf_curl` và `yellow_leaf`.
   Bỏ dòng thuộc `leaf_curl` thì ra đúng con số trong bài: Gemini đúng 293/373 = 78,55%, trung vị 2.123 ms.
   File `full_test_summary...json` trong `5_ma_nguon/04_XAI_Gemini` là lần chạy cũ hơn (370 ảnh, 78,38%), không phải nguồn của bảng.
3. Không có bảng nào lấy số liệu từ `results/final/`. Đó là lần chạy cũ, với mô hình còn 671.432 tham số.
4. **Bảng 4.3, baseline:** số liệu của 16 baseline lấy từ file `results_summary.xlsx` trong các thư mục phục dựng `papers/01_MetaEnsemble` … `papers/15_ViT` (InceptionV3 + SVM nằm trong `14_VGG19`; ResNet-50, EfficientNetB0, AlexNet nằm trong `11_...`). Cả 4 cột (accuracy baseline, accuracy augmented, F1 augmented, số tham số) đều khớp với bài. **Riêng RTR_Lite_MobileNet [7] không có file kết quả:** notebook `RTR_Lite_MobileNet_Experiment.ipynb` đã bị xóa output, nên các số 97,32 / 98,12 / 0,9821 / 1.032.568 hiện chỉ còn trong văn bản bài viết.
