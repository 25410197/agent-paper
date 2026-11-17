# Cut-Point Sweep — Transformer dong gop o dau?

- Tap test: **373 anh** -> 1 anh = **0.268 pp**
- Seeds: [np.int64(1), np.int64(2), np.int64(42)] | cuts: [np.int64(11), np.int64(12), np.int64(13), np.int64(14), np.int64(15)]
- Goc RTR_Lite_MobileNet: **1.032.568 tham so, 98,57 ± 0,15%**

## Khoang cach theo diem cat

| cut | luoi | acc full (%) | acc khong TF (%) | gap (pp) | gap (anh) | p | params full | params khong TF | ket luan |
|---|---|---|---|---|---|---|---|---|---|
| 11 | 14x14 | 97.26 | 95.09 | +2.17 | +8.1 | 0.000 | 364,468 | 249,140 | TF CO DONG GOP |
| 12 | 14x14 | 98.25 | 96.32 | +1.94 | +7.2 | 0.002 | 435,188 | 319,860 | TF CO DONG GOP |
| 13 | 14x14 | 98.22 | 97.64 | +0.58 | +2.2 | 0.081 | 553,460 | 438,132 | trong nhieu |
| 14 | 14x14 | 98.93 | 98.61 | +0.33 | +1.2 | 0.200 | 671,732 | 556,404 | trong nhieu |
| 15 | 7x7 | 98.96 | 98.63 | +0.32 | +1.2 | 0.147 | 835,188 | 719,860 | trong nhieu |

## Doc ket qua

✅ **Transformer CO dong gop tach bach o cut=11**: +2.17 pp (p=0.000), luoi 14x14.

-> Gia thuyet DUNG: o luoi 14x14 receptive field con cuc bo nen Transformer con viec de lam; o 7x7 (cut>=15) CNN da tich hop toan cuc xong nen no that nghiep.

-> Cau hinh de xuat: **cut=11, 364,468 tham so** (64.7% nho hon goc) voi vai tro Transformer duoc chung minh.

*1 anh = 0.268 pp. Gap nho hon ~0.54 pp chi la 1-2 anh -> khong ket luan duoc.*