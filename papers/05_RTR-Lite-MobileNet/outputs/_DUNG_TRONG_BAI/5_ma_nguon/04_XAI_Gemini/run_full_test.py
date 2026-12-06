"""
Quet TOAN BO anh test bang Gemini, 1 lan goi API / anh lay DONG THOI:
  - bounding-box vung benh   -> so IoU/Containment voi Attention Rollout (Y2)
  - predicted_class          -> accuracy phan loai vs model de xuat (Y3)
  - reason (cau dien giai)   -> danh gia "kha nang dien giai/suy luan" cua LLM (Y3)
  - latency_ms               -> do tre thuc te (Y3)

Rate limit free-tier (tai khoan hien tai): 15 RPM, 250K TPM, 500 RPD.
=> spacing MIN_INTERVAL_S=5s (12 req/phut < 15) + gemini_bbox tu retry khi gap 429.
   373 anh < 500/ngay nen vua du 1 ngay; thoi gian ~373*5s + latency ~ 40-45 phut.

RESUME: moi anh xong ghi 1 dong JSONL (progress). Chay lai se bo qua anh da co ket qua
thanh cong -> co the dung/chay tiep bat ky luc nao, khong mat tien do, khong goi lai API thua.

Attention Rollout tinh CUC BO (khong ton API, khong con Grad-CAM - da bo khoi pipeline XAI
chinh thuc, chi con Attention Rollout/Gradient SHAP/Occlusion). Sau khi quet xong chay
analyze_full.py de tong hop bang/bieu do (tach rieng de khong phai goi lai API).

Neu chi doi model (khong them anh moi), dung recompute_rollout.py de tinh lai cuc bo
tren checkpoint moi ma KHONG goi lai API Gemini.

Run: python run_full_test.py [--limit N]   (--limit N chi de smoke-test vai anh dau moi lop)
"""
import argparse
import json
import os
import time

import torch

import gemini_bbox as provider
from model_def import CLASS_NAMES, load_model
from xai_boxutils import (attention_rollout_heatmap, box_norm1000_to_pixel,
                          containment, heatmap_to_box, iou, load_img, to_input)

HERE = os.path.dirname(__file__)
DATASET_TEST_DIR = "E:/UIT/luan-van/ot/dataset_smartcrop_plit_300/test"
CHECKPOINT = os.path.join(HERE, "..", "..", "model", "c14_s2.pth")
MODEL_TAG = provider.MODEL_NAME.replace("/", "_")
PROGRESS_JSONL = os.path.join(HERE, f"full_test_progress__{MODEL_TAG}.jsonl")
MIN_INTERVAL_S = 5.0  # 12 req/phut < gioi han 15 RPM
DEVICE = torch.device("cpu")


def all_test_images():
    samples = []
    for cname in CLASS_NAMES:
        cdir = os.path.join(DATASET_TEST_DIR, cname)
        files = sorted(f for f in os.listdir(cdir) if f.lower().endswith((".jpg", ".jpeg", ".png")))
        for f in files:
            samples.append((os.path.join(cdir, f), cname))
    return samples


def load_done():
    """Doc JSONL -> set duong dan anh da co ket qua Gemini thanh cong (bo qua khi chay lai)."""
    done = set()
    if os.path.exists(PROGRESS_JSONL):
        with open(PROGRESS_JSONL, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if rec.get("gemini_error") is None:
                    done.add(rec["image"])
    return done


@torch.no_grad()
def model_predict(model, arr):
    out = model(to_input(arr, DEVICE))
    return CLASS_NAMES[out.argmax(1).item()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None,
                    help="Chi xu ly N anh dau moi lop (smoke-test). Bo trong = ca 373 anh.")
    args = ap.parse_args()

    print(f"Provider model: {provider.MODEL_NAME} | spacing {MIN_INTERVAL_S}s/call")
    model = load_model(CHECKPOINT, device=DEVICE)

    samples = all_test_images()
    if args.limit:
        keep, per = [], {c: 0 for c in CLASS_NAMES}
        for path, c in samples:
            if per[c] < args.limit:
                keep.append((path, c)); per[c] += 1
        samples = keep

    done = load_done()
    todo = [(p, c) for (p, c) in samples if p not in done]
    print(f"Total {len(samples)} images | already done {len(samples) - len(todo)} | to do {len(todo)}")

    last_call_t = 0.0
    fout = open(PROGRESS_JSONL, "a", encoding="utf-8")
    try:
        for i, (path, true_class) in enumerate(todo, 1):
            arr = load_img(path)

            model_pred = model_predict(model, arr)
            rollout_gray = attention_rollout_heatmap(model, arr, DEVICE)
            rollout_box = heatmap_to_box(rollout_gray)

            wait = MIN_INTERVAL_S - (time.perf_counter() - last_call_t)
            if wait > 0:
                time.sleep(wait)
            last_call_t = time.perf_counter()
            g = provider.get_bbox(path, include_reason=True)

            rec = {
                "image": path, "true_class": true_class, "model_pred": model_pred,
                "attn_rollout_box": rollout_box,
                "gemini_error": None, "gemini_box": None, "gemini_label": None,
                "gemini_pred": None, "gemini_reason": None, "gemini_latency_ms": None,
                "iou_attn_rollout": None, "cont_attn_rollout": None,
            }
            if "error" in g:
                rec["gemini_error"] = g["error"]
                print(f"[{i}/{len(todo)}] {true_class} model={model_pred} GEMINI_ERROR {g['error'][:50]}")
            else:
                gem_box = box_norm1000_to_pixel(g["box_2d_norm1000"])
                rec.update({
                    "gemini_box": gem_box, "gemini_label": g["label"],
                    "gemini_pred": g["predicted_class"], "gemini_reason": g["reason"],
                    "gemini_latency_ms": g["latency_ms"],
                    "iou_attn_rollout": iou(rollout_box, gem_box),
                    "cont_attn_rollout": containment(gem_box, rollout_box),
                })
                mk = "OK" if g["predicted_class"] == true_class else "X"
                print(f"[{i}/{len(todo)}] {true_class} model={model_pred} "
                      f"gemini={g['predicted_class']}[{mk}] "
                      f"IoU_att={rec['iou_attn_rollout']:.2f} {g['latency_ms']:.0f}ms")

            fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fout.flush()
    finally:
        fout.close()

    print(f"\nProgress saved -> {PROGRESS_JSONL}")
    print("Chay tiep: python run_full_test.py   (resume neu con thieu / co loi)")
    print("Tong hop:  python analyze_full.py")


if __name__ == "__main__":
    main()
