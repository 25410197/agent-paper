# -*- coding: utf-8 -*-
"""Explainability helpers — KHỚP với NB2 (C14_2_Eval_XAI):
  1) Attention Rollout (Tiny-LLM Transformer)
  2) Gradient SHAP (Captum)
  3) Occlusion Sensitivity (Captum)
+ mô tả vùng tập trung bằng lời cho từng bản đồ nhiệt.
"""
import io
import math
import base64

import numpy as np
import torch
from PIL import Image
from captum.attr import GradientShap, Occlusion
from pytorch_grad_cam.utils.image import show_cam_on_image

from model import apply_rope2d   # dùng chung RoPE-2D với lúc train

_ROW_NAMES = ['trên', 'giữa', 'dưới']
_COL_NAMES = ['trái', 'giữa', 'phải']


def _normalize(a):
    a = a - a.min()
    d = a.max()
    return a / d if d > 1e-12 else a


def _resize_map(m, h, w):
    """m: (g,g) float[0,1] -> (h,w) float[0,1] bằng nội suy bilinear."""
    im = Image.fromarray((m * 255).astype('uint8')).resize((w, h), Image.BILINEAR)
    return np.array(im).astype('float32') / 255.0


# ---------- 1) Attention Rollout ----------
@torch.no_grad()
def attention_rollout(model, x, img_rgb):
    """Nhân attention qua các khối Transformer (kèm residual) -> heatmap 14x14 -> phóng về ảnh."""
    store = []

    def _hook(module, inp):
        xin = inp[0]
        B, N, _ = xin.shape
        q = module.q(xin).view(B, N, module.nh,  module.hd).transpose(1, 2)
        k = module.k(xin).view(B, N, module.nkv, module.hd).transpose(1, 2)
        rope = (model.rcy, model.rsy, model.rcx, model.rsx)
        q, k = apply_rope2d(q, *rope), apply_rope2d(k, *rope)
        if module.groups > 1:
            k = k.repeat_interleave(module.groups, dim=1)
        a = ((q @ k.transpose(-2, -1)) * module.scale).softmax(-1)   # (B,heads,N,N)
        store.append(a.mean(1).detach())                             # mean over heads

    handles = [blk.attn.register_forward_pre_hook(_hook) for blk in model.encoder]
    try:
        _ = model(x)
    finally:
        for h in handles:
            h.remove()

    N = store[0].shape[-1]
    R = torch.eye(N, device=store[0].device)
    for a in store:
        a0 = a[0] + torch.eye(N, device=a.device)
        a0 = a0 / a0.sum(-1, keepdim=True)
        R = a0 @ R
    g = int(math.sqrt(N))
    heat = _normalize(R.mean(0).reshape(g, g).cpu().numpy())
    heat = _resize_map(heat, img_rgb.shape[0], img_rgb.shape[1])
    overlay = show_cam_on_image(img_rgb, heat, use_rgb=True)
    return overlay, heat


# ---------- 2) Gradient SHAP ----------
def gradient_shap(model, x, target_idx, img_rgb, n_samples=20):
    gs = GradientShap(model)
    baselines = torch.cat([x * 0.0, x * 0.0 + 1.0])   # phân phối baseline (đen + trắng)
    attr = gs.attribute(x, baselines=baselines, target=int(target_idx),
                        n_samples=n_samples, stdevs=0.1)
    h = _normalize(attr.abs().sum(1)[0].detach().cpu().numpy())
    overlay = show_cam_on_image(img_rgb, h, use_rgb=True)
    return overlay, h


# ---------- 3) Occlusion Sensitivity ----------
def occlusion(model, x, target_idx, img_rgb):
    occ = Occlusion(model)
    attr = occ.attribute(x, target=int(target_idx), strides=(3, 16, 16),
                         sliding_window_shapes=(3, 32, 32), baselines=0)
    h = _normalize(attr.abs().sum(1)[0].detach().cpu().numpy())
    overlay = show_cam_on_image(img_rgb, h, use_rgb=True)
    return overlay, h


# ---------- Đồng thuận giữa các phương pháp ----------
def consensus_map(maps, img_rgb):
    """maps: list các heatmap (H,W) float[0,1] từ nhiều phương pháp XAI.
    Trả (overlay, mean_map, agreement_pct).
    agreement = trung bình tương quan Pearson từng cặp bản đồ (0..100),
    càng cao = các phương pháp càng đồng thuận về vùng quan trọng.
    """
    maps = [m for m in maps if m is not None]
    if not maps:
        return None, None, 0.0
    stack = np.stack([_normalize(m).astype('float32') for m in maps], axis=0)
    mean_map = _normalize(stack.mean(0))

    if len(maps) >= 2:
        flats = [m.flatten() for m in stack]
        corrs = []
        for i in range(len(flats)):
            for j in range(i + 1, len(flats)):
                a, b = flats[i], flats[j]
                if a.std() > 1e-8 and b.std() > 1e-8:
                    corrs.append(float(np.corrcoef(a, b)[0, 1]))
        agreement = float(np.clip(np.mean(corrs), 0.0, 1.0) * 100) if corrs else 0.0
    else:
        agreement = 100.0

    overlay = show_cam_on_image(img_rgb, mean_map, use_rgb=True)
    return overlay, mean_map, round(agreement, 1)


# ---------- Tiện ích ----------
def overlay_to_base64(overlay_uint8_hwc):
    buf = io.BytesIO()
    Image.fromarray(overlay_uint8_hwc).save(buf, format='PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def describe_focus_region(cam_map):
    """cam_map: numpy 2D đã chuẩn hoá [0,1]. Trả {'region': str, 'concentration': str}."""
    h, w = cam_map.shape
    total = cam_map.sum()
    if total <= 1e-12:
        return {'region': 'không xác định', 'concentration': 'thấp'}

    ys, xs = np.mgrid[0:h, 0:w]
    cy = float((ys * cam_map).sum() / total)
    cx = float((xs * cam_map).sum() / total)

    row = min(int(cy / h * 3), 2)
    col = min(int(cx / w * 3), 2)
    if row == 1 and col == 1:
        region = 'trung tâm ảnh'
    else:
        region = f'phía {_ROW_NAMES[row]}-{_COL_NAMES[col]} của ảnh'

    # Độ tập trung: tỷ lệ "khối lượng" nằm trong top 10% pixel có giá trị cao nhất.
    flat = cam_map.flatten()
    k = max(1, int(0.1 * flat.size))
    top_mass = np.sort(flat)[-k:].sum()
    ratio = float(top_mass / total)
    concentration = 'cao' if ratio > 0.5 else ('trung bình' if ratio > 0.3 else 'thấp')

    return {'region': region, 'concentration': concentration}
