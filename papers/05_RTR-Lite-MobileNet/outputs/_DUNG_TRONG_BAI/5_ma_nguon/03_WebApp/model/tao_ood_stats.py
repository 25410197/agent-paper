# -*- coding: utf-8 -*-
"""Sinh ood_stats.npz từ tập train và val (không dùng tập test).

Chạy trong thư mục 03_WebApp:  python -m model.tao_ood_stats <thư mục có train/ và val/>
"""
import os, sys
import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image
from . import load_model, CLASS_NAMES, IMG_SIZE, MEAN, STD
from .ood import STATS, predict_with_features, fit, distance

tf = T.Compose([T.ToTensor(), T.Normalize(MEAN, STD)])


def extract(model, folder):
    feats, labels = [], []
    for c, name in enumerate(CLASS_NAMES):
        files = [os.path.join(folder, name, f) for f in sorted(os.listdir(os.path.join(folder, name)))]
        for i in range(0, len(files), 32):
            x = torch.stack([tf(Image.open(f).convert('RGB').resize((IMG_SIZE, IMG_SIZE))) for f in files[i:i + 32]])
            feats.append(predict_with_features(model, x)[1].numpy())
        labels += [c] * len(files)
    return np.concatenate(feats).astype('float64'), np.array(labels)


if __name__ == '__main__':
    data = sys.argv[1]
    model = load_model(os.path.join(os.path.dirname(STATS), 'best_model.pth'))
    f_train, y_train = extract(model, os.path.join(data, 'train'))
    f_val, _ = extract(model, os.path.join(data, 'val'))
    means, precision = fit(f_train, y_train, len(CLASS_NAMES))
    threshold = np.percentile(distance(f_val, means, precision), 99)
    np.savez(STATS, means=means, precision=precision, threshold=threshold)
    print(f'train={len(f_train)} val={len(f_val)} threshold={threshold:.2f} -> {STATS}')
