"""
Ham dung chung cho cac script IoU/box (tach ra de import khong keo theo side-effect
doc sys.argv cua run_iou_compare.py). Logic giong het run_iou_compare.py.
"""
import math

import numpy as np
import torch
from PIL import Image

from model_def import IMG_SIZE, MEAN, STD, apply_rope2d

HEATMAP_THRESHOLD = 0.5


def load_img(path):
    img = Image.open(path).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    return np.array(img).astype("float32") / 255.0


def to_input(arr, device):
    t = torch.tensor(arr).permute(2, 0, 1).unsqueeze(0)
    mean = torch.tensor(MEAN).view(1, 3, 1, 1)
    std = torch.tensor(STD).view(1, 3, 1, 1)
    return ((t - mean) / std).to(device)


def heatmap_to_box(gray, threshold=HEATMAP_THRESHOLD):
    mask = gray >= threshold
    if not mask.any():
        mask = gray >= gray.max() * 0.8
    ys, xs = np.where(mask)
    return [int(ys.min()), int(xs.min()), int(ys.max()), int(xs.max())]


def box_norm1000_to_pixel(box_2d_norm1000, img_size=IMG_SIZE):
    ymin, xmin, ymax, xmax = box_2d_norm1000
    scale = img_size / 1000.0
    return [ymin * scale, xmin * scale, ymax * scale, xmax * scale]


def _box_area(box):
    y0, x0, y1, x1 = box
    return max(0, y1 - y0) * max(0, x1 - x0)


def _intersection_area(box_a, box_b):
    ay0, ax0, ay1, ax1 = box_a
    by0, bx0, by1, bx1 = box_b
    inter_y0, inter_x0 = max(ay0, by0), max(ax0, bx0)
    inter_y1, inter_x1 = min(ay1, by1), min(ax1, bx1)
    return max(0, inter_y1 - inter_y0) * max(0, inter_x1 - inter_x0)


def iou(box_a, box_b):
    inter = _intersection_area(box_a, box_b)
    union = _box_area(box_a) + _box_area(box_b) - inter
    return inter / union if union > 0 else 0.0


def containment(query_box, reference_box):
    inter = _intersection_area(query_box, reference_box)
    area = _box_area(query_box)
    return inter / area if area > 0 else 0.0


def attention_rollout_heatmap(model, arr, device):
    attn_store = []

    def _hook(module, inp):
        x = inp[0]
        B, N, _ = x.shape
        q = module.q(x).view(B, N, module.nh, module.hd).transpose(1, 2)
        k = module.k(x).view(B, N, module.nkv, module.hd).transpose(1, 2)
        rope = (model.rcy, model.rsy, model.rcx, model.rsx)
        q, k = apply_rope2d(q, *rope), apply_rope2d(k, *rope)
        if module.groups > 1:
            k = k.repeat_interleave(module.groups, dim=1)
        a = ((q @ k.transpose(-2, -1)) * module.scale).softmax(-1)
        attn_store.append(a.mean(1).detach())

    handles = [blk.attn.register_forward_pre_hook(_hook) for blk in model.encoder]
    try:
        with torch.no_grad():
            model(to_input(arr, device))
    finally:
        for h in handles:
            h.remove()

    N = attn_store[0].shape[-1]
    R = torch.eye(N, device=attn_store[0].device)
    for a in attn_store:
        a0 = a[0] + torch.eye(N, device=a.device)
        a0 = a0 / a0.sum(-1, keepdim=True)
        R = a0 @ R
    g = int(math.sqrt(N))
    heat = R.mean(0).reshape(g, g).cpu().numpy()
    heat = (heat - heat.min()) / (heat.max() - heat.min() + 1e-8)
    heat = np.array(Image.fromarray((heat * 255).astype("uint8")).resize(
        (IMG_SIZE, IMG_SIZE), Image.BILINEAR)) / 255.0
    return heat
