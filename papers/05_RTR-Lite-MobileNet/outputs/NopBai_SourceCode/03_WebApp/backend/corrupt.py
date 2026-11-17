# -*- coding: utf-8 -*-
"""Sinh nhiễu áp lên ảnh (Robustness demo) — cùng kiểu với NB2 (blur / tối / ISO noise)."""
import numpy as np
from PIL import Image, ImageFilter


def apply_corruption(img: Image.Image, blur: float = 0.0, dark: float = 1.0, noise: float = 0.0,
                     seed: int = 42) -> Image.Image:
    """img: PIL RGB. Trả PIL RGB đã áp nhiễu (áp SAU resize, giống test-time của NB2).

    - blur:  bán kính Gaussian blur (0 = không).
    - dark:  hệ số độ sáng (1.0 = giữ nguyên, <1 = tối đi, ví dụ 0.4).
    - noise: độ lệch chuẩn nhiễu Gaussian trên thang [0,1] (0 = không).
    """
    out = img
    if blur and blur > 0:
        out = out.filter(ImageFilter.GaussianBlur(radius=float(blur)))
    arr = np.asarray(out).astype('float32') / 255.0
    if dark and dark != 1.0:
        arr = arr * float(dark)
    if noise and noise > 0:
        rng = np.random.default_rng(seed)
        arr = arr + rng.normal(0.0, float(noise), arr.shape)
    arr = np.clip(arr, 0.0, 1.0)
    return Image.fromarray((arr * 255).astype('uint8'))


def has_corruption(blur: float, dark: float, noise: float) -> bool:
    return bool((blur and blur > 0) or (dark and dark != 1.0) or (noise and noise > 0))
