"""
Tong hop cac ban ghi hien co (doc full_test_progress__<model>.jsonl - KHONG goi lai API)
-> bang so lieu + bieu do cho bao cao. So anh duoc lay dong tu artifact, khong hard-code.

Xuat:
  - full_test_results__<model>.csv        : bang day du tung anh
  - full_test_summary__<model>.json       : cac con so tong hop
  - full_test_iou_by_class__<model>.png   : IoU/Containment trung binh theo lop (Y2)
  - full_test_classification__<model>.png : accuracy model vs Gemini theo lop (Y3)
  - in ra man hinh + trich vai cau reason mau (Y3 - kha nang dien giai)

Run: python analyze_full.py
"""
import csv
import json
import os
from collections import defaultdict

import matplotlib.pyplot as plt

import gemini_bbox as provider
from model_def import CLASS_NAMES

HERE = os.path.dirname(__file__)
MODEL_TAG = provider.MODEL_NAME.replace("/", "_")
PROGRESS_JSONL = os.path.join(HERE, f"full_test_progress__{MODEL_TAG}.jsonl")


def load_records():
    recs = {}
    with open(PROGRESS_JSONL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            recs[r["image"]] = r  # dong sau ghi de dong truoc (ket qua retry moi nhat)
    return list(recs.values())


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    recs = load_records()
    ok = [r for r in recs if r.get("gemini_error") is None]
    err = [r for r in recs if r.get("gemini_error") is not None]
    print(f"Records: {len(recs)} | gemini OK: {len(ok)} | gemini error: {len(err)}")

    # ---- Y3: classification accuracy (model vs gemini) tren cung tap anh ----
    model_correct = sum(r["model_pred"] == r["true_class"] for r in recs)
    gem_correct = sum(r["gemini_pred"] == r["true_class"] for r in ok)
    model_acc = model_correct / len(recs) if recs else float("nan")
    gem_acc = gem_correct / len(ok) if ok else float("nan")

    # ---- Y3: latency ----
    lat = [r["gemini_latency_ms"] for r in ok]

    # ---- Y2: IoU / Containment trung binh ----
    iou_att = mean([r["iou_attn_rollout"] for r in ok])
    cont_att = mean([r["cont_attn_rollout"] for r in ok])

    # ---- theo tung lop ----
    per = {c: defaultdict(list) for c in CLASS_NAMES}
    for r in recs:
        c = r["true_class"]
        per[c]["model_ok"].append(r["model_pred"] == c)
        if r.get("gemini_error") is None:
            per[c]["gem_ok"].append(r["gemini_pred"] == c)
            per[c]["iou_att"].append(r["iou_attn_rollout"])
            per[c]["cont_att"].append(r["cont_attn_rollout"])

    print(f"\n=== Y3 CLASSIFICATION ({len(recs)} anh; Gemini hop le {len(ok)}) ===")
    print(f"Model de xuat : {model_correct}/{len(recs)} = {model_acc*100:.2f}%")
    print(f"Gemini        : {gem_correct}/{len(ok)} = {gem_acc*100:.2f}%")
    if lat:
        print(f"Gemini latency: mean={mean(lat):.0f} ms  min={min(lat):.0f}  max={max(lat):.0f}")
    print(f"\n=== Y2 IoU/Containment ({len(ok)} anh hop le, box Gemini vs Attention Rollout) ===")
    print(f"Attn Rollout    IoU={iou_att:.3f}  Containment={cont_att:.3f}")

    print(f"\nPer-class:")
    for c in CLASS_NAMES:
        p = per[c]
        print(f"  {c:12s} model={sum(p['model_ok'])}/{len(p['model_ok'])}  "
              f"gemini={sum(p['gem_ok'])}/{len(p['gem_ok'])}  "
              f"IoU_att={mean(p['iou_att']):.2f}  Cont_att={mean(p['cont_att']):.2f}")

    # ---- Y3: trich cau reason mau (dung/sai) de minh hoa kha nang dien giai ----
    print(f"\n=== Y3 VD cau dien giai cua Gemini (kha nang dien giai) ===")
    shown = 0
    for r in ok:
        if r.get("gemini_reason") and r["gemini_pred"] == r["true_class"]:
            print(f"  [DUNG {r['true_class']}] {r['gemini_reason']}")
            shown += 1
        if shown >= 3:
            break
    for r in ok:
        if r.get("gemini_reason") and r["gemini_pred"] != r["true_class"]:
            print(f"  [SAI that={r['true_class']}/doan={r['gemini_pred']}] {r['gemini_reason']}")
            break

    # ---- xuat CSV day du ----
    out_csv = os.path.join(HERE, f"full_test_results__{MODEL_TAG}.csv")
    fields = ["image", "true_class", "model_pred", "gemini_pred", "gemini_reason",
              "gemini_latency_ms", "iou_attn_rollout", "cont_attn_rollout", "gemini_error"]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(recs)
    print(f"\nSaved {out_csv}")

    # ---- summary JSON ----
    summary = {
        "model": provider.MODEL_NAME, "n_images": len(recs), "n_gemini_ok": len(ok),
        "model_accuracy": model_acc, "gemini_accuracy": gem_acc,
        "gemini_latency_ms_mean": mean(lat) if lat else None,
        "iou_attn_rollout_mean": iou_att, "containment_attn_rollout_mean": cont_att,
    }
    out_json = os.path.join(HERE, f"full_test_summary__{MODEL_TAG}.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"Saved {out_json}")

    # ---- bieu do Y2: IoU/Containment theo lop ----
    x = range(len(CLASS_NAMES))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    w = 0.35
    ax.bar([i - 0.5 * w for i in x], [mean(per[c]["iou_att"]) for c in CLASS_NAMES], w, label="IoU Attn Rollout")
    ax.bar([i + 0.5 * w for i in x], [mean(per[c]["cont_att"]) for c in CLASS_NAMES], w, label="Cont Attn Rollout")
    ax.set_xticks(list(x)); ax.set_xticklabels(CLASS_NAMES, rotation=15)
    ax.set_ylabel("Mean over class"); ax.set_ylim(0, 1)
    ax.set_title(f"Gemini box vs Attention Rollout - IoU/Containment by class ({len(ok)} imgs)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    p1 = os.path.join(HERE, f"full_test_iou_by_class__{MODEL_TAG}.png")
    plt.savefig(p1, dpi=200); print(f"Saved {p1}")

    # ---- bieu do Y3: accuracy model vs gemini theo lop ----
    fig, ax = plt.subplots(figsize=(9, 4.5))
    m_acc = [sum(per[c]["model_ok"]) / len(per[c]["model_ok"]) for c in CLASS_NAMES]
    g_acc = [sum(per[c]["gem_ok"]) / len(per[c]["gem_ok"]) if per[c]["gem_ok"] else 0 for c in CLASS_NAMES]
    ax.bar([i - w / 2 for i in x], m_acc, w * 2, label=f"ChiliEdgeNet ({model_acc*100:.1f}%)")
    ax.bar([i + w / 2 for i in x], g_acc, w * 2, label=f"Gemini ({gem_acc*100:.1f}%)")
    ax.set_xticks(list(x)); ax.set_xticklabels(CLASS_NAMES, rotation=15)
    ax.set_ylabel("Accuracy"); ax.set_ylim(0, 1.05)
    ax.set_title(f"Classification accuracy by class - proposed model vs Gemini ({len(recs)} imgs)")
    ax.legend()
    plt.tight_layout()
    p2 = os.path.join(HERE, f"full_test_classification__{MODEL_TAG}.png")
    plt.savefig(p2, dpi=200); print(f"Saved {p2}")


if __name__ == "__main__":
    main()
