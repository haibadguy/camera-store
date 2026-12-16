# -*- coding: utf-8 -*-
"""Phiên D, tiếp (16/12/2026): tái lập Bảng 2.31 (test lần 1, 15/10/2026). Chép phần (b1), (b2) của
ai/survey/redteam/redteam_cakg_lan1_b.py (repo nộp), chỉ cho tập test và các mô hình của Bảng 2.31.
Script gốc chỉ ĐỌC mảng đã lưu (không nạp mô hình): users, top20_full, rank_full của lần chấm test 15/10/2026 ở
E:\\DATN\\camera-store\\results\\cakg\\test_final_20261015 (chỉ đọc). Dữ liệu (train, loại sản phẩm, ngàm, H) đọc qua
mã và ai/data của E:\\DATN\\camera-store-nop. Không ghi file nào ngoài log.
Log gốc để so: E:\\DATN\\camera-store\\ai\\data\\survey\\redteam\\run_redteam_cakg_b_20261015_lan1.log (mục test).
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d11_bang_2_31.py <thư mục log> <nhãn>"""
import csv, hashlib, sys
from pathlib import Path
import numpy as np
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "ai" / "pipeline"))
import cakg_model as CK  # noqa: E402
import common_05 as C    # noqa: E402
TESTDIR = Path(r"E:\DATN\camera-store\results\cakg\test_final_20261015")
PRE, Q = "truoc_mat_na", "mat_na_qd49"
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d11_bang_2_31_{nhan}.log", "w", encoding="utf-8")
log = lambda s: print(s, file=LOG, flush=True)
log(f"dữ liệu: {C.DATA_DIR}; mảng: {TESTDIR}")
train = C.load_train()
item_type = C.load_item_type()
bodies = C.build_train_bodies(train, None, item_type)
with open(C.DATA_DIR / "kg" / "item_attributes.csv", encoding="utf-8") as f:
    mount = {int(r["iid"]): r["mount"] for r in csv.DictReader(f)}
H = CK.build_h()
in_h = np.zeros(C.N_ITEMS, bool)
in_h[list(H.item_loc)] = True
pos = C.load_pos("test")
log(f"người có thân: {len(bodies)}")
for nm in ("cakg_s1", "cakg_s2", "cakg_s3", "lightgcn_s1", "lightgcn_s2", "lightgcn_s3"):
    for br in (PRE,):
        fs = [TESTDIR / nm / f"test_{br}_{k}.npy" for k in ("users", "top20_full", "rank_full")]
        log(f"  {nm} mảng sha256: " + ", ".join(hashlib.sha256(f.read_bytes()).hexdigest()[:12] for f in fs))
        users = np.load(fs[0]); top = np.load(fs[1])[:, :10]; rank = np.load(fs[2])
        b = np.array([u in bodies for u in users.tolist()])
        t = item_type[top[b]]
        same = tot = 0
        for r in np.flatnonzero(b):
            um = {mount[x] for x in bodies[int(users[r])]}
            for i in top[r].tolist():
                if item_type[i] == 0:
                    tot += 1
                    same += mount[i] in um
        ph = in_h[np.array([pos[int(u)] for u in users[b].tolist()])]
        hb = (rank[b] <= 10).astype(float)
        log(f"  {nm:<12} {br:<13} người có thân {int(b.sum()):,}: top-10 thân {(t == 0).sum(1).mean():.2f} ống "
            f"{(t == 1).sum(1).mean():.2f} phụ kiện {(t == 2).sum(1).mean():.2f} khác {(t == 3).sum(1).mean():.2f}"
            f" | thân cùng ngàm {same}/{tot} = {same / max(tot, 1):.3f} | R@10 người có thân {hb.mean():.5f}")
pb = item_type[np.array([pos[u] for u in sorted(bodies)])]
log(f"  item test của người có thân: thân {(pb == 0).sum()}, ống {(pb == 1).sum()}, phụ kiện {(pb == 2).sum()}, khác {(pb == 3).sum()}")
LOG.close()
