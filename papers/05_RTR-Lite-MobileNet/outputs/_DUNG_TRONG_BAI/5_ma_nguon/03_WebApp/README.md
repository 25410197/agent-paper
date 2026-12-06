# Web demo chẩn đoán bệnh lá ớt — ChiliEdgeNet

**Tính năng demo:**
- 🔬 Chẩn đoán 5 lớp bệnh + **model card** (params / accuracy / latency đo trực tiếp).
- 🎯 **XAI khớp NB2**: Attention Rollout · Gradient SHAP · Occlusion + **bản đồ đồng thuận** (% đồng thuận giữa 3 phương pháp) + slider độ đậm.
- 📊 Gauge độ tin cậy + cảnh báo "model phân vân" / "ảnh có thể không phải lá ớt" (OOD).
- 🛡️ **Robustness demo**: kéo thanh mờ/tối/nhiễu → xem model có giữ đúng chẩn đoán.
- 🤖 **LLM (Gemini)**: đoạn diễn giải kết quả + **chat hỏi-đáp** follow-up (cách phòng trị, nguyên nhân...).
- 🖼️ **Thư viện ảnh mẫu** bấm-là-chạy (đặt ảnh vào `frontend/public/samples/`).

Tách 3 thành phần độc lập:

```
webapp/
├── model/      ← Kiến trúc model + checkpoint (Python)
├── backend/    ← FastAPI API (import model, phục vụ /predict)
├── frontend/   ← Next.js (giao diện web, gọi backend)
└── mobile/     ← React Native + Expo (app di động, cùng chức năng frontend)
```

## Luồng hoạt động
```
Frontend (Next.js :3000) ──POST /predict (ảnh)──► Backend (FastAPI :8000) ──► model/ (ChiliEdgeNet)
                          ◄──────── JSON ─────────
```

## 🐳 Chạy bằng Docker (nhanh nhất)
1. Checkpoint `model/best_model.pth` (đã đặt sẵn = `c14_s2.pth`). **Phải có file này TRƯỚC khi build** (nó được COPY vào image).
1b. Tạo `backend/.env` từ `backend/.env.example`, điền `GEMINI_API_KEY` (xem `backend/README.md`). File này bắt buộc phải tồn tại (có thể để trống key) vì `docker-compose.yml` tham chiếu tới nó.
2. Tại thư mục `webapp/`:
```bash
docker compose up --build
```
3. Mở **http://localhost:3000** (frontend) — backend chạy ở http://localhost:8000.

- Dừng: `docker compose down`
- Lần sau (không đổi code): `docker compose up` (không cần `--build`).
- Đổi checkpoint: thay file `model/best_model.pth` rồi build lại: `docker compose up --build`.
  (Checkpoint được bake vào image — hợp cả khi deploy HF Spaces/Cloud Run vì các nơi đó không có volume.)
- Backend dùng **torch CPU** (đủ vì model nhẹ); không cần GPU.

> Nếu deploy lên domain thật: sửa `NEXT_PUBLIC_API_URL` (trong `docker-compose.yml`, mục frontend > args) thành URL backend công khai, rồi build lại frontend.

---

## Chạy thủ công (không Docker) — 3 bước
1) **Đặt checkpoint:** checkpoint C14 `c14_s2.pth` đã được đặt sẵn tại `model/best_model.pth` (bản tiny cũ backup `.bak`).

2) **Backend:**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # điền GEMINI_API_KEY
uvicorn server:app --reload --port 8000
```

3) **Frontend:**
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```
→ Mở http://localhost:3000

## 📱 App di động (React Native + Expo)
Thư mục `mobile/` là app điện thoại làm **đúng chức năng frontend** (chọn/chụp ảnh →
`/predict` → hiển thị XAI + ranking). Chạy nhanh:
```bash
cd mobile && cp .env.example .env   # sửa EXPO_PUBLIC_API_URL = http://<IP-LAN>:8000
npm install && npx expo start       # quét QR bằng app Expo Go trên phone
```
> ⚠️ Phone không hiểu `localhost` — phải dùng IP LAN của máy chạy backend, và backend
> phải bind `--host 0.0.0.0`. Chi tiết: `mobile/README.md`.
> Lưu ý: `mobile` không còn nằm trong `docker-compose.yml` (không cần thiết cho demo web) — chạy thủ công bằng `npx expo start` như trên.

## Tài liệu chi tiết
- `model/README.md` — kiến trúc + lưu ý CLASS_NAMES/cấu hình.
- `backend/README.md` — endpoints API + CORS + deploy.
- `frontend/README.md` — cấu hình + deploy Vercel.
- `mobile/README.md` — chạy Expo Go / Docker, đóng gói APK/IPA, lưu ý API_URL.

## Demo nhanh không cần frontend
`cd backend && python app_gradio.py` → mở http://127.0.0.1:7860
