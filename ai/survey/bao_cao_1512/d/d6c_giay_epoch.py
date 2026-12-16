# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): đọc median_sec_per_epoch trong result.json của lần chạy dò tham số (máy nhóm, repo nộp)
để đối chiếu Bảng 2.38, 2.39. Chỉ đọc. Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d6c_giay_epoch.py <thư mục log> <nhãn>"""
import json, sys
from pathlib import Path
RP = Path(__file__).resolve().parents[4] / "results"
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d6c_giay_epoch_{nhan}.log", "w", encoding="utf-8")
mau = ["n5/val_sweep_20261010/val_lightgcn_l2-1e-03_s1", "n5/final_20261009/lightgcn_l2-1e-03_s2", "n5/final_20261009/lightgcn_l2-1e-03_s3",
       "n5/val_sweep_20261010/val_rgcn_lr-1e-03_s1", "n5/final_20261009/rgcn_lr-1e-03_s2", "n5/final_20261009/rgcn_lr-1e-03_s3",
       "cakg/val_sweep_20261014/val_cakg_lam1-1e-01_s1", "cakg/final_20261015/cakg_lam1-1e-01_s2", "cakg/final_20261015/cakg_lam1-1e-01_s3",
       "cakg/val_sweep_v2_20261016/val_v2_A_lens_gate_s1", "cakg/val_sweep_v2seeds_20261016/val_v2_A_lens_gate_s2",
       "cakg/val_sweep_v2seeds_20261016/val_v2_A_lens_gate_s3",
       "cakg/val_sweep_20261014/val_kgat_lr-1e-03_s1", "cakg/final_20261015/kgat_lr-1e-03_s2", "cakg/final_20261015/kgat_lr-1e-03_s3",
       "cakg/val_sweep_20261014/val_kgat_lr-1e-04_s1"]
for m in mau:
    f = RP / m / "result.json"
    if f.exists():
        r = json.loads(f.read_text(encoding="utf-8"))
        print(f"{m:55s} median_sec_per_epoch = {r.get('median_sec_per_epoch')}", file=LOG)
    else:
        print(f"{m:55s} (không có file)", file=LOG)
LOG.close()
