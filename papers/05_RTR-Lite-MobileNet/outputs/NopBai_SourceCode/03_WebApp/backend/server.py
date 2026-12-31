# -*- coding: utf-8 -*-
"""Backend API (FastAPI) cho ChiliEdgeNet — gọi từ Next.js frontend.

Chạy:  uvicorn server:app --reload --port 8000   (đứng trong thư mục backend/)
Docs:  http://localhost:8000/docs

Tính năng: chẩn đoán + XAI khớp NB2 (Attention Rollout + Gradient SHAP + Occlusion)
+ bản đồ đồng thuận, độ tin cậy/OOD, nhiễu (robustness), model card, LLM giải thích + chat.
"""
import os, io, sys, time
import numpy as np
import torch
import torchvision.transforms as T
from dotenv import load_dotenv
from PIL import Image
from pydantic import BaseModel
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

# Cho phép import package 'model' ở thư mục cha (webapp/)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model import load_model, CLASS_NAMES, IMG_SIZE, MEAN, STD
from model.ood import OODDetector, predict_with_features
from xai import (
    attention_rollout, gradient_shap, occlusion, consensus_map,
    overlay_to_base64, describe_focus_region,
)
from corrupt import apply_corruption, has_corruption
from llm_explain import explain as llm_explain, chat as llm_chat, GEMINI_API_KEY

CKPT   = os.environ.get('CKPT', os.path.join(ROOT, 'model', 'best_model.pth'))
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

# Accuracy test (clean, Scenario 2) — lấy từ run chính thức của notebook C14.
TEST_ACCURACY = 0.9893

model = load_model(CKPT, num_classes=len(CLASS_NAMES), device=DEVICE)
ood_detector = OODDetector()   # thống kê gắn với best_model.pth; đổi checkpoint thì chạy lại model/tao_ood_stats.py
print(f'[API] model loaded on {DEVICE} | ckpt={CKPT} | classes={CLASS_NAMES}')

_tf = T.Compose([T.Resize((IMG_SIZE, IMG_SIZE)), T.ToTensor(), T.Normalize(MEAN, STD)])

XAI_LABELS = {
    'rollout': 'Attention Rollout',
    'shap':    'Gradient SHAP',
    'occ':     'Occlusion Sensitivity',
}


def _measure_latency(runs=20):
    x = torch.randn(1, 3, IMG_SIZE, IMG_SIZE, device=DEVICE)
    with torch.no_grad():
        for _ in range(5):
            model(x)
        if DEVICE == 'cuda':
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        for _ in range(runs):
            model(x)
        if DEVICE == 'cuda':
            torch.cuda.synchronize()
    return round((time.perf_counter() - t0) / runs * 1000, 2)


MODEL_INFO = {
    'name': 'ChiliEdgeNet',
    'arch': 'MobileNetV2 (cut=14) + Tiny-LLM Transformer (RoPE-2D · GQA · RMSNorm)',
    'params': int(sum(p.numel() for p in model.parameters())),
    'size_mb': round(os.path.getsize(CKPT) / 1e6, 2),
    'classes': CLASS_NAMES,
    'num_classes': len(CLASS_NAMES),
    'img_size': IMG_SIZE,
    'test_accuracy': TEST_ACCURACY,
    'device': DEVICE,
    'latency_ms': _measure_latency(),
    'xai': list(XAI_LABELS.values()),
    'gemini': bool(GEMINI_API_KEY),
}
print(f"[API] model card: {MODEL_INFO['params']:,} params | {MODEL_INFO['latency_ms']} ms | {DEVICE}")

app = FastAPI(title='ChiliEdgeNet API', version='3.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/health')
def health():
    return {'status': 'ok', 'device': DEVICE, 'classes': CLASS_NAMES,
            'xai': list(XAI_LABELS.values()), 'gemini': bool(GEMINI_API_KEY)}


@app.get('/info')
def info():
    """Model card cho frontend hiển thị."""
    return MODEL_INFO


@app.post('/predict')
async def predict(file: UploadFile = File(...),
                  rollout: bool = True, shap: bool = True, occ: bool = True,
                  explain: bool = True,
                  blur: float = 0.0, dark: float = 1.0, noise: float = 0.0):
    """Nhận 1 ảnh -> JSON chẩn đoán + XAI (khớp NB2) + đồng thuận + độ tin cậy.

    Tham số nhiễu (Robustness demo): blur (bán kính), dark (hệ số sáng), noise (std).
    Tắt XAI (rollout/shap/occ=false) để chạy nhanh khi kéo thanh nhiễu.
    """
    raw = await file.read()
    try:
        img = Image.open(io.BytesIO(raw)).convert('RGB').resize((IMG_SIZE, IMG_SIZE))
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        # Tệp không phải ảnh, ảnh hỏng hoặc bị cắt cụt -> lỗi của đầu vào, không phải của server.
        raise HTTPException(
            status_code=400,
            detail='Không đọc được ảnh. Tệp có thể bị hỏng hoặc không phải tệp ảnh, hãy chọn ảnh khác.')
    if has_corruption(blur, dark, noise):
        img = apply_corruption(img, blur, dark, noise)
    x = _tf(img).unsqueeze(0).to(DEVICE)
    rgb = np.array(img).astype('float32') / 255.0

    t0 = time.perf_counter()
    logits, feats = predict_with_features(model, x)
    probs = torch.softmax(logits, 1)[0].cpu().numpy()
    infer_ms = round((time.perf_counter() - t0) * 1000, 2)   # suy luận thật trên đúng ảnh vừa gửi lên
    ood_score = ood_detector.score(feats.cpu().numpy().astype('float64'))
    order = probs.argsort()[::-1]
    top_idx = int(order[0])
    top_p = float(probs[top_idx])
    margin = float(top_p - probs[int(order[1])]) if len(order) > 1 else 1.0

    resp = {
        'top': CLASS_NAMES[top_idx],
        'confidence': round(top_p, 4),
        'margin': round(margin, 4),
        'uncertain': bool(margin < 0.15 or top_p < 0.6),   # model còn phân vân
        'ood': bool(ood_score > ood_detector.threshold),    # đặc trưng nằm xa cả 5 lớp đã học
        'ood_score': round(ood_score, 1),
        'ood_threshold': round(ood_detector.threshold, 1),
        'probs': {CLASS_NAMES[i]: round(float(probs[i]), 4) for i in range(len(CLASS_NAMES))},
        'ranking': [{'label': CLASS_NAMES[int(i)], 'prob': round(float(probs[int(i)]), 4)} for i in order],
        'input_shown': overlay_to_base64(np.array(img)),    # ảnh model thực sự thấy
        'infer_ms': infer_ms,                                # độ trễ suy luận của đúng lượt gọi này
    }

    maps = []
    xai_regions = {}
    if rollout:
        ov, cam = attention_rollout(model, x, rgb)
        resp['rollout'] = overlay_to_base64(ov)
        resp['xai_rollout'] = describe_focus_region(cam)
        xai_regions[XAI_LABELS['rollout']] = resp['xai_rollout']
        maps.append(cam)
    if shap:
        ov, cam = gradient_shap(model, x, top_idx, rgb)
        resp['shap'] = overlay_to_base64(ov)
        resp['xai_shap'] = describe_focus_region(cam)
        xai_regions[XAI_LABELS['shap']] = resp['xai_shap']
        maps.append(cam)
    if occ:
        ov, cam = occlusion(model, x, top_idx, rgb)
        resp['occ'] = overlay_to_base64(ov)
        resp['xai_occ'] = describe_focus_region(cam)
        xai_regions[XAI_LABELS['occ']] = resp['xai_occ']
        maps.append(cam)

    if len(maps) >= 2:
        ov, mean_map, agree = consensus_map(maps, rgb)
        resp['consensus'] = overlay_to_base64(ov)
        resp['xai_consensus'] = describe_focus_region(mean_map)
        resp['agreement'] = agree   # % đồng thuận giữa các phương pháp

    resp['explanation'] = None
    if explain:
        resp['explanation'] = await llm_explain(
            resp['top'], resp['confidence'], resp['ranking'], xai_regions)

    return resp


class ChatBody(BaseModel):
    question: str
    context: dict | None = None
    history: list | None = None


@app.post('/chat')
async def chat(body: ChatBody):
    """Hỏi-đáp follow-up với LLM, kèm ngữ cảnh chẩn đoán (top/ranking/xai_regions)."""
    ans = await llm_chat(body.question, body.context or {}, body.history or [])
    return {'answer': ans, 'gemini': bool(GEMINI_API_KEY)}


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
