"""
Goi Gemini API de lay bounding-box vung benh tren anh goc.
Gemini tra toa do box_2d chuan hoa [ymin, xmin, ymax, xmax] theo thang 0-1000
(quy uoc object-detection chinh thuc cua Gemini).
"""
import json
import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

MODEL_NAME = "gemini-3.1-flash-lite"  # free-tier quota (500/day) >> gemini-2.5-flash (20/day)

CLASS_NAMES = ["anthracnose", "healthy", "leaf_curl", "leaf_spot", "yellow_leaf"]

_CLASS_LIST = ", ".join(CLASS_NAMES)

# Prompt goc (box + phan loai, KHONG giai thich) - giu nguyen de cac script 5-anh / 50-anh
# da chay va da luu ket qua khong bi thay doi hanh vi khi chay lai.
PROMPT = f"""Ban la chuyen gia benh hoc cay trong. Anh dua vao la mot la/qua ot co the bi benh.
Hay xac dinh MOT vung hinh chu nhat duy nhat bao quanh vung bat thuong/trieu chung benh
ro nhat tren anh (dom benh, vet thoi, vung vang la, vung xoan/nhan la...).
Neu la hoan toan khoe manh, khoanh vung toan bo la/qua.

Ngoai ra, hay phan loai anh vao DUNG MOT trong 5 nhan sau (bat buoc chon dung 1 trong 5,
khong duoc tao nhan khac): {_CLASS_LIST}.

Chi tra ve DUY NHAT mot JSON array dung format sau, khong giai thich them:
[{{"box_2d": [ymin, xmin, ymax, xmax], "label": "ten_trieu_chung_ngan_gon_tieng_viet", "predicted_class": "mot_trong_5_nhan_tren"}}]
Toa do box_2d theo thang 0-1000 (chuan hoa theo chieu cao/rong anh)."""

# Prompt co them truong "reason" - danh cho phan danh gia "kha nang dien giai/suy luan"
# cua LLM (bao cao muc 7.3). Chi dung khi get_bbox(..., include_reason=True).
PROMPT_WITH_REASON = f"""Ban la chuyen gia benh hoc cay trong. Anh dua vao la mot la/qua ot co the bi benh.
Hay xac dinh MOT vung hinh chu nhat duy nhat bao quanh vung bat thuong/trieu chung benh
ro nhat tren anh (dom benh, vet thoi, vung vang la, vung xoan/nhan la...).
Neu la hoan toan khoe manh, khoanh vung toan bo la/qua.

Sau do phan loai anh vao DUNG MOT trong 5 nhan sau (bat buoc chon dung 1 trong 5,
khong duoc tao nhan khac): {_CLASS_LIST}.

Chi tra ve DUY NHAT mot JSON array dung format sau, khong viet gi ngoai JSON:
[{{"box_2d": [ymin, xmin, ymax, xmax], "label": "ten_trieu_chung_ngan_gon_tieng_viet", "predicted_class": "mot_trong_5_nhan_tren", "reason": "mot cau ngan giai thich CAN CU thi giac vi sao chon nhan do"}}]
Toa do box_2d theo thang 0-1000 (chuan hoa theo chieu cao/rong anh)."""


_BOX_RE = re.compile(r'"box_2d"\s*:\s*\[\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*\]')
_LABEL_RE = re.compile(r'"label"\s*:\s*"((?:[^"\\]|\\.)*)"')
_CLASS_RE = re.compile(r'"predicted_class"\s*:\s*"((?:[^"\\]|\\.)*)"')
_REASON_RE = re.compile(r'"reason"\s*:\s*"((?:[^"\\]|\\.)*)"')


def _extract_fields(text):
    """Uu tien json.loads chuan; neu label/predicted_class chua ky tu lam gay JSON thi
    fallback regex lay rieng tung truong - khong phu thuoc cac truong con lai phai hop le.
    Tra ve (box, label, predicted_class, reason); reason = "" neu prompt khong yeu cau."""
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if parsed:
                item = parsed[0]
                return (item["box_2d"], item.get("label", ""),
                        item.get("predicted_class", ""), item.get("reason", ""))
        except (json.JSONDecodeError, KeyError, IndexError):
            pass
    box_match = _BOX_RE.search(text)
    if not box_match:
        raise ValueError(f"Khong tim thay box_2d trong response: {text!r}")
    box = [int(g) for g in box_match.groups()]
    label_match = _LABEL_RE.search(text)
    label = label_match.group(1) if label_match else ""
    class_match = _CLASS_RE.search(text)
    predicted_class = class_match.group(1) if class_match else ""
    reason_match = _REASON_RE.search(text)
    reason = reason_match.group(1) if reason_match else ""
    return box, label, predicted_class, reason


def get_bbox(image_path, client=None, retries=3, backoff_seconds=20, include_reason=False):
    """Tra ve dict: {box_2d_norm1000, label, predicted_class, reason, latency_ms, raw_text}
    hoac {"error": ...} neu goi API that bai / parse loi sau khi da retry.
    include_reason=True -> dung PROMPT_WITH_REASON de lay them cau dien giai (mac dinh False
    de giu nguyen hanh vi cac script cu). latency_ms do lan goi generate_content thanh cong cuoi."""
    client = client or genai.Client()
    prompt = PROMPT_WITH_REASON if include_reason else PROMPT
    last_err = None
    for attempt in range(retries + 1):
        try:
            with open(image_path, "rb") as f:
                img_bytes = f.read()
            mime = "image/jpeg" if image_path.lower().endswith((".jpg", ".jpeg")) else "image/png"
            t0 = time.perf_counter()
            resp = client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    types.Part.from_bytes(data=img_bytes, mime_type=mime),
                    prompt,
                ],
            )
            latency_ms = (time.perf_counter() - t0) * 1000
            text = resp.text or ""
            box, label, predicted_class, reason = _extract_fields(text)
            if predicted_class not in CLASS_NAMES:
                raise ValueError(
                    f"predicted_class nam ngoai tap nhan cho phep: {predicted_class!r}"
                )
            return {
                "box_2d_norm1000": box,
                "label": label,
                "predicted_class": predicted_class,
                "reason": reason,
                "latency_ms": latency_ms,
                "raw_text": text,
            }
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if "429" in str(e) and attempt < retries:
                time.sleep(backoff_seconds * (attempt + 1))  # 20s, 40s, 60s
    return {"error": last_err}


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python gemini_bbox.py <duong_dan_anh>")
        sys.exit(1)
    result = get_bbox(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
