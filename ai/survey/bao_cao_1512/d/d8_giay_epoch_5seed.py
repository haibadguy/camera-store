# -*- coding: utf-8 -*-
"""Phiên D, tiếp (16/12/2026): giây mỗi epoch, epoch tốt nhất, epoch đã chạy của cấu hình đã chọn trong lần
đánh giá 5 seed (máy nhóm), đọc result.json ở E:\\DATN\\camera-store\\results (chỉ đọc), cho Bảng 2.38, 2.39.
R-GCN seed 1–3 và LightGCN seed 2–3 của lần đánh giá 5 seed là mô hình giữ từ lần chạy dò tham số (Bảng 2.17).
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d8_giay_epoch_5seed.py <thư mục log> <nhãn>"""
import json, sys
from pathlib import Path
R = Path(r"E:\DATN\camera-store\results")
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d8_giay_epoch_5seed_{nhan}.log", "w", encoding="utf-8")
p = lambda *a: print(*a, file=LOG)
runs = {
 "LightGCN đối chứng (l2 1e-3)": ["v3/s1_20261106/lightgcn_l2-1e-03_s1"] + [f"v3/s25_20261106/lightgcn_l2-1e-03_s{s}" for s in range(2, 6)],
 "CaKG-Rec biến thể A (λ1 0,1)": ["v3/s1_20261106/cakg_v2A_lam1-1e-01_s1"] + [f"v3/s25_20261106/cakg_v2A_lam1-1e-01_s{s}" for s in range(2, 6)],
 "KGAT (lr 1e-4)": ["v3/s1_20261106/kgat_lr-1e-04_s1"] + [f"v3/s25_20261106/kgat_lr-1e-04_s{s}" for s in range(2, 6)],
 "R-GCN (lr 1e-3)": ["n5/val_sweep_20261010/val_rgcn_lr-1e-03_s1", "n5/final_20261009/rgcn_lr-1e-03_s2",
                     "n5/final_20261009/rgcn_lr-1e-03_s3", "v3/s25_20261106/rgcn_lr-1e-03_s4", "v3/s25_20261106/rgcn_lr-1e-03_s5"],
}
for ten, ds in runs.items():
    p(f"== {ten}")
    gt = []
    for d in ds:
        f = R / d / "result.json"
        if not f.exists():
            p(f"   {d}: không có result.json"); continue
        r = json.loads(f.read_text(encoding="utf-8"))
        g = r.get("median_sec_per_epoch")
        gt.append(g)
        p(f"   {d}: median_sec_per_epoch={g} best_epoch={r.get('best_epoch')} epochs_run={r.get('epochs_run')} "
          f"max_epochs={r.get('max_epochs', r.get('config', {}).get('epochs') if isinstance(r.get('config'), dict) else None)}")
    gt = [x for x in gt if isinstance(x, (int, float))]
    if gt:
        p(f"   khoảng 5 seed: {min(gt):.2f}–{max(gt):.2f}; seed 1: {gt[0]:.2f}")
LOG.close()
