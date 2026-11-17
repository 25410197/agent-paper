# -*- coding: utf-8 -*-
"""Web demo nhanh bằng Gradio (tuỳ chọn, không cần Next.js).

Chạy:  python app_gradio.py
Mở trình duyệt tại địa chỉ in ra (mặc định http://127.0.0.1:7860)
"""
import os, sys
import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image
import gradio as gr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from model import load_model, CLASS_NAMES, IMG_SIZE, MEAN, STD
from xai import attention_rollout   # XAI khớp NB2

CKPT = os.environ.get('CKPT', os.path.join(ROOT, 'model', 'best_model.pth'))
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

model = load_model(CKPT, num_classes=len(CLASS_NAMES), device=DEVICE)
print(f'Loaded model on {DEVICE} | classes = {CLASS_NAMES}')

_tf = T.Compose([T.Resize((IMG_SIZE, IMG_SIZE)), T.ToTensor(), T.Normalize(MEAN, STD)])


def predict(img: Image.Image):
    img = img.convert('RGB')
    x = _tf(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        probs = torch.softmax(model(x), 1)[0].cpu().numpy()
    result = {CLASS_NAMES[i]: float(probs[i]) for i in range(len(CLASS_NAMES))}
    rgb = np.array(img.resize((IMG_SIZE, IMG_SIZE))).astype('float32') / 255.0
    overlay, _ = attention_rollout(model, x, rgb)
    return result, overlay


demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type='pil', label='Ảnh lá cây'),
    outputs=[gr.Label(num_top_classes=5, label='Kết quả chẩn đoán'),
             gr.Image(label='Attention Rollout (vùng model chú ý)')],
    title='ChiliEdgeNet — Chẩn đoán bệnh lá cây',
    description='Tải lên ảnh lá cây để dự đoán loại bệnh. Model ~0.67M tham số.',
    allow_flagging='never',
)

if __name__ == '__main__':
    demo.launch(share=False)
