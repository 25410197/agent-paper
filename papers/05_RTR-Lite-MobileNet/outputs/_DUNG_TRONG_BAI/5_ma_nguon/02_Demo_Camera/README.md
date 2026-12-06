# edge_demo — Realtime webcam demo cho ChiliEdgeNet

Bù cho mục Hạn chế/Hướng phát triển của paper ("chưa đo trên thiết bị biên vật lý"):
demo camera laptop chạy trực tiếp model đã train (`outputs/webapp/model/best_model.pth`
= `c14_s2.pth`, ChiliEdgeNet đề xuất, augmented, 99,20%, 671.173 tham số), đưa ảnh lá
bệnh (qua điện thoại hoặc lá thật) vào khung ROI giữa camera rồi bấm SPACE để nhận
kết quả nhận diện + độ tin cậy, kèm đo latency và tỉ lệ dự đoán đúng trong điều kiện
thực tế.

Cấu trúc vòng lặp webcam + cách đo FPS/vẽ overlay follow theo code demo tham khảo
của Thầy (`outputs/notebooks/import cv2.docx` — nhận diện lá sầu riêng bằng
EfficientNet/TFLite): mở webcam bằng `cv2.CAP_DSHOW` (backend DirectShow, ổn định
hơn trên Windows) và chỉ đưa vùng **bounding-box ở giữa khung hình** (~1/3 kích
thước) vào model thay vì cả khung hình — giúp biết chính xác cần đưa lá vào đâu và
giảm nhiễu nền. Khác biệt so với code Thầy: model + tiền xử lý dùng đúng PyTorch/
ChiliEdgeNet (không phải TFLite/EfficientNet), và có thêm gán ground-truth + log +
summary để lấy số liệu đưa vào paper.

## Cài đặt (venv riêng)

Môi trường ảo `.venv/` đã được tạo sẵn trong thư mục này với đúng các package cần
thiết (`requirements.txt`: opencv-python, torch/torchvision CPU, Pillow, scikit-learn,
matplotlib — bản ghim đúng version đã test chạy được). Nếu cần tạo lại từ đầu:

```bash
cd papers/05_RTR-Lite-MobileNet/outputs/edge_demo
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt   # Windows (PowerShell/cmd)
# hoặc: source .venv/Scripts/activate && pip install -r requirements.txt (git bash)
```

## Cách chạy

Kích hoạt venv rồi chạy script (không cần `pip install` gì thêm nếu `.venv/` đã có sẵn):

```powershell
cd papers/05_RTR-Lite-MobileNet/outputs/edge_demo
.venv\Scripts\activate
python realtime_webcam_demo.py
```

Tham số tuỳ chọn:

| Flag | Mặc định | Ý nghĩa |
|---|---|---|
| `--camera N` | 0 | Chỉ số camera (`cv2.VideoCapture(N)`) — đổi nếu máy có nhiều camera |
| `--width` / `--height` | mặc định driver | Ép độ phân giải capture |
| `--no-mirror` | tắt | Bỏ lật gương ngang (mặc định lật, giống chế độ selfie) |

## Phím tắt khi cửa sổ video đang mở

Model **không tự động nhận diện liên tục** — video chỉ hiển thị bình thường (không có
số nào "nhảy" do rung tay/đổi ánh sáng giữa các frame). Model **chỉ tính đúng 1 lần**
khi bạn chủ động bấm `SPACE`, và kết quả đó đứng yên trên màn hình cho tới lần bấm
tiếp theo.

| Phím | Tác dụng |
|---|---|
| `1`–`5` | Gán nhãn ground-truth đang test theo đúng thứ tự lớp: `1=anthracnose 2=healthy 3=leaf_curl 4=leaf_spot 5=yellow_leaf` (legend luôn hiện ở đáy màn hình) |
| `0` | Bỏ gán nhãn |
| **`SPACE`** | **CHỤP + ĐO 1 LẦN** — chạy model trên đúng frame hiện tại, hiện kết quả, và ghi 1 dòng vào CSV kèm ground-truth hiện tại (nếu đã gán). Có flash "ĐÃ ĐO #n: ..." hiện ~1.5s để xác nhận. |
| `s` | Lưu snapshot — **chỉ vùng ROI + nhãn kết quả**, không lưu cả khung hình nên không dính người/nền phía sau — vào `logs/snapshots/`, dùng làm hình minh hoạ demo trong paper |
| `q` | Thoát, tự in + lưu summary |

**Quy trình gợi ý:**
1. Bấm phím số `1`–`5` tương ứng đúng lớp bệnh của ảnh đang test (gán ground-truth).
2. Chỉnh vị trí ảnh lá vào khung ROI giữa màn hình — vì model chưa tính gì cả nên
   không có gì để lo về việc "chỉnh tay làm số nhảy".
3. Bấm `SPACE` — model chạy đúng 1 lần trên frame lúc đó, hiện kết quả, ghi 1 dòng
   vào CSV kèm timestamp/latency/confidence/gt.
4. Lặp lại cho ảnh/lớp tiếp theo. Bấm `q` khi xong — script tự tính accuracy thực
   tế + confusion matrix trên đúng số lần đã `SPACE`.

## Output sinh ra (`logs/`)

- `session_<timestamp>.csv` — 1 dòng/lần bấm `SPACE`: `timestamp, frame_idx,
  predicted_class, confidence, latency_ms, ground_truth, correct`.
- `session_<timestamp>_summary.md` — tổng số lần đo, latency (mean/median/p95/min/max,
  ms), confidence trung bình, và nếu có lần đo đã gán nhãn: **tỉ lệ dự đoán đúng trong
  điều kiện thực tế** + `classification_report` (sklearn) per class.
- `session_<timestamp>_confusion_matrix.png` (dpi=300) — chỉ sinh khi có ≥1 lần đo đã
  gán nhãn.
- `snapshots/` — ảnh đã lưu bằng phím `s`.

## Lưu ý khi trích số liệu vào paper

Latency đo ở đây là **CPU laptop, end-to-end** (PIL convert + `torchvision.transforms`
+ forward), **khác** với con số 19,28 ms/ảnh trong paper (inference-only, batch 1,
CPU máy ảo Kaggle Intel Xeon 4 lõi — mục 4.1). Khi đưa vào paper cần ghi rõ đây là số
đo trên phần cứng và điều kiện khác (thêm overhead capture/preprocess của webcam),
không gộp chung với benchmark latency chính — đúng tinh thần mục Hạn chế đã nêu
("Phần cứng ... không phải phần cứng biên"): đây vẫn không phải thiết bị biên vật lý
thật, chỉ là một proxy thực nghiệm gần điều kiện triển khai hơn benchmark inference-only.

## Kiến trúc / checkpoint dùng lại

Không định nghĩa lại model — import trực tiếp `outputs/webapp/model/` (đã dùng chung
cho backend FastAPI của webapp):

```python
sys.path.insert(0, "<...>/outputs/webapp")
from model import load_model, CLASS_NAMES, IMG_SIZE, MEAN, STD
```

Nếu sau này đổi checkpoint đề xuất (retrain, đổi kiến trúc), chỉ cần cập nhật
`outputs/webapp/model/best_model.pth` — script này tự dùng đúng file đó, không cần sửa gì thêm.
