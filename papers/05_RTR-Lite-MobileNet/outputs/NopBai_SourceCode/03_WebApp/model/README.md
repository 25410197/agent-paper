# model/ — Kiến trúc ChiliEdgeNet + checkpoint

- `model.py` — định nghĩa kiến trúc (phải khớp y hệt lúc train NB1 C14) + hàm `load_model()`.
- `__init__.py` — export `load_model`, `ChiliEdgeNet`, `apply_rope2d`, `CLASS_NAMES`, `IMG_SIZE`, `MEAN`, `STD`.
- `best_model.pth` — **checkpoint C14** (`c14_s2.pth` — model đề xuất Scenario 2) đặt vào đây.

- `ood.py` — phát hiện ảnh ngoài phân phối (OOD) bằng khoảng cách Mahalanobis trên đặc trưng 128 chiều.
- `ood_stats.npz` — tâm lớp, ma trận nghịch đảo hiệp phương sai (tập train) và ngưỡng (bách phân vị 99 trên tập val).
- `tao_ood_stats.py` — sinh lại `ood_stats.npz`; bắt buộc chạy lại khi đổi checkpoint: `python -m model.tao_ood_stats <thư mục có train/ và val/>`.

## Lưu ý
- `CLASS_NAMES` phải đúng thứ tự lúc train (kiểm tra `print(class_names)` trên Kaggle):
  `['anthracnose','healthy','leaf_curl','leaf_spot','yellow_leaf']`.
- Cấu hình (embed_dim=128, depth=1, **BACKBONE_CUT=14**) phải khớp checkpoint.
- ChiliEdgeNet đã bỏ TripletAttention/RES_Block (ablation p=1.0) — checkpoint C14 không chứa các key đó.

Backend import package này: `from model import load_model, CLASS_NAMES, ...`
