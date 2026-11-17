# frontend/ — Next.js (App Router)

Giao diện upload/kéo-thả ảnh lá → gọi backend → hiện kết quả (Grad-CAM + Integrated
Gradients + chart xếp hạng bằng recharts + giải thích bằng AI). Styling: TailwindCSS v4.

## Cài & chạy
```bash
cd frontend
npm install
cp .env.local.example .env.local     # chỉnh URL backend nếu cần
npm run dev
```
Mở http://localhost:3000 (backend phải đang chạy ở http://localhost:8000).

## Cấu hình
- `NEXT_PUBLIC_API_URL` trong `.env.local` = địa chỉ backend.
  - Local: `http://localhost:8000`
  - Production: URL backend đã deploy (vd Render/Railway/HF Spaces).

## File chính
- `app/page.tsx` — UI + gọi API `/predict`.
- `app/layout.tsx` — layout gốc.

## Deploy
- Deploy frontend lên **Vercel** (chuẩn cho Next.js): import repo, đặt biến môi trường
  `NEXT_PUBLIC_API_URL` trỏ tới backend production.
