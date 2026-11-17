# -*- coding: utf-8 -*-
"""Sinh `RTR_LiteFormer_C14.ipynb` tu template `RTR_LiteFormer_Tiny.ipynb`.

Model chinh = c14_d1: RTR_LiteFormer_Tiny voi BACKBONE_CUT=14 -> 96ch @ 14x14
= 196 token, 671,732 params. Quan quan prunev8 (thang ca 5 truc, TB 96.03):
clean 99.20 | blur 94.64 | dark 99.20 | noise 93.03 | jpeg 94.10.

Vi class doc `cut=BACKBONE_CUT` lam default va tu suy reduce/RoPE tu shape,
chi can doi MOT dong Config 15 -> 14 la ca notebook thanh c14_d1.
Attention Rollout dung `g = int(math.sqrt(N))` -> tu thich ung 196 token,
ban do chu y thanh 14x14 (min gap 4 lan so voi 7x7 cua cut=15).

Bo A2 multi-seed. Them section benchmark nhieu (clean + 4) de notebook tu du.
Chay: python _build_c14_main_nb.py
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "RTR_LiteFormer_Tiny.ipynb")
OUT = os.path.join(HERE, "RTR_LiteFormer_C14.ipynb")


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src}


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src}


def get_src(c):
    return "".join(c["source"]) if isinstance(c["source"], list) else c["source"]


nb = json.load(open(SRC, encoding="utf8"))
cells = copy.deepcopy(nb["cells"])
assert len(cells) == 32, f"Template doi cau truc ({len(cells)} cells)?"
assert "A2" in get_src(cells[31]), "Cell 31 khong phai A2 multi-seed?"
cells = cells[:30]

hits = {"cut": 0, "epochs": 0, "title": 0, "cam_cmt": 0, "artifact": 0, "chart": 0,
        "stale": 0, "md": 0, "latency": 0}
for c in cells:
    src = get_src(c)
    new = src

    if "tiny_" in new:
        new = new.replace("tiny_", "c14_")
        hits["artifact"] += 1

    # nhan hien thi con chu "Tiny" -> C14 (giu nguyen "Tiny-LLM Transformer" = ten ky thuat,
    # va ten class RTR_LiteFormer_Tiny)
    for a, b in [("Confusion Matrix - Tiny ", "Confusion Matrix - C14 "),
                 ("'Tiny - Scenario ", "'C14 - Scenario "),
                 ("report('Tiny-S1'", "report('C14-S1'"),
                 ("report('Tiny-S2'", "report('C14-S2'"),
                 ("print(f'[Tiny] backbone out:", "print(f'[C14] backbone out:")]:
        if a in new:
            new = new.replace(a, b)
            hits["chart"] += 1

    # Model de xuat = cut=14 BO TripletAttention (ablation 2 lan chay deu cho thay
    # khoi nay gay hai: blur +1.88/+2.95, jpeg +0.80/+0.80, dark +0.27/+2.14).
    if "class RTR_LiteFormer_Tiny" in new and "def build_main" not in new:
        new += ("\n\ndef build_main():\n"
                "    # Model de xuat: cut=14, BO TripletAttention.\n"
                "    m = RTR_LiteFormer_Tiny(NUM_CLASSES, pretrained=PRETRAINED)\n"
                "    m.triplet1 = nn.Identity()\n"
                "    return m.to(DEVICE)\n")
        hits["stale"] += 1

    if "BACKBONE_CUT = 15" in new:
        new = new.replace("BACKBONE_CUT = 15", "BACKBONE_CUT = 14")
        hits["cut"] += 1
        # cap nhat khoi chu thich cu (so lieu cu, gay hieu nham)
        old_note = """# Núm chỉnh params <-> accuracy (features[1:BACKBONE_CUT]):
#   14 -> 96ch @ 14x14   (~0.58M, 95.98%)
#   15 -> 160ch @ 7x7    (~0.74-0.95M tuỳ embed_dim) <-- đang dùng
#   16 -> 160ch @ 7x7    (~1.06M, 98.39% — vượt 1M)"""
        new_note = """# Điểm cắt backbone (features[1:BACKBONE_CUT]):
#   8..14 -> lưới 14x14 = 196 token   (14 -> 96ch, 672K)
#   15    -> lưới 7x7   =  49 token   (160ch, 835K) — features[14] là tầng stride-32"""
        if old_note in new:
            new = new.replace(old_note, new_note)

    if "EPOCHS = 40" in new:
        new = new.replace(
            "EPOCHS = 40                        # tăng từ 30 (model nhẹ, train lâu hơn an toàn)",
            "EPOCHS = 30")
        hits["epochs"] += 1

    if c["cell_type"] == "markdown" and src.lstrip().startswith("# RTR-LiteFormer-Tiny"):
        # thay TOAN BO cell: giu lai than cu se keo theo so lieu sai cua cut=15 (0.58M / 0.84M)
        new = ("# RTR-LiteFormer-C14\n"
               "\n"
               "MobileNetV2 cắt tại `features[1:14]` (96 kênh @ 14×14 = 196 token) + Triplet Attention\n"
               "+ RES_Block + một khối Tiny-LLM Transformer (2D-RoPE, Grouped-Query Attention, RMSNorm).\n"
               "671,732 tham số.\n"
               "\n"
               "`features[14]` là tầng stride-32; cắt sau nó lưới còn 7×7 (49 token).\n"
               "\n"
               "Scenario 1 (baseline) · Scenario 2 (augmented) · benchmark nhiễu · XAI · latency.\n")
        hits["title"] += 1


    # --- so lieu con lai cua cut=15 + comment giai trinh ---
    # Bang phan bo lop du 3 tap (gop y #8) — thay cho bar chart chi co train
    if "# Dataset: class names + distribution + class weights" in new:
        new = new.replace(
            "fig, ax = plt.subplots(figsize=(max(8, NUM_CLASSES * 0.8), 4))\n"
            "ax.bar(class_names, counts, color='steelblue')\n"
            "ax.set_title('Train - Class Distribution'); plt.xticks(rotation=45, ha='right')\n"
            "plt.tight_layout(); plt.show()\n",
            "import pandas as pd\n"
            "_dist = {}\n"
            "for _split, _d in [('train', TRAIN_DIR), ('val', VAL_DIR), ('test', TEST_DIR)]:\n"
            "    _n = np.bincount([l for _, l in ImageFolder(_d).samples], minlength=NUM_CLASSES)\n"
            "    _dist[_split] = _n\n"
            "dist_df = pd.DataFrame(_dist, index=class_names)\n"
            "dist_df['total'] = dist_df.sum(axis=1)\n"
            "dist_df.loc['TONG'] = dist_df.sum()\n"
            "print(dist_df.to_string())\n"
            "dist_df.to_csv('c14_class_distribution.csv')\n"
            "\n"
            "fig, ax = plt.subplots(figsize=(max(8, NUM_CLASSES * 0.9), 4))\n"
            "dist_df.drop(index='TONG')[['train', 'val', 'test']].plot(kind='bar', stacked=True, ax=ax)\n"
            "ax.set_ylabel('So anh'); plt.xticks(rotation=45, ha='right')\n"
            "plt.tight_layout(); plt.savefig('c14_class_distribution.png', dpi=300, bbox_inches='tight')\n"
            "plt.show()\n")
        hits["stale"] += 1

    for a, b in [
        ("# Recipe nâng accuracy (không tăng params)\n", ""),
        ("LABEL_SMOOTHING = 0.05             # giảm overfit, +acc nhẹ",
         "LABEL_SMOOTHING = 0.05"),
        ("WARMUP_FRAC     = 0.1              # warmup 10% epoch đầu, rồi cosine decay",
         "WARMUP_FRAC     = 0.1"),
        ("# Tiny-LLM Transformer\n"
         "# embed_dim=128: reduce nén 160->128 (ít mất mát đặc trưng CNN hơn so với ->64) => +acc\n"
         "TF_EMBED_DIM, TF_DEPTH = 128, 1    # ~0.84M tổng (giữ <1M). Muốn cao hơn: depth=2 (~0.95M)",
         "# Tiny-LLM Transformer: reduce 96 -> 128, 1 khoi, 196 token\n"
         "TF_EMBED_DIM, TF_DEPTH = 128, 1"),
        ("# Cài thư viện XAI (captum thường có sẵn trên Kaggle)\n", ""),
        # XAI + latency chay tren model_s2 (augmented = model de xuat), khong phai s1.
        ("xai_model = model_s1          # best checkpoint đã reload trong train_model",
         "xai_model = model_s2          # augmented = model de xuat (muc 4.2); best ckpt da reload"),
        # Resume S1/S2 tu checkpoint -> chay lai chi train phan con thieu.
        ("hist_s1 = train_model(model_s1, train_loader1, val_loader1, make_criterion(), 'c14_s1.pth')",
         "hist_s1 = None\nif os.path.exists('c14_s1.pth'):\n    model_s1.load_state_dict(torch.load('c14_s1.pth', map_location=DEVICE))\n    print('[S1] resume c14_s1.pth -> bo qua train')\nelse:\n    set_seed()   # seed lai truoc khi train: khop dung quy trinh cua cac bien the ablation\n    hist_s1 = train_model(model_s1, train_loader1, val_loader1, make_criterion(), 'c14_s1.pth')"),
        ("hist_s2 = train_model(model_s2, train_loader2, val_loader2, make_criterion(), 'c14_s2.pth')",
         "hist_s2 = None\nif os.path.exists('c14_s2.pth'):\n    model_s2.load_state_dict(torch.load('c14_s2.pth', map_location=DEVICE))\n    print('[S2] resume c14_s2.pth -> bo qua train')\nelse:\n    set_seed()   # seed lai truoc khi train: khop dung quy trinh cua cac bien the ablation\n    hist_s2 = train_model(model_s2, train_loader2, val_loader2, make_criterion(), 'c14_s2.pth')"),
        ("plot_curve(hist_s1, 'C14 - Scenario 1', 'c14_curve_s1.png')",
         "if hist_s1:\n    plot_curve(hist_s1, 'C14 - Scenario 1', 'c14_curve_s1.png')\nelse:\n    print('resume tu checkpoint -> khong co learning curve')"),
        ("plot_curve(hist_s2, 'C14 - Scenario 2', 'c14_curve_s2.png')",
         "if hist_s2:\n    plot_curve(hist_s2, 'C14 - Scenario 2', 'c14_curve_s2.png')\nelse:\n    print('resume tu checkpoint -> khong co learning curve')"),
        # Bo title nung trong anh — caption viet o bai, ten file da dinh danh hinh.
        ("    ax.set_title(title); ax.set_xlabel('Predicted'); ax.set_ylabel('True')",
         "    ax.set_xlabel('Predicted'); ax.set_ylabel('True')"),
        ("    plt.suptitle(title); plt.tight_layout()",
         "    plt.tight_layout()"),
        ("plt.suptitle(title, fontweight='bold'); plt.tight_layout()", "plt.tight_layout()"),
        ("plt.suptitle('Attention Rollout (Tiny Transformer)', fontweight='bold'); plt.tight_layout()",
         "plt.tight_layout()"),
        ("plt.suptitle('LIME', fontweight='bold'); plt.tight_layout()", "plt.tight_layout()"),
        ("plt.suptitle('SHAP (Gradient SHAP)', fontweight='bold'); plt.tight_layout()",
         "plt.tight_layout()"),
        ("plt.suptitle('Integrated Gradients', fontweight='bold'); plt.tight_layout()",
         "plt.tight_layout()"),
        ("plt.suptitle('Occlusion Sensitivity', fontweight='bold'); plt.tight_layout()",
         "plt.tight_layout()"),
        # Seed lai truoc MOI lan tao model: baseline (S1/S2) va cac bien the ablation
        # phai khoi tao tu cung mot trang thai RNG, khong thi so sanh mat cong bang.
        ("# ===== helpers =====\nimport math\n",
         "# ===== helpers =====\nimport math, random\n\nSEED = 42\n\n"
         "def set_seed(s=SEED):\n"
         "    random.seed(s); np.random.seed(s)\n"
         "    torch.manual_seed(s); torch.cuda.manual_seed_all(s)\n"),
        ("model_s1 = RTR_LiteFormer_Tiny(NUM_CLASSES, pretrained=PRETRAINED)",
         "set_seed()\nmodel_s1 = build_main()"),
        ("model_s2 = RTR_LiteFormer_Tiny(NUM_CLASSES, pretrained=PRETRAINED).to(DEVICE)",
         "set_seed()\nmodel_s2 = build_main()"),
        ("_m = RTR_LiteFormer_Tiny(NUM_CLASSES, pretrained=PRETRAINED).to(DEVICE)", "_m = build_main()"),
        # Khoi comment huong dan -> gon lai.
        ("# >>> CHỈ ĐỊNH ẢNH cho từng lớp (tuỳ chọn):\n"
         "#     - Điền TÊN FILE (vd 'IMG_001.jpg') hoặc đường dẫn đầy đủ.\n"
         "#     - Để '' (rỗng) -> tự lấy ảnh ĐẦU TIÊN của lớp đó.\n"
         "#     Mẹo xem tên file có sẵn: chạy\n"
         "#         print(sorted(os.listdir(os.path.join(TEST_DIR, 'leaf_spot')))[:20])\n",
         "# Anh dai dien moi lop cho XAI: ten file, hoac path day du.\n"
         "# De '' -> tu lay anh dau tien cua lop.\n"),
        # DATASET_PATH + anh XAI: dien san duong dan Kaggle.
        ("DATASET_PATH = '/kaggle/input/YOUR-DATASET-NAME'   # <- update",
         "DATASET_PATH = '/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300'"),
        # Muc nhieu: de o Config -> sandbox (cell 5) dung duoc, va chi con MOT cho chinh.
        ("BACKBONE_CUT = 14",
         "BACKBONE_CUT = 14\n"
         "\n"
         "# Muc nhieu ap o test-time (khong co mat luc train)\n"
         "EVAL_SETS_CFG = ['clean', 'blur2', 'dark']   # them 'noise'/'jpeg' neu muon\n"
         "BLUR_K, DARK_SCALE = 7, 0.4\n"
         "ISO_SHIFT, ISO_INT = 0.02, 0.1\n"
         "JPEG_Q = 30"),
        (r"'test\anthracnose\IMG_20260427_164757.jpg'",
         r"r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/anthracnose/IMG_20260427_164757.jpg'"),
        (r"'test\healthy\IMG_20260427_165538.jpg'",
         r"r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/healthy/IMG_20260427_165538.jpg'"),
        (r"'test\leaf_curl\IMG_20260213_161906.jpg'",
         r"r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/leaf_curl/IMG_20260213_161906.jpg'"),
        (r"'test\leaf_spot\IMG_20260425_165846.jpg'",
         r"r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/leaf_spot/IMG_20260425_165846.jpg'"),
        (r"'test\yellow_leaf\IMG_20260207_163538.jpg'",
         r"r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/yellow_leaf/IMG_20260207_163538.jpg'"),
    ]:
        if a in new:
            new = new.replace(a, b)
            hits["stale"] += 1

    # --- markdown dai dong / blockquote huong dan ---
    if c["cell_type"] == "markdown":
        if new.lstrip().startswith("---\n## Diễn giải bằng XAI"):
            new = ("---\n## Diễn giải bằng XAI\n\n"
                   "Tam ky thuat: Grad-CAM, Grad-CAM++, Attention Rollout, LIME, SHAP, Score-CAM,\n"
                   "Integrated Gradients, Occlusion Sensitivity. Moi ky thuat chay tren mot anh\n"
                   "dai dien moi lop, xuat heatmap ra `xai_*.png`. Can `model_s1`.\n")
            hits["md"] += 1
        elif new.lstrip().startswith("---\n## Benchmark Latency"):
            new = ("---\n## Benchmark Latency\n\n"
                   "Do tre batch=1 (sat kich ban trien khai tren thiet bi bien) va thong luong\n"
                   "batch=32, do tren CPU va 1 GPU.\n")
            hits["md"] += 1

    if "# ===== Benchmark Latency" in new:
        _i = new.index("# ===== Benchmark Latency")
        new = new[:_i] + \
"""# ===== Benchmark Latency: CPU vs 1 GPU (batch=1 va batch=32) =====
import time, platform, subprocess
import pandas as pd

# Cau hinh phan cung — bat buoc de tai lap con so ms/anh (gop y #8)
_cpu_name = platform.processor() or platform.machine()
try:
    _o = subprocess.run(['bash', '-c', "grep -m1 'model name' /proc/cpuinfo | cut -d: -f2"],
                        capture_output=True, text=True, timeout=5).stdout.strip()
    if _o:
        _cpu_name = _o
except Exception:
    pass
print(f'CPU : {_cpu_name} | {os.cpu_count()} loi logic')
print(f'GPU : {torch.cuda.get_device_name(0) if torch.cuda.is_available() else "khong co"}')
print(f'torch {torch.__version__} | python {platform.python_version()}')
print()

def benchmark_latency(model, device, n_warmup=10, n_runs=50, batch_size=1):
    model = model.to(device).eval()
    x = torch.randn(batch_size, 3, IMG_SIZE, IMG_SIZE, device=device)
    with torch.no_grad():
        for _ in range(n_warmup):
            _ = model(x)
        if device.type == 'cuda':
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        for _ in range(n_runs):
            _ = model(x)
        if device.type == 'cuda':
            torch.cuda.synchronize()
        t1 = time.perf_counter()
    return (t1 - t0) / n_runs / batch_size * 1000

lat_results = []

ms = benchmark_latency(xai_model, torch.device('cpu'), batch_size=1)
lat_results.append({'config': 'CPU (batch=1)', 'ms_per_image': ms, 'images_per_sec': 1000 / ms})
print(f'[CPU batch=1] {ms:.2f} ms/anh  ({1000/ms:.1f} anh/giay)')

if torch.cuda.is_available():
    ms = benchmark_latency(xai_model, torch.device('cuda'), batch_size=1)
    lat_results.append({'config': '1 GPU (batch=1)', 'ms_per_image': ms, 'images_per_sec': 1000 / ms})
    print(f'[1 GPU batch=1] {ms:.2f} ms/anh  ({1000/ms:.1f} anh/giay)')

    ms = benchmark_latency(xai_model, torch.device('cuda'), batch_size=BATCH_SIZE)
    lat_results.append({'config': f'1 GPU (batch={BATCH_SIZE})', 'ms_per_image': ms,
                        'images_per_sec': 1000 / ms})
    print(f'[1 GPU batch={BATCH_SIZE}] {ms:.2f} ms/anh  ({1000/ms:.1f} anh/giay)')
else:
    print('[!] Khong co GPU trong phien nay -> chi do duoc CPU.')

xai_model.to(DEVICE)

lat_df = pd.DataFrame(lat_results)
print()
print(lat_df.to_string(index=False))
lat_df.to_csv('c14_latency_cpu_vs_gpu.csv', index=False)

torch.cuda.empty_cache(); gc.collect()"""
        hits["latency"] += 1

    if "target_layers = [xai_model.backbone[-1]]" in new:
        new = new.replace(
            "target_layers = [xai_model.backbone[-1]]   # block CNN cuối (đặc trưng 7x7)",
            "target_layers = [xai_model.backbone[-1]]   # block CNN cuối (đặc trưng 14x14)")
        hits["cam_cmt"] += 1

    c["source"] = new

for k, v in hits.items():
    assert v > 0, f"KHONG match duoc: {k}"
print("Transform hits:", hits)

# ---------- Section benchmark nhieu (chen sau bang so sanh S1/S2 = cell 17) ----------
BENCH = [
    md("---\n"
       "## Benchmark nhiễu — clean + 4 điều kiện\n"
       "\n"
       "Bốn phép nhiễu áp ở test-time theo tinh thần ImageNet-C: Gaussian blur (k=5),\n"
       "giảm sáng (×0.4), ISO noise (0.1), nén JPEG (q=30). Không phép nào có mặt lúc train.\n"
       "Nhiễu sinh một lần và cố định seed, nên mọi model chấm trên đúng cùng từng pixel.\n"),
    code('''# ===== Bo test nhieu: clean + blur/dark/noise/jpeg =====
import io, random
import numpy as np
import pandas as pd
from PIL import Image
from torch.utils.data import Dataset

try:
    import albumentations as A
except ImportError:
    import subprocess; subprocess.run(['pip', 'install', '-q', 'albumentations'], check=True)
    import albumentations as A

_test_raw = ImageFolder(TEST_DIR)
assert _test_raw.classes == class_names
N_TEST = len(_test_raw.samples)
clean_arr = np.zeros((N_TEST, IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
labels_arr = np.zeros(N_TEST, dtype=np.int64)
for i, (p, l) in enumerate(_test_raw.samples):
    clean_arr[i] = np.array(Image.open(p).convert('RGB').resize((IMG_SIZE, IMG_SIZE), Image.BILINEAR))
    labels_arr[i] = l

_blur_t = A.GaussianBlur(blur_limit=(BLUR_K, BLUR_K), p=1.0)
_iso_t = A.ISONoise(color_shift=(ISO_SHIFT, ISO_SHIFT), intensity=(ISO_INT, ISO_INT), p=1.0)

def _jpeg_one(img, q=JPEG_Q):
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, format='JPEG', quality=q)
    return np.array(Image.open(buf).convert('RGB'))

ARRS = {'clean': clean_arr}
if 'blur2' in EVAL_SETS_CFG:
    ARRS['blur2'] = np.empty_like(clean_arr)
if 'dark' in EVAL_SETS_CFG:
    ARRS['dark'] = np.clip(clean_arr.astype(np.float32) * DARK_SCALE, 0, 255).astype(np.uint8)
if 'noise' in EVAL_SETS_CFG:
    ARRS['noise'] = np.empty_like(clean_arr)
if 'jpeg' in EVAL_SETS_CFG:
    ARRS['jpeg'] = np.empty_like(clean_arr)

for i in range(N_TEST):
    # Seed truoc moi phep bien doi: GaussianBlur/ISONoise deu boc tham so ngau nhien.
    if 'blur2' in ARRS:
        random.seed(20_000 + i); np.random.seed(20_000 + i)
        if hasattr(_blur_t, 'set_random_seed'):
            try: _blur_t.set_random_seed(20_000 + i)
            except Exception: pass
        ARRS['blur2'][i] = _blur_t(image=clean_arr[i])['image']
    if 'noise' in ARRS:
        random.seed(10_000 + i); np.random.seed(10_000 + i)
        if hasattr(_iso_t, 'set_random_seed'):
            try: _iso_t.set_random_seed(10_000 + i)
            except Exception: pass
        ARRS['noise'][i] = _iso_t(image=clean_arr[i])['image']
    if 'jpeg' in ARRS:
        ARRS['jpeg'][i] = _jpeg_one(clean_arr[i])
EVAL_SETS = list(ARRS)

_MEAN_T = torch.tensor(MEAN).view(3, 1, 1)
_STD_T  = torch.tensor(STD).view(3, 1, 1)

class _ArrDS(Dataset):
    def __init__(self, arr): self.arr = arr
    def __len__(self): return len(self.arr)
    def __getitem__(self, i):
        x = torch.from_numpy(self.arr[i]).permute(2, 0, 1).float().div_(255)
        return (x - _MEAN_T) / _STD_T, int(labels_arr[i])

@torch.no_grad()
def predict_arr(m, arr):
    m.eval(); out = []
    for x, _ in DataLoader(_ArrDS(arr), BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=True):
        out += m(x.to(DEVICE)).argmax(1).cpu().tolist()
    return np.array(out)

print(f'{N_TEST} anh x {len(EVAL_SETS)} bo: {EVAL_SETS}')'''),
    code('''# ===== Xem bo anh nhieu: 5 lop x (clean + 4 dieu kien) =====
# Dien path anh muon xem; de '' -> tu lay anh dau tien cua lop.
BENCH_SAMPLE = {
    'anthracnose':  r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/anthracnose/IMG_20260427_164757.jpg',
    'healthy':      r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/healthy/IMG_20260427_165538.jpg',
    'leaf_curl':    r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/leaf_curl/IMG_20260213_161906.jpg',
    'leaf_spot':    r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/leaf_spot/IMG_20260425_165846.jpg',
    'yellow_leaf':  r'/kaggle/input/datasets/tminhhi/ot-21-06/dataset_smartcrop_plit_300/test/yellow_leaf/IMG_20260207_163538.jpg',
}

_sel_rows = []
for _ci, _cname in enumerate(class_names):
    _sel = BENCH_SAMPLE.get(_cname, '').strip()
    _idx = None
    if _sel:
        _want = os.path.normpath(_sel)
        for _k, (_p, _l) in enumerate(_test_raw.samples):
            if os.path.normpath(_p) == _want or os.path.basename(_p) == os.path.basename(_sel):
                _idx = _k; break
        if _idx is None:
            print(f'[!] Khong thay anh chi dinh cho "{_cname}": {_sel} -> dung anh dau tien')
    if _idx is None:
        _idx = next(_k for _k, (_p, _l) in enumerate(_test_raw.samples) if _l == _ci)
    _sel_rows.append((_cname, _idx, os.path.basename(_test_raw.samples[_idx][0])))

fig, axes = plt.subplots(len(_sel_rows), len(EVAL_SETS),
                         figsize=(2.3 * len(EVAL_SETS), 2.45 * len(_sel_rows)), squeeze=False)
for _r, (_cname, _idx, _fn) in enumerate(_sel_rows):
    for _c, _s in enumerate(EVAL_SETS):
        _ax = axes[_r][_c]
        _ax.imshow(ARRS[_s][_idx]); _ax.set_xticks([]); _ax.set_yticks([])
        if _r == 0:
            _ax.set_title(_s, fontsize=12, fontweight='bold')
        if _c == 0:
            _ax.set_ylabel(_cname, fontsize=10)
plt.tight_layout()
plt.savefig('c14_bench_samples.png', dpi=200, bbox_inches='tight')
plt.show()

for _cname, _idx, _fn in _sel_rows:
    print(f'{_cname:12s} <- {_fn}')

# Zoom cat can: ISO noise / JPEG la nhieu TAN SO CAO — thu nho ve thumbnail thi phep resize
# binh quan hoa mat chinh cai nhieu do, nen phai cat mot manh nho roi phong to moi thay.
_ZOOM = 56
_zc = IMG_SIZE // 2
_zi = _sel_rows[0][1]
fig, axes = plt.subplots(1, len(EVAL_SETS), figsize=(2.7 * len(EVAL_SETS), 3.0), squeeze=False)
for _c, _s in enumerate(EVAL_SETS):
    _crop = ARRS[_s][_zi][_zc - _ZOOM // 2:_zc + _ZOOM // 2, _zc - _ZOOM // 2:_zc + _ZOOM // 2]
    axes[0][_c].imshow(_crop, interpolation='nearest')
    axes[0][_c].set_xticks([]); axes[0][_c].set_yticks([])
    axes[0][_c].set_title(_s, fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('c14_bench_zoom.png', dpi=200, bbox_inches='tight')
plt.show()
print(f'Zoom: manh {_ZOOM}x{_ZOOM} px giua anh lop {_sel_rows[0][0]}')

# Do severity bang SO, khong cai bang mat: PSNR + sai khac pixel tren toan bo 373 anh.
# PSNR cang cao = anh cang giong clean. Nhieu ISO/JPEG co PSNR cao (mat kho thay)
# nhung van danh sap accuracy -> do chinh la luan diem.
_sev = []
_cl = clean_arr.astype(np.float32)
for _s in EVAL_SETS:
    if _s == 'clean':
        continue
    _d = ARRS[_s].astype(np.float32) - _cl
    _mse = float((_d ** 2).mean())
    _psnr = 10 * math.log10(255.0 ** 2 / _mse) if _mse > 0 else float('inf')
    _sev.append({'nhieu': _s,
                 'sai_khac_TB': float(np.abs(_d).mean()),
                 'sai_khac_max': float(np.abs(_d).max()),
                 'pct_pixel_doi': float((np.abs(_d) > 1).mean() * 100),
                 'PSNR_dB': _psnr})
sev_df = pd.DataFrame(_sev)
sev_df.to_csv('c14_severity.csv', index=False)
print()
print(f'Muc nhieu do tren toan bo {N_TEST} anh (so voi clean):')
print(sev_df.round(2).to_string(index=False))
print()
print('PSNR cao = mat kho thay. Nhieu van danh sap accuracy -> do la luan diem cua bai.')'''),
    code('''# ===== Hinh bo nhieu cho BAI BAO: tu chon lop + tu chon dieu kien =====
# Khac cell luoi 5x5 o tren (ve tat ca de soi), cell nay chi ve dung thu dua vao bai.
# Van lay tu ARRS -> dung tung pixel model da cham diem.

FIG_SETS = list(EVAL_SETS_CFG)                      # mac dinh bam theo Config
FIG_IMGS = {                                        # '' -> tu lay anh dau tien cua lop
    'healthy':   '',
    'leaf_curl': '',
}
FIG_ZOOM = 0            # 0 = chi toan anh | >0 = them hang cat can (vd 72)
FIG_OUT  = 'c14_bench_paper.png'

_LABEL = {'clean': 'clean', 'blur2': f'blur k={BLUR_K}', 'dark': f'dark x{DARK_SCALE}',
          'noise': f'ISO {ISO_INT}', 'jpeg': f'JPEG q={JPEG_Q}'}
for _s in FIG_SETS:
    assert _s in ARRS, f'khong biet dieu kien: {_s}'

_rows = []
for _cname, _want in FIG_IMGS.items():
    assert _cname in class_names, f'khong co lop: {_cname}'
    _ci = class_names.index(_cname)
    _idx = None
    if _want.strip():
        _base = os.path.basename(_want.strip())
        for _k, (_p, _l) in enumerate(_test_raw.samples):
            if os.path.normpath(_p) == os.path.normpath(_want.strip()) or os.path.basename(_p) == _base:
                _idx = _k; break
        if _idx is None:
            print(f'[!] Khong thay anh chi dinh cho "{_cname}" -> dung anh dau tien')
    if _idx is None:
        _idx = next(_k for _k, (_p, _l) in enumerate(_test_raw.samples) if _l == _ci)
    _rows.append((_cname, _idx))

_nr = len(_rows) * (2 if FIG_ZOOM else 1)
fig, axes = plt.subplots(_nr, len(FIG_SETS),
                         figsize=(2.7 * len(FIG_SETS), 2.7 * _nr), squeeze=False)
_r = 0
for _cname, _idx in _rows:
    for _c, _s in enumerate(FIG_SETS):
        axes[_r][_c].imshow(ARRS[_s][_idx])
        axes[_r][_c].set_xticks([]); axes[_r][_c].set_yticks([])
        if _r == 0:
            axes[_r][_c].set_title(_LABEL[_s], fontsize=13, fontweight='bold')
    axes[_r][0].set_ylabel(_cname, fontsize=11)
    _r += 1
    if FIG_ZOOM:
        _zc, _zh = IMG_SIZE // 2, FIG_ZOOM // 2
        for _c, _s in enumerate(FIG_SETS):
            axes[_r][_c].imshow(ARRS[_s][_idx][_zc - _zh:_zc + _zh, _zc - _zh:_zc + _zh],
                                interpolation='nearest')
            axes[_r][_c].set_xticks([]); axes[_r][_c].set_yticks([])
        axes[_r][0].set_ylabel(f'{_cname}\\n(cat {FIG_ZOOM}px)', fontsize=10)
        _r += 1

plt.tight_layout()
plt.savefig(FIG_OUT, dpi=300, bbox_inches='tight')
plt.show()

print(f'-> {FIG_OUT}')
for _cname, _idx in _rows:
    print(f'  {_cname:12s} <- {os.path.basename(_test_raw.samples[_idx][0])}')
if 'noise' not in FIG_SETS:
    print()
    print('[i] Hinh nay KHONG co cot noise. Truc noise la ket qua chinh cua bai')
    print('    (Transformer +4.02pp, p=0.008) — nho dam bao no van xuat hien o hinh khac.')'''),
    code('''# ===== Cham diem + luu ket qua =====
from sklearn.metrics import f1_score

_rows, _frames = [], []
for _name, _m in [('S1 baseline', model_s1), ('S2 augmented', model_s2)]:
    for _s in EVAL_SETS:
        _p = predict_arr(_m, ARRS[_s])
        _rows.append({'model': _name, 'set': _s, 'params': count_params(_m),
                      'acc': float((_p == labels_arr).mean()),
                      'f1_macro': f1_score(labels_arr, _p, average='macro')})
        _frames.append(pd.DataFrame({'model': _name, 'set': _s, 'idx': np.arange(N_TEST),
                                     'true': labels_arr, 'pred': _p}))
bench = pd.DataFrame(_rows)
RESULT_CSV_BENCH = 'c14_bench_results.csv'
bench.to_csv(RESULT_CSV_BENCH, index=False)
pd.concat(_frames, ignore_index=True).to_csv('c14_bench_preds.csv', index=False)

def wilson_ci(k, n, z=1.96):
    """Wilson score 95% CI cho ty le — hop ly hon Wald khi n nho / p gan 1 (gop y #6)."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)

bench['n_dung'] = (bench['acc'] * N_TEST).round().astype(int)
_ci = bench.apply(lambda r: wilson_ci(r['n_dung'], N_TEST), axis=1)
bench['ci95_lo'] = [x[0] for x in _ci]
bench['ci95_hi'] = [x[1] for x in _ci]
bench.to_csv(RESULT_CSV_BENCH, index=False)

_piv = bench.pivot(index='model', columns='set', values='acc')[EVAL_SETS] * 100
_piv['mean5'] = _piv.mean(axis=1)
print(_piv.round(2).to_string())
print()
print(f'Wilson 95% CI (n={N_TEST}):')
for _, _r in bench.iterrows():
    print(f"  {_r['model']:13s} {_r['set']:6s} {_r['acc']*100:6.2f}%  "
          f"[{_r['ci95_lo']*100:6.2f} , {_r['ci95_hi']*100:6.2f}]  ({_r['n_dung']}/{N_TEST})")'''),
    code('''# ===== Bieu do benchmark nhieu =====
fig, ax = plt.subplots(figsize=(10, 5))
_x = np.arange(len(EVAL_SETS)); _w = 0.35
for _j, (_name, _c) in enumerate(zip(['S1 baseline', 'S2 augmented'], ['#6b7280', '#2563eb'])):
    _ys = [bench[(bench.model == _name) & (bench.set == _s)].acc.iloc[0] * 100 for _s in EVAL_SETS]
    _bars = ax.bar(_x + (_j - 0.5) * _w, _ys, width=_w, color=_c, label=_name)
    for _b, _y in zip(_bars, _ys):
        ax.annotate(f'{_y:.1f}', (_b.get_x() + _b.get_width()/2, _y), ha='center',
                    textcoords='offset points', xytext=(0, 3), fontsize=8)
ax.set_xticks(_x); ax.set_xticklabels(EVAL_SETS)
ax.set_ylabel('Accuracy (%)')
ax.legend(); ax.grid(alpha=0.3, axis='y')
plt.tight_layout(); plt.savefig('c14_bench.png', dpi=300, bbox_inches='tight'); plt.show()
torch.cuda.empty_cache(); gc.collect()'''),
]

ABL = [
    md("---\n"
       "## Ablation — bỏ từng khối đề xuất rồi train lại\n"
       "\n"
       "Mỗi khối được thay bằng ánh xạ đồng nhất rồi **train lại từ đầu** với cùng seed,\n"
       "cùng recipe và cùng số epoch như Scenario 2, sau đó chấm trên clean + 4 nhiễu.\n"
       "Baseline là chính `model_s2` ở trên, nên toàn bộ bảng dùng chung một protocol.\n"
       "\n"
       "| khối | mô tả |\n"
       "|---|---|\n"
       "| `tf_block` | Tiny-LLM Transformer (2D-RoPE / GQA / RMSNorm) |\n"
       "| `triplet1` | Triplet Attention |\n"
       "| `res1` | RES_Block (SENet + ECA) |\n"),
    code('''# ===== Cac bien the ablation =====
ABLATION_LAYERS = ['tf_block', 'res1']
ABL_EPOCHS = EPOCHS

def make_ablated(key):
    """Bo dung mot khoi khoi kien truc de xuat, tra ve model chua train."""
    m = build_main()
    if key == 'tf_block':
        m.encoder = nn.ModuleList([])
    elif key == 'res1':
        m.res1 = nn.Identity()
    else:
        raise ValueError(f'khong biet khoi: {key}')
    return m.to(DEVICE)

_full = count_params(model_s2)
print(f'baseline (model_s2): {_full:,} params')
for _k in ABLATION_LAYERS:
    _m = make_ablated(_k)
    _p = count_params(_m)
    with torch.no_grad():
        _o = _m(torch.zeros(2, 3, IMG_SIZE, IMG_SIZE).to(DEVICE))
    print(f'  bo {_k:9s} -> {_p:>8,} params  (-{_full - _p:>7,})  | forward {tuple(_o.shape)} OK')
    del _m
gc.collect(); torch.cuda.empty_cache()'''),
    code('''# ===== Train lai tung bien the roi cham tren clean + 4 nhieu =====
abl_rows, abl_pred = [], {}

def _log_abl(key, m):
    for s in EVAL_SETS:
        pr = predict_arr(m, ARRS[s])
        abl_pred[f'{key}__{s}'] = pr
        abl_rows.append({'variant': key, 'set': s, 'params': count_params(m),
                         'acc': float((pr == labels_arr).mean()),
                         'f1_macro': f1_score(labels_arr, pr, average='macro')})
    print('  -> ' + ' | '.join(f'{s} {(abl_pred[f"{key}__{s}"] == labels_arr).mean()*100:5.2f}'
                               for s in EVAL_SETS))

print('[baseline] dung model_s2 da train o tren')
_log_abl('baseline', model_s2)

for _i, _key in enumerate(ABLATION_LAYERS, 1):
    _ck = f'c14_abl_{_key}.pth'
    set_seed()
    _m = make_ablated(_key)
    if os.path.exists(_ck):
        _m.load_state_dict(torch.load(_ck, map_location=DEVICE))
        print(f'\\n[{_i}/{len(ABLATION_LAYERS)}] {_key}: co ckpt {_ck} -> cham lai diem')
    else:
        print(f'\\n[{_i}/{len(ABLATION_LAYERS)}] bo {_key} | {count_params(_m):,} params '
              f'| train lai {ABL_EPOCHS} epoch')
        set_seed()
        train_model(_m, train_loader2, val_loader2, make_criterion(), _ck, epochs=ABL_EPOCHS)
    _m.eval()
    _log_abl(_key, _m)
    del _m; gc.collect(); torch.cuda.empty_cache()

abl = pd.DataFrame(abl_rows)
abl.to_csv('c14_ablation_results.csv', index=False)
np.savez_compressed('c14_ablation_preds.npz', __labels__=labels_arr, **abl_pred)

abl_piv = abl.pivot(index='variant', columns='set', values='acc').reindex(
    ['baseline'] + ABLATION_LAYERS)[EVAL_SETS] * 100
abl_piv['params'] = [abl[abl.variant == v].params.iloc[0] for v in abl_piv.index]
print()
print(abl_piv.round(2).to_string())'''),
    code('''# ===== McNemar ghep cap tung anh: baseline vs tung bien the =====
from scipy.stats import binomtest

_mrows = []
for _key in ABLATION_LAYERS:
    for _s in EVAL_SETS:
        _ca = abl_pred[f'baseline__{_s}'] == labels_arr
        _cb = abl_pred[f'{_key}__{_s}'] == labels_arr
        _b = int((_ca & ~_cb).sum())      # baseline dung, bien the sai
        _c = int((~_ca & _cb).sum())      # baseline sai, bien the dung
        _p = binomtest(_b, _b + _c, 0.5).pvalue if (_b + _c) > 0 else 1.0
        _mrows.append({'so_sanh': f'baseline vs bo_{_key}', 'set': _s,
                       'gap_pp': (_ca.mean() - _cb.mean()) * 100,
                       'b': _b, 'c': _c, 'p_mcnemar': _p})
abl_mc = pd.DataFrame(_mrows)
abl_mc.to_csv('c14_ablation_mcnemar.csv', index=False)
print(abl_mc.round(4).to_string(index=False))
print()
print('gap_pp > 0 = baseline tot hon => khoi do CO dong gop.')
print('p < 0.05 = chenh lech co y nghia thong ke.')'''),
    code('''# ===== Bieu do ablation =====
_drop = abl_piv[EVAL_SETS].loc[ABLATION_LAYERS].rsub(abl_piv[EVAL_SETS].loc['baseline'], axis=1)
fig, ax = plt.subplots(figsize=(10, max(3, 1.1 * len(ABLATION_LAYERS))))
_y = np.arange(len(ABLATION_LAYERS)); _w = 0.16
for _j, _s in enumerate(EVAL_SETS):
    ax.barh(_y + (_j - 2) * _w, _drop[_s], height=_w, label=_s)
ax.axvline(0, color='black', lw=1)
ax.set_yticks(_y); ax.set_yticklabels([f'bỏ {k}' for k in ABLATION_LAYERS])
ax.set_xlabel('Mức tụt so với baseline (pp) — dương = khối CÓ đóng góp')
ax.legend(fontsize=8, ncol=5); ax.grid(alpha=0.3, axis='x')
plt.tight_layout(); plt.savefig('c14_ablation.png', dpi=300, bbox_inches='tight'); plt.show()
torch.cuda.empty_cache(); gc.collect()'''),
]

TECH = [
    md("---\n"
       "## Ablation từng kỹ thuật LLM — 2D-RoPE · GQA · RMSNorm\n"
       "\n"
       "Ablation ở trên cắt **cả khối** Transformer. Phần này tách riêng **từng kỹ thuật**:\n"
       "mỗi biến thể thay đúng một kỹ thuật bằng phương án tiêu chuẩn tương ứng, giữ nguyên\n"
       "mọi thứ còn lại, rồi train lại từ đầu cùng seed / recipe / epoch.\n"
       "\n"
       "| biến thể | thay gì | bằng gì |\n"
       "|---|---|---|\n"
       "| `mha` | Grouped-Query Attention (4 query / 2 KV head) | Multi-Head Attention chuẩn (4/4) |\n"
       "| `layernorm` | RMSNorm | `nn.LayerNorm` |\n"
       "| `learned_pe` | 2D-RoPE (0 tham số) | positional embedding học được |\n"
       "\n"
       "Cột `params` là phần quan trọng: 2D-RoPE và GQA được chọn vì **tiết kiệm tham số**,\n"
       "nên nếu chúng ngang accuracy với phương án tiêu chuẩn mà nhẹ hơn thì đó chính là đóng góp.\n"),
    code('''# ===== Bien the tung ky thuat =====
TECH_VARIANTS = ['mha', 'layernorm', 'learned_pe']

class _AddPE(nn.Module):
    """Positional embedding hoc duoc, cong vao token truoc khi qua Transformer."""
    def __init__(self, n_tok, dim):
        super().__init__()
        self.pe = nn.Parameter(torch.zeros(1, n_tok, dim))
        nn.init.trunc_normal_(self.pe, std=0.02)
    def forward(self, x):
        return x + self.pe

def make_tech(key):
    """Thay dung mot ky thuat bang phuong an tieu chuan, giu nguyen phan con lai."""
    assert key in ('mha', 'layernorm', 'learned_pe'), f'khong biet: {key}'

    # GQA -> MHA: kv_heads = heads -> groups=1 -> khong chia se key/value
    _kv = TF_HEADS if key == 'mha' else TF_KV_HEADS
    m = RTR_LiteFormer_Tiny(NUM_CLASSES, pretrained=PRETRAINED, kv_heads=_kv)
    m.triplet1 = nn.Identity()          # model de xuat khong co TripletAttention

    if key == 'layernorm':
        for _blk in m.encoder:
            _blk.n1 = nn.LayerNorm(TF_EMBED_DIM)
            _blk.n2 = nn.LayerNorm(TF_EMBED_DIM)
        m.norm = nn.LayerNorm(TF_EMBED_DIM)

    if key == 'learned_pe':
        # cos=1, sin=0 -> apply_rope2d thanh anh xa dong nhat = tat RoPE
        _n = m.rcy.shape[2]
        for _b, _val in [('rcy', 1.0), ('rsy', 0.0), ('rcx', 1.0), ('rsx', 0.0)]:
            m.register_buffer(_b, torch.full_like(getattr(m, _b), _val), persistent=False)
        m.emb_drop = nn.Sequential(_AddPE(_n, TF_EMBED_DIM), nn.Dropout(TF_DROP))

    return m.to(DEVICE)

print(f'de xuat (RoPE + GQA + RMSNorm): {_full:,} params')
for _k in TECH_VARIANTS:
    _m = make_tech(_k)
    _p = count_params(_m)
    with torch.no_grad():
        _o = _m(torch.zeros(2, 3, IMG_SIZE, IMG_SIZE).to(DEVICE))
    print(f'  {_k:11s} -> {_p:>8,} params  ({_p - _full:+8,})  | forward {tuple(_o.shape)} OK')
    del _m
gc.collect(); torch.cuda.empty_cache()'''),
    code('''# ===== Train lai tung bien the ky thuat roi cham =====
tech_rows = []

if 'baseline__clean' not in abl_pred:
    _log_abl('baseline', model_s2)

for _i, _key in enumerate(TECH_VARIANTS, 1):
    _ck = f'c14_tech_{_key}.pth'
    set_seed()
    _m = make_tech(_key)
    if os.path.exists(_ck):
        _m.load_state_dict(torch.load(_ck, map_location=DEVICE))
        print(f'\\n[{_i}/{len(TECH_VARIANTS)}] {_key}: co ckpt {_ck} -> cham lai diem')
    else:
        print(f'\\n[{_i}/{len(TECH_VARIANTS)}] {_key} | {count_params(_m):,} params '
              f'| train lai {ABL_EPOCHS} epoch')
        set_seed()
        train_model(_m, train_loader2, val_loader2, make_criterion(), _ck, epochs=ABL_EPOCHS)
    _m.eval()
    for _s in EVAL_SETS:
        _pr = predict_arr(_m, ARRS[_s])
        abl_pred[f'{_key}__{_s}'] = _pr
        tech_rows.append({'variant': _key, 'set': _s, 'params': count_params(_m),
                          'acc': float((_pr == labels_arr).mean()),
                          'f1_macro': f1_score(labels_arr, _pr, average='macro')})
    print('  -> ' + ' | '.join(f'{_s} {(abl_pred[f"{_key}__{_s}"] == labels_arr).mean()*100:5.2f}'
                               for _s in EVAL_SETS))
    del _m; gc.collect(); torch.cuda.empty_cache()

tech = pd.DataFrame(tech_rows)
tech.to_csv('c14_tech_results.csv', index=False)
np.savez_compressed('c14_ablation_preds.npz', __labels__=labels_arr, **abl_pred)

_base_row = abl[abl.variant == 'baseline'][['set', 'acc', 'params']].assign(variant='de_xuat')
tech_piv = pd.concat([_base_row, tech[['set', 'acc', 'params', 'variant']]]).pivot(
    index='variant', columns='set', values='acc').reindex(['de_xuat'] + TECH_VARIANTS)[EVAL_SETS] * 100
tech_piv['params'] = [_full] + [tech[tech.variant == v].params.iloc[0] for v in TECH_VARIANTS]
tech_piv['d_params'] = tech_piv['params'] - _full
print()
print(tech_piv.round(2).to_string())'''),
    code('''# ===== McNemar: de xuat vs tung bien the ky thuat =====
_trows = []
for _key in TECH_VARIANTS:
    for _s in EVAL_SETS:
        _ca = abl_pred[f'baseline__{_s}'] == labels_arr
        _cb = abl_pred[f'{_key}__{_s}'] == labels_arr
        _b = int((_ca & ~_cb).sum())
        _c = int((~_ca & _cb).sum())
        _p = binomtest(_b, _b + _c, 0.5).pvalue if (_b + _c) > 0 else 1.0
        _trows.append({'so_sanh': f'de_xuat vs {_key}', 'set': _s,
                       'gap_pp': (_ca.mean() - _cb.mean()) * 100,
                       'b': _b, 'c': _c, 'p_mcnemar': _p})
tech_mc = pd.DataFrame(_trows)
tech_mc.to_csv('c14_tech_mcnemar.csv', index=False)
print(tech_mc.round(4).to_string(index=False))
print()
print('gap_pp > 0 = ban de xuat tot hon | p > 0.05 = khong khac biet co y nghia.')
print('Ky thuat "thang" khi: accuracy ngang (p > 0.05) NHUNG dung it tham so hon (d_params > 0).')'''),
]

SANDBOX = [
    md("---\n"
       "## Thử nhanh mức nhiễu\n"
       "\n"
       "Cell dưới chạy độc lập trên **một ảnh** (~1 giây) để xem bốn phép nhiễu trông ra sao.\n"
       "Chỉnh sáu tham số `TRY_*` rồi chạy lại **riêng cell đó**.\n"
       "\n"
       "Đây chỉ để nhìn. Muốn đổi mức nhiễu của benchmark thật thì sửa `BLUR_K` / `DARK_SCALE` /\n"
       "`ISO_INT` / `JPEG_Q` ở cell Config rồi chạy lại từ cell sinh bộ test.\n"),
    code('''# ===== Sandbox: xem dung bo nhieu ma model an (doc lap, ~1 giay) =====
import io as _io, os as _os, math as _math, random as _random
import numpy as _np
import matplotlib.pyplot as _plt
from PIL import Image as _Image
try:
    import albumentations as _A
except ImportError:
    import subprocess as _sp_; _sp_.run(['pip', 'install', '-q', 'albumentations'], check=True)
    import albumentations as _A

TRY_IDX  = 0     # chi so anh trong test set; hoac dat TRY_IMG = ten file de tim theo ten
TRY_IMG  = ''
TRY_ZOOM = 56    # canh manh cat phong to

# Mac dinh = dung y het benchmark (lay tu Config). Doi de THU muc khac -> khi do
# se KHONG con trung ARRS nua, va o duoi se bao ro.
TRY_BLUR_K, TRY_DARK = BLUR_K, DARK_SCALE
TRY_ISO_SHIFT, TRY_ISO_INT = ISO_SHIFT, ISO_INT
TRY_JPEG_Q = JPEG_Q

_samples = ImageFolder(TEST_DIR).samples
_idx = TRY_IDX
if TRY_IMG.strip():
    _want = _os.path.basename(TRY_IMG.strip())
    _idx = next((_k for _k, (_p, _) in enumerate(_samples) if _os.path.basename(_p) == _want), None)
    assert _idx is not None, f'khong thay anh {_want!r} trong test set'
_sp, _lb = _samples[_idx]
_b0 = _np.array(_Image.open(_sp).convert('RGB').resize((IMG_SIZE, IMG_SIZE), _Image.BILINEAR))

def _jpeg(img, q):
    _buf = _io.BytesIO()
    _Image.fromarray(img).save(_buf, format='JPEG', quality=q)
    return _np.array(_Image.open(_buf).convert('RGB'))

# SEED Y HET cell sinh bo test: 20_000+i truoc blur, 10_000+i truoc ISO.
# Nho vay mang sinh ra o day trung TUNG PIXEL voi cai model an.
_bl = _A.GaussianBlur(blur_limit=(TRY_BLUR_K, TRY_BLUR_K), p=1.0)
_is = _A.ISONoise(color_shift=(TRY_ISO_SHIFT, TRY_ISO_SHIFT),
                  intensity=(TRY_ISO_INT, TRY_ISO_INT), p=1.0)
_random.seed(20_000 + _idx); _np.random.seed(20_000 + _idx)
if hasattr(_bl, 'set_random_seed'):
    try: _bl.set_random_seed(20_000 + _idx)
    except Exception: pass
_blur = _bl(image=_b0)['image']
_random.seed(10_000 + _idx); _np.random.seed(10_000 + _idx)
if hasattr(_is, 'set_random_seed'):
    try: _is.set_random_seed(10_000 + _idx)
    except Exception: pass
_noise = _is(image=_b0)['image']

_try = {'clean': _b0,
        'blur2': _blur,
        'dark': _np.clip(_b0.astype(_np.float32) * TRY_DARK, 0, 255).astype(_np.uint8),
        'noise': _noise,
        'jpeg': _jpeg(_b0, TRY_JPEG_Q)}
_lab = {'clean': 'clean', 'blur2': f'blur k={TRY_BLUR_K}', 'dark': f'dark x{TRY_DARK}',
        'noise': f'ISO {TRY_ISO_INT}', 'jpeg': f'JPEG q={TRY_JPEG_Q}'}

fig, axes = _plt.subplots(2, len(_try), figsize=(2.6 * len(_try), 5.5), squeeze=False)
_zc, _zh = IMG_SIZE // 2, TRY_ZOOM // 2
for _c, (_k, _ar) in enumerate(_try.items()):
    axes[0][_c].imshow(_ar)
    axes[0][_c].set_title(_lab[_k], fontsize=11, fontweight='bold')
    axes[1][_c].imshow(_ar[_zc - _zh:_zc + _zh, _zc - _zh:_zc + _zh], interpolation='nearest')
    for _r in (0, 1):
        axes[_r][_c].set_xticks([]); axes[_r][_c].set_yticks([])
axes[0][0].set_ylabel('toan anh', fontsize=10)
axes[1][0].set_ylabel(f'cat {TRY_ZOOM}x{TRY_ZOOM}', fontsize=10)
_plt.tight_layout(); _plt.show()

print(f'anh #{_idx}: {_os.path.basename(_sp)}')
for _k, _ar in _try.items():
    if _k == 'clean':
        continue
    _d = _ar.astype(_np.float32) - _b0.astype(_np.float32)
    _mse = float((_d ** 2).mean())
    _ps = 10 * _math.log10(255.0 ** 2 / _mse) if _mse > 0 else float('inf')
    print(f'  {_lab[_k]:14s} sai khac TB {_np.abs(_d).mean():5.2f}/255 '
          f'| {(_np.abs(_d) > 1).mean()*100:5.1f}% pixel doi | PSNR {_ps:5.1f} dB')

# Doi chieu: neu da chay cell sinh bo test roi thi phai TRUNG TUNG PIXEL
if 'ARRS' in globals():
    _same = {_k: bool(_np.array_equal(_v, ARRS[_k][_idx])) for _k, _v in _try.items()}
    print()
    print('Doi chieu voi bo test that (ARRS):', _same)
    print('  True het = day dung tung pixel cai model an.')
    if not all(_same.values()):
        print('  Co False = ban da doi TRY_* khac Config -> dang xem muc nhieu KHAC benchmark.')
else:
    print()
    print('(Chua chay cell sinh bo test nen chua doi chieu duoc — nhung seed dat y het')
    print(' nen mang o day se trung tung pixel voi ARRS khi TRY_* = gia tri o Config.)')'''),
]

assert "c14_results.csv" in get_src(cells[17]), "Cell 17 khong phai bang so sanh S1/S2?"
cells = cells[:18] + BENCH + cells[18:] + ABL + TECH

# sandbox nam ngay sau Config (cell 3) — chay duoc ma khong can train gi truoc
assert get_src(cells[3]).lstrip().startswith("# Config"), "cell 3 khong phai Config?"
cells = cells[:4] + SANDBOX + cells[4:]

nb["cells"] = cells
with open(OUT, "w", encoding="utf8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print(f"Wrote {OUT} | {len(cells)} cells (template 32 -> bo A2 2 cell, them {len(BENCH)} cell bench)")
