# -*- coding: utf-8 -*-
"""Đo cờ ood và uncertain qua endpoint /predict của ứng dụng web (mục 6.1.2 và 7.1).

Cần: web đang chạy ở http://localhost:8000; pip install requests pillow
Chạy: python do_ood.py <thư mục test của ChiliEdge-DS> <thư mục Lychee Disease Dataset>
Kết quả từng ảnh ghi vào ket_qua_ood.csv cạnh script này.
"""
import csv, io, os, random, sys
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
CHILI, LYCHEE = sys.argv[1], sys.argv[2]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ket_qua_ood.csv')
FIELDS = ['phep_thu', 'nhom', 'tep', 'du_doan', 'xac_suat', 'uncertain', 'ood', 'ood_score', 'ood_threshold']


def add_grey_bands(data):
    """Che 12% mỗi mép trái, phải bằng màu xám (114) giống phần đệm của ảnh huấn luyện."""
    img = Image.open(io.BytesIO(data)).convert('RGB').resize((448, 448))
    out = Image.new('RGB', (448, 448), (114, 114, 114))
    out.paste(img.crop((54, 0, 394, 448)), (54, 0))
    buf = io.BytesIO(); out.save(buf, 'PNG')
    return buf.getvalue()


def measure(task):
    test, root, group, name = task
    with open(os.path.join(root, group, name), 'rb') as f:
        data = f.read()
    if test == 'vai_vien_xam':
        data = add_grey_bands(data)
    params = dict(rollout=False, shap=False, occ=False, explain=False, blur=3 if test == 'ot_mo_ban_kinh_3' else 0)
    r = requests.post('http://localhost:8000/predict', params=params, files={'file': (name, data)}, timeout=60)
    r.raise_for_status(); r = r.json()
    return [test, group, name, r['top'], r['confidence'], r['uncertain'], r['ood'], r['ood_score'], r['ood_threshold']]


random.seed(42)
chili = [(CHILI, c, f) for c in sorted(os.listdir(CHILI)) for f in sorted(os.listdir(os.path.join(CHILI, c)))]
lychee = [(LYCHEE, c, f) for c in sorted(os.listdir(LYCHEE))
          for f in random.sample(sorted(os.listdir(os.path.join(LYCHEE, c))), 100)]
tasks = [(t, *x) for t, xs in (('ot_test', chili), ('ot_mo_ban_kinh_3', chili), ('vai', lychee), ('vai_vien_xam', lychee)) for x in xs]
with ThreadPoolExecutor(6) as pool:
    rows = list(pool.map(measure, tasks))
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f).writerows([FIELDS] + rows)
for t in dict.fromkeys(r[0] for r in rows):
    s = [r for r in rows if r[0] == t]
    line = f'{t}: {len(s)} ảnh | ood {sum(r[6] for r in s)} | uncertain {sum(r[5] for r in s)} | xác suất < 0,45: {sum(r[4] < 0.45 for r in s)}'
    if t.startswith('ot'):
        bad = [r for r in s if r[1] != r[3]]
        line += f' | sai {len(bad)}, trong đó ood {sum(r[6] for r in bad)}, uncertain {sum(r[5] for r in bad)}'
    print(line)
