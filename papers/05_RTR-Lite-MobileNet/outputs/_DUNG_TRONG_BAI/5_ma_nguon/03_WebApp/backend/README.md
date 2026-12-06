# backend/ — FastAPI API

Phục vụ model ở folder `../model/` qua REST API cho frontend gọi.

## Cài & chạy
```bash
cd backend
pip install -r requirements.txt          # cài cả deps của model (../model/requirements.txt)
cp .env.example .env                     # điền GEMINI_API_KEY thật (xem mục LLM bên dưới)
uvicorn server:app --reload --port 8000
```
- Docs (test thử): http://localhost:8000/docs
- Đảm bảo đã đặt checkpoint tại `../model/best_model.pth` (tải từ Kaggle).
  Hoặc trỏ đường dẫn khác: `CKPT=/path/to/weights.pth uvicorn server:app --port 8000`

## LLM giải thích kết quả (Gemini)
- Tạo API key tại Google AI Studio, đặt vào `backend/.env` (file này bị gitignore, không commit):
  ```
  GEMINI_API_KEY=xxxx
  GEMINI_MODEL=gemini-3.1-flash-lite
  ```
- Nếu thiếu key: `/predict` vẫn chạy bình thường, chỉ trả `explanation: null` và `/health` báo `gemini: false`.

## Endpoints
| Method | Path | Mô tả |
|---|---|---|
| GET | `/health` | trạng thái + danh sách lớp + danh sách `xai` + cờ `gemini` |
| POST | `/predict` | form-data field `file` (ảnh); query `?rollout=true\|false&shap=true\|false&occ=true\|false&explain=true\|false` |

`/predict` trả JSON (XAI khớp NB2: Attention Rollout + Gradient SHAP + Occlusion):
```json
{
  "top": "leaf_spot",
  "confidence": 0.9812,
  "probs": { "anthracnose": 0.01, "...": 0.0, "yellow_leaf": 0.0 },
  "ranking": [ {"label":"leaf_spot","prob":0.98}, ... ],
  "rollout": "data:image/png;base64,...",
  "shap": "data:image/png;base64,...",
  "occ": "data:image/png;base64,...",
  "xai_rollout": { "region": "trung tâm ảnh", "concentration": "cao" },
  "xai_shap": { "region": "phía trên-trái của ảnh", "concentration": "trung bình" },
  "xai_occ": { "region": "trung tâm ảnh", "concentration": "cao" },
  "explanation": "Bệnh leaf_spot là ..."
}
```

## File
- `server.py` — API chính.
- `xai.py` — Attention Rollout + Gradient SHAP + Occlusion (Captum) + mô tả vùng tập trung bằng lời — khớp NB2.
- `llm_explain.py` — gọi Gemini API để sinh đoạn giải thích tự nhiên.
- `app_gradio.py` — demo Gradio all-in-one (tuỳ chọn, không cần frontend).
- `requirements.txt` — deps backend (+ include deps model).

## CORS
Đang để `allow_origins=['*']`. Khi deploy production, sửa trong `server.py` thành domain
frontend thật, ví dụ `['https://your-frontend.vercel.app']`.
