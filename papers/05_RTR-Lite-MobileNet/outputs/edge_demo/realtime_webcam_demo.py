# -*- coding: utf-8 -*-
"""
Demo camera laptop realtime cho ChiliEdgeNet - proxy cho benchmark "edge hardware
thuc te" con thieu trong paper (xem muc Han che). Mo webcam, dua anh la ot benh
(qua dien thoai hoac la that) vao khung ROI giua man hinh. Model KHONG tu dong
nhan dien lien tuc (so se khong "nhay" lien tuc do rung tay/anh sang doi frame) -
chi tinh + hien + ghi log dung 1 lan khi ban bam SPACE.

QUAN TRONG: latency o day la CPU laptop, do END-TO-END (tien xu ly PIL/transform +
forward), KHAC voi con so trong paper (inference-only, batch 1, CPU may ao Kaggle
Xeon 4 core). Ghi ro nguon khi trich so lieu vao paper.

CACH CHAY (dung dung Python co opencv-python + torch, vd python moi truong hien tai):
    python realtime_webcam_demo.py [--camera 0] [--no-mirror]

PHIM TAT khi cua so video dang mo:
    1-5     gan nhan ground-truth (theo dung thu tu CLASS_NAMES, xem duoi man hinh)
    0       bo gan nhan
    SPACE   DO 1 LAN: chup frame hien tai, chay model, hien + ghi 1 dong vao CSV
            voi ket qua/gt hien tai (khong tinh gi cho den khi ban bam)
    s       luu snapshot (anh + overlay) vao logs/snapshots/
    q       thoat, in + luu summary (latency, accuracy thuc te, confusion matrix)
"""
import argparse
import csv
import os
import sys
import time
from collections import deque
from datetime import datetime

import cv2
import numpy as np
import torch
import torchvision.transforms as T
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WEBAPP_ROOT = os.path.join(os.path.dirname(HERE), "webapp")
sys.path.insert(0, WEBAPP_ROOT)
from model import load_model, CLASS_NAMES, IMG_SIZE, MEAN, STD  # noqa: E402

CKPT = os.path.join("c14_s2_seed44.pth")
LOG_DIR = os.path.join(HERE, "logs")
SNAP_DIR = os.path.join(LOG_DIR, "snapshots")

KEY_DIGIT_TO_CLASS = {ord(str(i + 1)): name for i, name in enumerate(CLASS_NAMES)}
LATENCY_WINDOW = 30


def build_transform():
    return T.Compose([T.Resize((IMG_SIZE, IMG_SIZE)), T.ToTensor(), T.Normalize(MEAN, STD)])


def center_box(frame, frac=3):
    """Khung ROI o giua khung hinh, canh box_w x box_h = w/frac x h/frac (giong
    quy uoc code demo cua Thay: chi day vung nay vao model, khong dung full-frame)."""
    h, w = frame.shape[:2]
    box_w, box_h = w // frac, h // frac
    x1, y1 = (w - box_w) // 2, (h - box_h) // 2
    x2, y2 = x1 + box_w, y1 + box_h
    return x1, y1, x2, y2


def warm_up(model, device, runs=5):
    x = torch.randn(1, 3, IMG_SIZE, IMG_SIZE, device=device)
    with torch.no_grad():
        for _ in range(runs):
            model(x)


@torch.no_grad()
def predict(model, tf, frame_rgb, device):
    t0 = time.perf_counter()
    pil_img = Image.fromarray(frame_rgb)
    x = tf(pil_img).unsqueeze(0).to(device)
    logits = model(x)
    probs = torch.softmax(logits, dim=1)[0]
    conf, idx = probs.max(dim=0)
    latency_ms = (time.perf_counter() - t0) * 1000
    return CLASS_NAMES[idx.item()], conf.item() * 100, latency_ms


def draw_overlay(frame, box, pred_class, conf, latency_ms, avg_latency_ms,
                  gt_label, running_acc, n_labeled, n_captured, flash_text=None):
    h, w = frame.shape[:2]

    panel_h = 150
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, panel_h), (0, 0, 0), -1)
    frame[:] = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)

    # ROI giua khung hinh - giong bounding-box cua code demo Thay: chi vung nay
    # duoc dua vao model. Ve SAU panel de khung/nhan luon net, khong bi lop den de len.
    x1, y1, x2, y2 = box
    has_result = n_captured > 0
    box_color = (0, 255, 255) if has_result else (150, 150, 150)
    cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
    box_label = f"{pred_class} ({conf:.1f}%)" if has_result else "bam SPACE de do"
    cv2.putText(frame, box_label, (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, box_color, 2, cv2.LINE_AA)

    def put(text, y, scale=0.65, color=(255, 255, 255), thick=2):
        cv2.putText(frame, text, (12, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick, cv2.LINE_AA)

    if has_result:
        color = (0, 220, 0) if pred_class == "healthy" else (0, 165, 255)
        put(f"{pred_class}  {conf:5.1f}%  (lan do gan nhat)", 32, 0.8, color, 2)
        put(f"latency lan do: {latency_ms:6.1f} ms  |  TB {n_captured} lan: {avg_latency_ms:6.1f} ms", 60)
    else:
        put("Chua do lan nao - bam SPACE de chup + nhan dien", 32, 0.75, (200, 200, 200), 2)
    gt_txt = gt_label if gt_label else "(chua gan - bam 1-5)"
    put(f"ground-truth: {gt_txt}   |  da DO: {n_captured} lan", 86)
    if n_labeled > 0:
        put(f"real-world acc: {running_acc * 100:5.1f}%  ({n_labeled}/{n_captured} lan co gan nhan)", 112)
    put("[1-5] gan nhan [0] bo gan [SPACE] chup+DO [s] snap [q] thoat",
        138, 0.48, (200, 200, 200), 1)

    legend = "  ".join(f"{i + 1}={c}" for i, c in enumerate(CLASS_NAMES))
    cv2.putText(frame, legend, (12, h - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1, cv2.LINE_AA)

    if flash_text:
        (tw, th), _ = cv2.getTextSize(flash_text, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 2)
        fx, fy = max((w - tw) // 2, 12), h - 36
        cv2.rectangle(frame, (fx - 10, fy - th - 10), (fx + tw + 10, fy + 10), (0, 0, 0), -1)
        cv2.putText(frame, flash_text, (fx, fy), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2, cv2.LINE_AA)


def summarize(rows, session_id):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import classification_report, confusion_matrix

    all_latency = [r["latency_ms"] for r in rows]
    all_conf = [r["confidence"] for r in rows]
    labeled = [r for r in rows if r["ground_truth"]]

    lines = [f"# Realtime webcam demo - session {session_id}", ""]
    lines.append(f"- Tong so du doan (frame co chay inference): **{len(rows)}**")
    if all_latency:
        arr = np.array(all_latency)
        lines.append(
            f"- Latency (ms, CPU laptop, end-to-end preprocess+forward): "
            f"mean **{arr.mean():.2f}**, median {np.median(arr):.2f}, "
            f"p95 {np.percentile(arr, 95):.2f}, min {arr.min():.2f}, max {arr.max():.2f}"
        )
    if all_conf:
        lines.append(f"- Confidence trung binh (top-1): **{np.mean(all_conf):.2f}%**")
    lines.append(f"- So frame da gan ground-truth: **{len(labeled)}**")

    if labeled:
        y_true = [r["ground_truth"] for r in labeled]
        y_pred = [r["predicted_class"] for r in labeled]
        acc = sum(a == b for a, b in zip(y_true, y_pred)) / len(labeled)
        lines.append(f"- **Ti le du doan dung trong dieu kien thuc te (real-world accuracy): {acc * 100:.2f}%**")
        lines.append("")
        lines.append("```")
        lines.append(classification_report(
            y_true, y_pred, labels=CLASS_NAMES, target_names=CLASS_NAMES, zero_division=0
        ))
        lines.append("```")

        cm = confusion_matrix(y_true, y_pred, labels=CLASS_NAMES)
        fig, ax = plt.subplots(figsize=(6, 5))
        im = ax.imshow(cm, cmap="Blues")
        ax.set_xticks(range(len(CLASS_NAMES)))
        ax.set_xticklabels(CLASS_NAMES, rotation=45, ha="right")
        ax.set_yticks(range(len(CLASS_NAMES)))
        ax.set_yticklabels(CLASS_NAMES)
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Ground truth")
        ax.set_title(f"Realtime webcam demo - confusion matrix ({session_id})")
        for i in range(len(CLASS_NAMES)):
            for j in range(len(CLASS_NAMES)):
                ax.text(j, i, cm[i, j], ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black")
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        fig.tight_layout()
        cm_path = os.path.join(LOG_DIR, f"session_{session_id}_confusion_matrix.png")
        fig.savefig(cm_path, dpi=300)
        plt.close(fig)
        lines.append("")
        lines.append(f"Confusion matrix: `{os.path.basename(cm_path)}`")

    summary_path = os.path.join(LOG_DIR, f"session_{session_id}_summary.md")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("\n" + "\n".join(lines))
    print(f"\n[saved] {summary_path}")
    return summary_path


def main():
    parser = argparse.ArgumentParser(description="Realtime webcam demo cho ChiliEdgeNet")
    parser.add_argument("--camera", type=int, default=0, help="Chi so camera (cv2.VideoCapture)")
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--no-mirror", action="store_true",
                         help="Tat lat guong ngang (mac dinh co lat, giong webcam selfie)")
    args = parser.parse_args()

    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(SNAP_DIR, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[setup] device={device} | checkpoint={CKPT}")
    model = load_model(CKPT, num_classes=len(CLASS_NAMES), device=device)
    tf = build_transform()
    warm_up(model, device)

    # CAP_DSHOW: backend DirectShow tren Windows, mo webcam nhanh/on dinh hon
    # backend mac dinh (giong code demo cua Thay).
    cap = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)
    if args.width:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
    if args.height:
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)
    if not cap.isOpened():
        raise SystemExit(f"Khong mo duoc camera index={args.camera}")

    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(LOG_DIR, f"session_{session_id}.csv")
    csv_file = open(csv_path, "w", newline="", encoding="utf-8")
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["timestamp", "frame_idx", "predicted_class", "confidence",
                          "latency_ms", "ground_truth", "correct"])

    rows = []
    latency_hist = deque(maxlen=LATENCY_WINDOW)
    gt_label = None
    n_labeled = 0
    n_correct = 0
    n_captured = 0
    frame_idx = 0
    last_pred = ("-", 0.0, 0.0)
    flash_text, flash_until = None, 0.0

    print("[run] cua so video se mo. Model KHONG tu nhan dien - chi tinh khi ban "
          "bam SPACE. Phim: 1-5 gan nhan | 0 bo gan | SPACE chup+do | s snapshot | q thoat")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[warn] khong doc duoc frame tu camera, dung lai.")
                break
            if not args.no_mirror:
                frame = cv2.flip(frame, 1)

            box = center_box(frame)
            pred_class, conf, latency_ms = last_pred
            avg_latency = sum(latency_hist) / len(latency_hist) if latency_hist else 0.0
            running_acc = (n_correct / n_labeled) if n_labeled else 0.0
            show_flash = flash_text if time.perf_counter() < flash_until else None

            draw_overlay(frame, box, pred_class, conf, latency_ms, avg_latency,
                         gt_label, running_acc, n_labeled, n_captured, show_flash)
            cv2.imshow("ChiliEdgeNet - realtime webcam demo (q=thoat)", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("0"):
                gt_label = None
            elif key in KEY_DIGIT_TO_CLASS:
                gt_label = KEY_DIGIT_TO_CLASS[key]
            elif key == 32:  # SPACE - chup frame hien tai + chay model + ghi 1 dong log
                x1, y1, x2, y2 = box
                crop = frame[y1:y2, x1:x2]
                frame_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
                pred_class, conf, latency_ms = predict(model, tf, frame_rgb, device)
                last_pred = (pred_class, conf, latency_ms)
                latency_hist.append(latency_ms)
                correct = ""
                if gt_label:
                    is_correct = pred_class == gt_label
                    correct = str(is_correct)
                    n_labeled += 1
                    n_correct += int(is_correct)
                n_captured += 1
                row = {
                    "timestamp": datetime.now().isoformat(timespec="milliseconds"),
                    "frame_idx": frame_idx,
                    "predicted_class": pred_class,
                    "confidence": conf,
                    "latency_ms": latency_ms,
                    "ground_truth": gt_label or "",
                }
                rows.append(row)
                csv_writer.writerow([row["timestamp"], row["frame_idx"], row["predicted_class"],
                                      f"{row['confidence']:.2f}", f"{row['latency_ms']:.2f}",
                                      row["ground_truth"], correct])
                csv_file.flush()
                gt_note = f" | GT={gt_label} ({'dung' if correct == 'True' else 'sai'})" if gt_label else ""
                flash_text = f"DA DO #{n_captured}: {pred_class} {conf:.1f}%{gt_note}"
                flash_until = time.perf_counter() + 1.5
                print(f"[capture #{n_captured}] pred={pred_class} conf={conf:.1f}% "
                      f"gt={gt_label or '-'} latency={latency_ms:.1f}ms")
            elif key == ord("s"):
                # Chi luu vung ROI + nhan ket qua phia tren no, KHONG luu ca khung hinh -
                # tranh dinh nguoi/nen phia sau (vd mat nguoi dung truoc camera).
                x1, y1, x2, y2 = box
                crop_y1 = max(y1 - 40, 0)  # chua ca dong nhan "class (conf%)" ve phia tren ROI
                snap = frame[crop_y1:y2, x1:x2]
                snap_path = os.path.join(SNAP_DIR, f"snap_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png")
                cv2.imwrite(snap_path, snap)
                print(f"[snapshot] {snap_path} (chi vung ROI, khong dinh nguoi/nen phia sau)")

            frame_idx += 1
    finally:
        cap.release()
        cv2.destroyAllWindows()
        csv_file.close()
        print(f"[saved] {csv_path}")
        if rows:
            summarize(rows, session_id)
        else:
            print("[info] khong co frame nao duoc ghi lai, khong tao summary.")


if __name__ == "__main__":
    main()
