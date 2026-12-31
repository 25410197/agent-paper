# -*- coding: utf-8 -*-
"""Phát hiện ảnh ngoài phân phối (OOD) bằng khoảng cách Mahalanobis trên đặc trưng 128 chiều.

ood_stats.npz do tao_ood_stats.py sinh ra: tâm từng lớp và ma trận nghịch đảo hiệp phương sai
tính trên tập train, ngưỡng là bách phân vị 99 của khoảng cách trên tập val.
"""
import os
import numpy as np
import torch

STATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ood_stats.npz')


def predict_with_features(model, x):
    """Chạy model một lần, trả (logits, đặc trưng ngay trước lớp phân loại)."""
    kept = []
    hook = model.fc.register_forward_pre_hook(lambda _m, inp: kept.append(inp[0]))
    try:
        with torch.no_grad():
            logits = model(x)
    finally:
        hook.remove()
    return logits, kept[0]


def fit(features, labels, num_classes, ridge=1e-4):
    """Tâm từng lớp + nghịch đảo hiệp phương sai chung (thêm ridge nhỏ cho ổn định số)."""
    means = np.stack([features[labels == c].mean(0) for c in range(num_classes)])
    cov = np.cov((features - means[labels]).T)
    dim = cov.shape[0]
    precision = np.linalg.pinv(cov + ridge * np.trace(cov) / dim * np.eye(dim))
    return means, precision


def distance(features, means, precision):
    """Bình phương khoảng cách Mahalanobis tới tâm lớp gần nhất."""
    f = np.atleast_2d(features)
    return np.min([np.einsum('ij,jk,ik->i', f - m, precision, f - m) for m in means], axis=0)


class OODDetector:
    def __init__(self, path=STATS):
        s = np.load(path)
        self.means, self.precision, self.threshold = s['means'], s['precision'], float(s['threshold'])

    def score(self, features):
        return float(distance(features, self.means, self.precision)[0])
