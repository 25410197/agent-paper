"""
Tinh lai model_pred + box Attention Rollout tren checkpoint ChiliEdgeNet cuoi cung
(outputs/model/c14_s2.pth, 671,173 params, cut=14) cho 373 anh test - KHONG goi lai API
Gemini (tai dung gemini_box/gemini_pred/gemini_reason da co san trong progress jsonl,
vi cac truong do khong phu thuoc model cua minh).

Ghi de full_test_progress__<model>.jsonl: cap nhat model_pred, attn_rollout_box,
iou_attn_rollout, cont_attn_rollout; XOA cac truong Grad-CAM (khong con trong pipeline XAI
chinh thuc - NB2 chi con Attention Rollout + Gradient SHAP + Occlusion).

Run: python recompute_rollout.py
Sau do: python analyze_full.py   (xuat lai CSV/summary/bieu do)
"""
import json
import os

import torch

import gemini_bbox as provider
from model_def import CLASS_NAMES, load_model
from xai_boxutils import (attention_rollout_heatmap, containment, heatmap_to_box, iou,
                          load_img, to_input)

HERE = os.path.dirname(__file__)
CHECKPOINT = os.path.join(HERE, "..", "..", "model", "c14_s2.pth")
MODEL_TAG = provider.MODEL_NAME.replace("/", "_")
PROGRESS_JSONL = os.path.join(HERE, f"full_test_progress__{MODEL_TAG}.jsonl")
DEVICE = torch.device("cpu")


@torch.no_grad()
def model_predict(model, arr):
    out = model(to_input(arr, DEVICE))
    return CLASS_NAMES[out.argmax(1).item()]


def main():
    print(f"Loading checkpoint {CHECKPOINT} ...")
    model = load_model(CHECKPOINT, device=DEVICE)

    all_recs = []
    with open(PROGRESS_JSONL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                all_recs.append(json.loads(line))
    print(f"Loaded {len(all_recs)} records (tai dung gemini_box/gemini_pred, khong goi lai API)")

    recs, missing = [], []
    for r in all_recs:
        (recs if os.path.exists(r["image"]) else missing).append(r)
    if missing:
        print(f"CANH BAO: {len(missing)} anh khong con ton tai dung vi tri cu trong dataset "
              f"(co the da bi xoa/di chuyen) -> BO QUA khoi lan tinh lai nay:")
        for r in missing:
            print(f"  [{r['true_class']}] {r['image']}")

    for i, r in enumerate(recs, 1):
        arr = load_img(r["image"])
        r["model_pred"] = model_predict(model, arr)
        rollout_gray = attention_rollout_heatmap(model, arr, DEVICE)
        rollout_box = heatmap_to_box(rollout_gray)
        r["attn_rollout_box"] = rollout_box
        r.pop("gradcam_box", None)
        r.pop("iou_gradcam", None)
        r.pop("cont_gradcam", None)
        if r.get("gemini_error") is None and r.get("gemini_box"):
            r["iou_attn_rollout"] = iou(rollout_box, r["gemini_box"])
            r["cont_attn_rollout"] = containment(r["gemini_box"], rollout_box)
        if i % 50 == 0 or i == len(recs):
            print(f"  [{i}/{len(recs)}] {r['true_class']} model={r['model_pred']}")

    with open(PROGRESS_JSONL, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nUpdated {PROGRESS_JSONL} -> {len(recs)} records "
          f"(ChiliEdgeNet 671,173 params, Grad-CAM removed)")
    print("Chay tiep: python analyze_full.py")


if __name__ == "__main__":
    main()
