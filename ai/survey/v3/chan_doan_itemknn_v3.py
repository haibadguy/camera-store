"""
chan_doan_itemknn_v3.py -- Vì sao ItemKNN (k = 400) tụt từ val sang test nhiều hơn mô hình khác (12/11/2026). CHỈ ĐO,
không sửa cách chấm, không đổi số test đã báo. Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 11.1.
CHẠY BẰNG VENV RECBOLE (E:\\DATN\\venvs\\recbole).

Ví dụ: u có train {A, B}. ItemKNN giữ cho mỗi sản phẩm X đúng k = 400 láng giềng giống X nhất (cosine trên train);
điểm(u, X) = W[A, X] + W[B, X], với W[h, X] > 0 chỉ khi h là láng giềng của X. A, B đều không là láng giềng của X ->
điểm 0 -> X hòa với mọi ứng viên điểm 0 khác, hạng theo khóa hòa π gần như ngẫu nhiên.

Các bước:
  1. Dựng lại điểm, KHÔNG nạp checkpoint 2,5 GB: cấu hình RecBole = config_used.json lần k = 400 (so từng khóa),
     W = ComputeSimilarity của RecBole 1.2.1 trên train, điểm = hàng của X_train·W (= pred_mat của ItemKNN).
     Kiểm: train RecBole (đổi mã) = C.load_train(); hạng + n_tie tính lại bằng eval_05.full_rank TRÙNG TUYỆT ĐỐI mảng đã
     lưu ở val và test (b8). Không trùng -> EXIT 3, không báo số.
  2. Từng người, val và test: điểm 0, hòa, số ứng viên điểm > 0, nguyên nhân điểm 0 (không đồng xuất hiện / bị cắt k /
     item lạnh), chỉ số theo nhóm điểm 0 cho ItemKNN, LightGCN s1, Popularity; phân rã phần tụt.
  3. Khoảng cách thời gian (phan_tich/test_vs_val): chỉ số theo ngăn khoảng cách, chuẩn hóa trực tiếp.
  4. Đo phụ (không phải cách chấm): test khi lịch sử có thêm item val.
Đầu ra: results/v3/chan_doan_itemknn_<nhãn>/ (run_<thời điểm>.log, ket_qua_<thời điểm>.json / .md).
Chạy (từ camera-store-test, nên chạy bằng chay\\b10_chan_doan_itemknn.bat):
  E:\\DATN\\venvs\\recbole\\Scripts\\python.exe -B ai/survey/v3/chan_doan_itemknn_v3.py --label 20261112
"""
import argparse
import faulthandler
import functools
import gc
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
import tomllib
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SRC = Path(r"E:\DATN\camera-store")
DATA_SRC = SRC / "ai" / "data" / "recbole"
DATASET = "camera_loo"
FIN = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))["itemknn"]
REPO = Path(FIN.get("repo", SRC))
IK = ROOT / "results" / "v3" / "test_itemknn_20261111"          # mảng đã chấm (b8)
PT = Path(r"E:\DATN\phan_tich\test_vs_val\phan_tich_test_vs_val.py")
LG_VAL = SRC / "results" / "v3" / "s1_20261106" / "lightgcn_l2-1e-03_s1"
LG_TEST = ROOT / "results" / "v3" / "test_lightgcn_20261107_lan1" / "lightgcn_s1"
POP_VAL = SRC / "results" / "n5" / "finalcheck_val_20261009_lan3" / "pop"
POP_TEST = SRC / "results" / "n5" / "test_final_20261009" / "pop"
SKIP_KEYS = {"checkpoint_dir", "log_root"}
EDGES = [1, 7, 30, 90, 365]                                      # ngày
BIN_NAMES = ["<1", "1–7", "7–30", "30–90", "90–365", "≥365"]
BATCH = 256


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def strv(v):
    return v if isinstance(v, (int, float, str, bool, list, dict, type(None))) else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()

    def git(*x):
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True)
    me = Path(__file__).resolve()
    gst = {"commit": git("rev-parse", "HEAD").stdout.strip(),
           "dirty": bool(git("status", "--porcelain", "--untracked-files=no").stdout.strip()),
           "script_tracked": git("ls-files", "--error-unmatch", str(me)).returncode == 0}
    if (gst["dirty"] or not gst["script_tracked"]) and not a.allow_dirty:
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({gst}).")
        sys.exit(2)
    out = ROOT / "results" / "v3" / f"chan_doan_itemknn_{a.label}"
    out.mkdir(parents=True, exist_ok=True)
    tag = time.strftime("%Y%m%d_%H%M%S")
    lf = open(out / f"run_{tag}.log", "x", encoding="utf-8")
    ff = open(out / f"faulthandler_{tag}.txt", "x", encoding="utf-8")
    faulthandler.enable(file=ff, all_threads=True)

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    import numpy as np
    import scipy.sparse as sps
    import torch
    torch.set_num_threads(2)
    import recbole
    from recbole.config import Config
    from recbole.data import create_dataset, data_preparation
    from recbole.model.general_recommender.itemknn import ComputeSimilarity
    from recbole.utils import init_seed
    sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
    import common_05 as C
    import eval_05 as E
    dev = E.DEVICE
    log(f"chan_doan_itemknn_v3 | clone git {gst} | RecBole {recbole.__version__} torch {torch.__version__} numpy "
        f"{np.__version__} | {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'} | script sha256 "
        f"{sha256(me)[:12]} | k chốt {FIN['k']} ({REPO.as_posix()}/{FIN['run_dir']})")

    # ---- 1. dựng lại điểm --------------------------------------------------------------------------------------
    rd = REPO / FIN["run_dir"]
    cu = json.loads((rd / "config_used.json").read_text(encoding="utf-8"))
    assert cu["recbole"] == recbole.__version__ and cu["torch"] == torch.__version__, (cu["recbole"], cu["torch"])
    inputs = {p.name: sha256(p) for p in sorted((DATA_SRC / DATASET).glob(f"{DATASET}.*"))}
    assert inputs == cu["inputs_sha256"], "dữ liệu RecBole khác lần chạy k chốt"
    cfg = {   # = cham_test_itemknn_v3.py (= run_recbole.py ItemKNN --epochs 1 --group-eval), chỉ đổi thư mục ghi
        "data_path": str(DATA_SRC), "benchmark_filename": ["train", "valid", "test"],
        "USER_ID_FIELD": "user_id", "ITEM_ID_FIELD": "item_id", "TIME_FIELD": None, "RATING_FIELD": None,
        "load_col": {"inter": ["user_id", "item_id"]},
        "user_inter_num_interval": "[0,inf)", "item_inter_num_interval": "[0,inf)", "rm_dup_inter": None,
        "filter_inter_by_user_or_item": False,
        "eval_args": {"group_by": "user", "order": "RO", "split": {"RS": [0.8, 0.1, 0.1]}, "mode": "full"},
        "metrics": ["Recall", "NDCG", "Hit"], "topk": [5, 10, 20], "valid_metric": "NDCG@20",
        "metric_decimal_place": 8, "eval_batch_size": 4096,
        "epochs": 1, "train_batch_size": 2048, "learner": "adam",
        "learning_rate": 1e-3, "train_neg_sample_args": {"distribution": "uniform", "sample_num": 1,
                                                         "dynamic": False, "candidate_num": 0},
        "eval_step": 1, "stopping_step": 4,
        "seed": 1, "reproducibility": True, "device": "cuda" if torch.cuda.is_available() else "cpu",
        "checkpoint_dir": str(out / "ckpt_khong_dung"), "log_root": str(out / "recbole_log") + "/",
        "show_progress": False, "save_dataset": False, "save_dataloaders": False, "log_wandb": False,
        "k": FIN["k"], "shrink": FIN["shrink"],
    }
    config = Config(model="ItemKNN", dataset=DATASET, config_dict=cfg)
    init_seed(config["seed"], config["reproducibility"])
    now = {k: strv(v) for k, v in config.final_config_dict.items()}
    diff = sorted(k for k in set(now) | set(cu["config"]) if k not in SKIP_KEYS and json.dumps(now.get(k), default=str)
                  != json.dumps(cu["config"].get(k), default=str))
    assert not diff, f"cấu hình RecBole khác lần chạy: {[(k, now.get(k), cu['config'].get(k)) for k in diff]}"
    log(f"1. Cấu hình RecBole trùng config_used.json ({len(now)} khóa, trừ {sorted(SKIP_KEYS)}); dữ liệu {len(inputs)} "
        f"file khớp sha256")
    t0 = time.time()
    dataset = create_dataset(config)
    train_data, valid_data, test_data = data_preparation(config, dataset)
    Xrb = train_data._dataset.inter_matrix(form="csr").astype(np.float32)        # = ItemKNN.__init__
    u_tok, i_tok = dataset.field2token_id["user_id"], dataset.field2token_id["item_id"]
    u_map = np.array([u_tok[str(u)] for u in range(C.N_USERS)], dtype=np.int64)
    i_map = np.array([i_tok[str(i)] for i in range(C.N_ITEMS)], dtype=np.int64)
    _, W = ComputeSimilarity(Xrb, topk=config["k"], shrink=config["shrink"],
                             method=config["knn_method"]).compute_similarity()
    del dataset, train_data, valid_data, test_data
    gc.collect()
    Wr = W.tocsr()
    log(f"  W: {W.shape}, {W.nnz:,} phần tử khác 0 (k = {config['k']}, {config['knn_method']}) | dựng {time.time() - t0:.0f}s")
    train = C.load_train()
    rows = np.repeat(np.arange(C.N_USERS), [len(train.get(u, ())) for u in range(C.N_USERS)])
    cols = np.concatenate([sorted(train.get(u, ())) for u in range(C.N_USERS)]).astype(np.int64)
    Xg = sps.csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(C.N_USERS, C.N_ITEMS))
    assert (Xrb[u_map][:, i_map] != Xg).nnz == 0, "train RecBole (đổi mã) khác C.load_train()"
    log(f"  train RecBole đổi mã = C.load_train() ({Xg.nnz:,} tương tác)")
    deg = np.asarray(Xg.sum(0)).ravel()               # số lượt train của từng sản phẩm

    def rows_rb(uids, extra=None):
        """Hàng X_train (mã RecBole) của uids; extra: mã nhóm của 1 sản phẩm thêm vào lịch sử từng người (đo phụ)."""
        Xb = Xrb[u_map[uids]]
        if extra is not None:
            Xb = (Xb + sps.csr_matrix((np.ones(len(uids), np.float32), (np.arange(len(uids)), i_map[extra])),
                                      shape=Xb.shape)).tocsr()
            assert Xb.max() == 1
        return Xb

    def scores_np(uids, extra=None):
        return np.asarray((rows_rb(uids, extra) @ Wr).todense())[:, i_map]

    def score_batch(uids):                       # = full_sort_predict: hàng pred_mat = X·W, đổi cột sang mã nhóm
        return torch.as_tensor(scores_np(uids.cpu().numpy()), device=uids.device)

    full_rank = functools.partial(E.full_rank, batch=BATCH, device=dev)
    pi = E.tie_keys()
    saved = {"val": (IK / "val", "val_"), "test": (IK / "itemknn", "test_truoc_mat_na_")}
    sp, st = {}, {}
    for nm in ("val", "test"):
        sp[nm] = E.load_eval_split(nm, train)
        d, pre = saved[nm]
        assert np.array_equal(np.load(d / f"{pre}users.npy"), sp[nm].users)
        t = time.time()
        fr = full_rank(score_batch, sp[nm], pi)
        r_old, t_old = np.load(d / f"{pre}rank_full.npy"), np.load(d / f"{pre}n_tie_full.npy")
        n_r, n_t = int((fr["rank"] != r_old).sum()), int((fr["n_tie"] != t_old).sum())
        log(f"  {nm}: hạng tính lại khác mảng đã lưu ở {n_r} người, n_tie khác ở {n_t} người ({time.time() - t:.0f}s)")
        if n_r or n_t:
            log("DỪNG: điểm dựng lại không trùng điểm đã chấm -> không báo số nào (EXIT 3).")
            lf.close()
            sys.exit(3)
        st[nm] = {"rank": fr["rank"], "n_tie": fr["n_tie"]}
    log("  ĐẠT: hạng + n_tie trùng tuyệt đối mảng b8 ở val và test -> điểm dựng lại là điểm đã chấm")

    # ---- 2. đo từng người ------------------------------------------------------------------------------------
    def per_user(s, extra=None, need_rank=False):
        """điểm item cần đoán, số ứng viên điểm > 0 (và hạng theo quy tắc π nếu need_rank, cho đo phụ)."""
        n = len(s.users)
        sc, npos, rk = np.zeros(n, np.float32), np.zeros(n, np.int64), np.zeros(n, np.int64)
        for b0 in range(0, n, 512):
            b1 = min(b0 + 512, n)
            S = scores_np(s.users[b0:b1], None if extra is None else extra[b0:b1])
            cand = np.ones_like(S, dtype=bool)
            rr = np.repeat(np.arange(b1 - b0), np.diff(s.excl_ptr[b0:b1 + 1]))
            cand[rr, s.excl_col[s.excl_ptr[b0]:s.excl_ptr[b1]]] = False
            ar = np.arange(b1 - b0)
            p = s.pos[b0:b1]
            assert cand[ar, p].all()
            sp_ = S[ar, p]
            sc[b0:b1] = sp_
            npos[b0:b1] = ((S > 0) & cand).sum(1)
            if need_rank:
                better = ((S > sp_[:, None]) & cand).sum(1)
                eq = (S == sp_[:, None]) & cand
                eq[ar, p] = False
                before = (eq & (pi[None, :] < pi[p][:, None])).sum(1)
                rk[b0:b1] = 1 + better + before
        return sc, npos, rk

    t = time.time()
    for nm in ("val", "test"):
        st[nm]["score"], st[nm]["npos"], _ = per_user(sp[nm])
    vpos = C.load_pos("val")
    val_item = np.array([vpos[u] for u in sp["test"].users.tolist()], dtype=np.int64)
    sc_a, npos_a, rk_a = per_user(sp["test"], extra=val_item, need_rank=True)
    log(f"2. Điểm item cần đoán + số ứng viên điểm > 0 (val, test, test có thêm item val): {time.time() - t:.0f}s")

    spec = importlib.util.spec_from_file_location("ptvv", PT)
    PV = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(PV)
    D = PV.load_data(log)
    assert np.array_equal(D["val"], sp["val"].pos) and np.array_equal(D["test"], sp["test"].pos)
    assert np.array_equal(sp["val"].users, np.arange(C.N_USERS)) and np.array_equal(sp["test"].users, np.arange(C.N_USERS))
    assert (D["X"] != Xg).nnz == 0, "ma trận train của phan_tich khác C.load_train()"
    con = PV.connectivity(D, log)
    log(f"  phan_tich_test_vs_val.py sha256 {sha256(PT)[:12]} (load_data, connectivity)")

    def ndcg20(r):
        return np.where(r <= 20, 1.0 / np.log2(r + 1.0), 0.0)

    def rec10(r):
        return (r <= 10).astype(float)

    others = {}
    for nm, d, pre in (("LightGCN s1|val", LG_VAL, "val_"), ("LightGCN s1|test", LG_TEST, "test_truoc_mat_na_"),
                       ("Popularity|val", POP_VAL, ""), ("Popularity|test", POP_TEST, "")):
        assert np.array_equal(np.load(d / f"{pre}users.npy"), np.arange(C.N_USERS)), d
        others[nm] = np.load(d / f"{pre}rank_full.npy")
    models = ("ItemKNN", "LightGCN s1", "Popularity")

    def rank_of(m, nm):
        return st[nm]["rank"] if m == "ItemKNN" else others[f"{m}|{nm}"]

    res = {"kiem": {"rank_n_tie_trung_mang_b8": True, "k": FIN["k"], "W_nnz": int(W.nnz)}, "split": {}}
    L = []
    for nm in ("val", "test"):
        s, r = st[nm], st[nm]["rank"]
        z = s["score"] == 0
        k_c = con[nm][0]
        cold = deg[sp[nm].pos] == 0
        g = {"n_users": int(len(r)),
             "ty_le_hoa": float((s["n_tie"] > 0).mean()), "ty_le_diem_0": float(z.mean()),
             "ty_le_hoa_diem_duong": float(((s["n_tie"] > 0) & ~z).mean()),
             "diem_0_khong_dong_xuat_hien": float((z & (k_c == 0)).mean()),
             "diem_0_bi_cat_k": float((z & (k_c > 0)).mean()),
             "diem_0_item_lanh": float((z & cold).mean()), "item_lanh": float(cold.mean()),
             "kiem_k0_suy_ra_diem0": bool(np.all(z[k_c == 0])),
             "diem_0_trung_vi_n_tie": float(np.median(s["n_tie"][z])) if z.any() else None,
             "diem_0_trung_vi_hang": float(np.median(r[z])) if z.any() else None,
             "diem_0_ty_le_vao_top10": float((r[z] <= 10).mean()) if z.any() else None,
             "ung_vien_diem_duong_trung_vi": float(np.median(s["npos"])),
             "ty_le_duoi_10_ung_vien_duong": float((s["npos"] < 10).mean()),
             "ty_le_duoi_20_ung_vien_duong": float((s["npos"] < 20).mean())}
        g["theo_nhom"] = {}
        for m in models:
            rm = rank_of(m, nm)
            g["theo_nhom"][m] = {lab: {"n": int(msk.sum()), "ndcg@20": float(ndcg20(rm[msk]).mean()),
                                       "recall@10": float(rec10(rm[msk]).mean())}
                                 for lab, msk in (("tat_ca", np.ones_like(z)), ("diem_0", z), ("diem_duong", ~z))}
        res["split"][nm] = g
        log(f"\n  [{nm}] {len(r):,} người: hòa điểm {g['ty_le_hoa']:.4f} | điểm 0 {g['ty_le_diem_0']:.4f} (không đồng "
            f"xuất hiện {g['diem_0_khong_dong_xuat_hien']:.4f}, bị cắt k {g['diem_0_bi_cat_k']:.4f}; item lạnh "
            f"{g['diem_0_item_lanh']:.4f}) | hòa mà điểm > 0 {g['ty_le_hoa_diem_duong']:.4f} | kiểm k(u, t) = 0 => điểm 0: "
            f"{'ĐÚNG' if g['kiem_k0_suy_ra_diem0'] else 'SAI'}")
        log(f"    điểm 0: trung vị số ứng viên cùng hòa {g['diem_0_trung_vi_n_tie']:,.0f}, trung vị hạng "
            f"{g['diem_0_trung_vi_hang']:,.0f}, vào top-10 {g['diem_0_ty_le_vao_top10']:.4f} | ứng viên điểm > 0: trung vị "
            f"{g['ung_vien_diem_duong_trung_vi']:,.0f}, người dưới 10 / 20: {g['ty_le_duoi_10_ung_vien_duong']:.4f} / "
            f"{g['ty_le_duoi_20_ung_vien_duong']:.4f}")
        for m in models:
            x = g["theo_nhom"][m]
            log(f"    {m:<12} NDCG@20 tất cả {x['tat_ca']['ndcg@20']:.5f} | điểm 0 (ItemKNN) {x['diem_0']['ndcg@20']:.5f} | "
                f"điểm > 0 {x['diem_duong']['ndcg@20']:.5f} || R@10 {x['tat_ca']['recall@10']:.5f} | "
                f"{x['diem_0']['recall@10']:.5f} | {x['diem_duong']['recall@10']:.5f}")

    log("\n  Phân rã phần tụt val -> test theo nhóm điểm 0 của ItemKNN (NDCG@20; trung bình hai chiều):")
    res["phan_ra_diem_0"] = {}
    p0v, p0t = res["split"]["val"]["ty_le_diem_0"], res["split"]["test"]["ty_le_diem_0"]
    for m in models:
        gv, gt = res["split"]["val"]["theo_nhom"][m], res["split"]["test"]["theo_nhom"][m]
        nv, nt = gv["tat_ca"]["ndcg@20"], gt["tat_ca"]["ndcg@20"]
        fwd = p0v * gt["diem_0"]["ndcg@20"] + (1 - p0v) * gt["diem_duong"]["ndcg@20"] - nt
        rev = nv - (p0t * gv["diem_0"]["ndcg@20"] + (1 - p0t) * gv["diem_duong"]["ndcg@20"])
        part = (fwd + rev) / 2
        res["phan_ra_diem_0"][m] = {"val": nv, "test": nt, "tut": nv - nt, "do_ty_le_diem_0": part,
                                    "phan_tram": part / (nv - nt) if nv != nt else None, "xuoi": fwd, "nguoc": rev}
        log(f"    {m:<12} val {nv:.5f} -> test {nt:.5f} (tụt {nv - nt:.5f}, {(nv - nt) / nv:.1%}); do tỉ lệ điểm 0 "
            f"tăng {p0v:.4f} -> {p0t:.4f}: {part:.5f} ({part / (nv - nt):.1%} phần tụt; xuôi {fwd:.5f}, ngược {rev:.5f})")

    # ---- 3. khoảng cách thời gian ------------------------------------------------------------------------------
    DAY = PV.DAY
    gaps = {"val": (D["ts_v"] - D["ts_last"]) / DAY, "test": (D["ts_t"] - D["ts_last"]) / DAY}
    gap_vt = (D["ts_t"] - D["ts_v"]) / DAY
    res["khoang_cach"] = {"trung_vi_ngay": {"val": float(np.median(gaps["val"])), "test": float(np.median(gaps["test"])),
                                            "val_den_test": float(np.median(gap_vt))}, "ngan": BIN_NAMES, "bang": {}}
    log(f"\n3. Khoảng cách train cuối -> item cần đoán (ngày): trung vị val {np.median(gaps['val']):.0f}, test "
        f"{np.median(gaps['test']):.0f}; val -> test {np.median(gap_vt):.0f}")
    bins = {nm: PV.bins(gaps[nm], EDGES) for nm in ("val", "test")}
    for nm in ("val", "test"):
        z = st[nm]["score"] == 0
        tb = []
        for b, bn in enumerate(BIN_NAMES):
            msk = bins[nm] == b
            row = {"ngan": bn, "n": int(msk.sum()), "ty_le": float(msk.mean()),
                   "diem_0": float(z[msk].mean()) if msk.any() else None}
            for m in models:
                rm = rank_of(m, nm)[msk]
                row[m] = {"ndcg@20": float(ndcg20(rm).mean()) if msk.any() else None,
                          "recall@10": float(rec10(rm).mean()) if msk.any() else None}
            tb.append(row)
        res["khoang_cach"]["bang"][nm] = tb
        log(f"  [{nm}] ngăn | n | tỉ lệ | điểm 0 ItemKNN | NDCG@20 ItemKNN / LightGCN s1 / Pop")
        for row in tb:
            if row["n"]:
                log(f"    {row['ngan']:>7} {row['n']:>6} {row['ty_le']:.3f} | {row['diem_0']:.3f} | "
                    + " / ".join(f"{row[m]['ndcg@20']:.5f}" for m in models))
    res["khoang_cach"]["chuan_hoa"] = {}
    log("  Chuẩn hóa trực tiếp theo ngăn khoảng cách (phần chênh val − test do phân phối khoảng cách, NDCG@20):")
    for m in models + ("ItemKNN điểm 0",):
        def val_of(nm, msk):
            if m == "ItemKNN điểm 0":
                return float((st[nm]["score"][msk] == 0).mean())
            return float(ndcg20(rank_of(m, nm)[msk]).mean())
        nb = len(BIN_NAMES)
        cv = np.array([np.mean(bins["val"] == b) for b in range(nb)])
        ct = np.array([np.mean(bins["test"] == b) for b in range(nb)])
        ok = [b for b in range(nb) if (bins["val"] == b).any() and (bins["test"] == b).any()]
        mv = {b: val_of("val", bins["val"] == b) for b in ok}
        mt = {b: val_of("test", bins["test"] == b) for b in ok}
        Mv = val_of("val", np.ones(C.N_USERS, bool))
        Mt = val_of("test", np.ones(C.N_USERS, bool))
        fwd = Mv - sum(ct[b] * mv[b] for b in ok) / ct[ok].sum()
        rev = sum(cv[b] * mt[b] for b in ok) / cv[ok].sum() - Mt
        part = (fwd + rev) / 2
        res["khoang_cach"]["chuan_hoa"][m] = {"val": Mv, "test": Mt, "chenh": Mv - Mt, "do_khoang_cach": part,
                                              "phan_tram": part / (Mv - Mt) if Mv != Mt else None,
                                              "ngan_dung": [BIN_NAMES[b] for b in ok]}
        log(f"    {m:<15} val {Mv:.5f} test {Mt:.5f} chênh {Mv - Mt:+.5f}; do khoảng cách {part:+.5f} "
            f"({part / (Mv - Mt):.1%})" if Mv != Mt else f"    {m}: val = test")
    vb = PV.bins(gap_vt, EDGES)
    zt = st["test"]["score"] == 0
    res["khoang_cach"]["val_den_test"] = [{"ngan": bn, "n": int((vb == b).sum()),
                                           "diem_0": float(zt[vb == b].mean()) if (vb == b).any() else None,
                                           "ItemKNN_ndcg@20": float(ndcg20(st["test"]["rank"][vb == b]).mean())
                                           if (vb == b).any() else None}
                                          for b, bn in enumerate(BIN_NAMES)]
    log("  [test] theo khoảng cách val -> test: " + " | ".join(
        f"{x['ngan']}: n {x['n']:,}, điểm 0 {x['diem_0']:.3f}, NDCG@20 {x['ItemKNN_ndcg@20']:.5f}"
        for x in res["khoang_cach"]["val_den_test"] if x["n"]))

    # ---- 4. đo phụ: lịch sử có thêm item val ----------------------------------------------------------------
    za = sc_a == 0
    res["do_phu_them_item_val"] = {
        "ghi_chu": "KHÔNG phải cách chấm; test với lịch sử = train + item val (điểm + W[val, t]); chỉ để hiểu cơ chế",
        "ty_le_diem_0": float(za.mean()), "ndcg@20": float(ndcg20(rk_a).mean()), "recall@10": float(rec10(rk_a).mean()),
        "ung_vien_diem_duong_trung_vi": float(np.median(npos_a))}
    x = res["do_phu_them_item_val"]
    log(f"\n4. Đo phụ (không phải cách chấm): test, lịch sử = train + item val: điểm 0 {x['ty_le_diem_0']:.4f} (chấm thật "
        f"{res['split']['test']['ty_le_diem_0']:.4f}), NDCG@20 {x['ndcg@20']:.5f} (chấm thật "
        f"{res['split']['test']['theo_nhom']['ItemKNN']['tat_ca']['ndcg@20']:.5f}), R@10 {x['recall@10']:.5f}")

    meta = {"git_clone": gst, "script_sha256": sha256(me), "phan_tich_sha256": sha256(PT), "recbole": recbole.__version__,
            "torch": torch.__version__, "numpy": np.__version__, "cfg_toml": FIN, "label": a.label,
            "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
            "nguon": {"itemknn_b8": str(IK), "lightgcn_val": str(LG_VAL), "lightgcn_test": str(LG_TEST),
                      "pop_val": str(POP_VAL), "pop_test": str(POP_TEST)},
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 11.1"}
    (out / f"ket_qua_{tag}.json").write_text(json.dumps({"meta": meta, **res}, indent=2, ensure_ascii=False),
                                              encoding="utf-8")
    md = to_md(res, a.label)
    (out / f"ket_qua_{tag}.md").write_text(md, encoding="utf-8")
    log(f"\n-> {out / f'ket_qua_{tag}.md'}")
    lf.close()


def to_md(res, label):
    v, t = res["split"]["val"], res["split"]["test"]
    L = [f"# Chẩn đoán ItemKNN (k = {res['kiem']['k']}) tụt val → test — chan_doan_itemknn_v3.py ({label})", "",
         "Chỉ đo, không sửa cách chấm. Điểm dựng lại trùng tuyệt đối hạng + n_tie đã chấm (b8) ở val và test.", "",
         "## 1. Hòa điểm, điểm 0", "", "| | val | test |", "|---|---|---|"]
    rows = [("Người có item cần đoán bị hòa điểm", "ty_le_hoa"), ("… điểm 0 (không láng giềng nào trong lịch sử)",
                                                                  "ty_le_diem_0"),
            ("… hòa mà điểm > 0", "ty_le_hoa_diem_duong"),
            ("Điểm 0 do không đồng xuất hiện với lịch sử", "diem_0_khong_dong_xuat_hien"),
            ("Điểm 0 do bị cắt (ngoài k láng giềng)", "diem_0_bi_cat_k"), ("Điểm 0 do item lạnh (0 lượt train)",
                                                                          "diem_0_item_lanh"),
            ("Điểm 0: trung vị số ứng viên cùng hòa", "diem_0_trung_vi_n_tie"),
            ("Điểm 0: trung vị hạng", "diem_0_trung_vi_hang"), ("Điểm 0: vào top-10", "diem_0_ty_le_vao_top10"),
            ("Trung vị số ứng viên điểm > 0", "ung_vien_diem_duong_trung_vi"),
            ("Người có dưới 10 ứng viên điểm > 0", "ty_le_duoi_10_ung_vien_duong")]
    for lab, k in rows:
        L.append(f"| {lab} | {v[k]:.4f} | {t[k]:.4f} |" if v[k] < 2 else f"| {lab} | {v[k]:,.0f} | {t[k]:,.0f} |")
    L += ["", "## 2. NDCG@20 theo nhóm điểm 0 của ItemKNN", "", "| Mô hình | tập | tất cả | điểm 0 | điểm > 0 |",
          "|---|---|---|---|---|"]
    for m in ("ItemKNN", "LightGCN s1", "Popularity"):
        for nm, g in (("val", v), ("test", t)):
            x = g["theo_nhom"][m]
            L.append(f"| {m} | {nm} | {x['tat_ca']['ndcg@20']:.5f} | {x['diem_0']['ndcg@20']:.5f} (n {x['diem_0']['n']:,}) | "
                     f"{x['diem_duong']['ndcg@20']:.5f} (n {x['diem_duong']['n']:,}) |")
    L += ["", "Phần tụt do tỉ lệ điểm 0 tăng (trung bình hai chiều):", ""]
    for m, x in res["phan_ra_diem_0"].items():
        L.append(f"- {m}: tụt {x['tut']:.5f}; do tỉ lệ điểm 0: {x['do_ty_le_diem_0']:.5f} "
                 f"({x['phan_tram']:.1%})" if x["phan_tram"] is not None else f"- {m}: không tụt")
    kc = res["khoang_cach"]
    L += ["", "## 3. Khoảng cách thời gian", "", f"Trung vị (ngày): val {kc['trung_vi_ngay']['val']:.0f}, test "
          f"{kc['trung_vi_ngay']['test']:.0f}, val → test {kc['trung_vi_ngay']['val_den_test']:.0f}.", "",
          "| tập | ngăn (ngày) | n | điểm 0 ItemKNN | NDCG@20 ItemKNN | LightGCN s1 | Popularity |", "|---|---|---|---|---|---|---|"]
    for nm in ("val", "test"):
        for r in kc["bang"][nm]:
            if r["n"]:
                L.append(f"| {nm} | {r['ngan']} | {r['n']:,} | {r['diem_0']:.3f} | {r['ItemKNN']['ndcg@20']:.5f} | "
                         f"{r['LightGCN s1']['ndcg@20']:.5f} | {r['Popularity']['ndcg@20']:.5f} |")
    L += ["", "Chuẩn hóa trực tiếp theo ngăn khoảng cách:", ""]
    for m, x in kc["chuan_hoa"].items():
        L.append(f"- {m}: val {x['val']:.5f}, test {x['test']:.5f}, chênh {x['chenh']:+.5f}; do khoảng cách "
                 f"{x['do_khoang_cach']:+.5f}" + (f" ({x['phan_tram']:.1%})" if x["phan_tram"] is not None else ""))
    x = res["do_phu_them_item_val"]
    L += ["", "## 4. Đo phụ (KHÔNG phải cách chấm)", "", f"Test với lịch sử = train + item val: điểm 0 "
          f"{x['ty_le_diem_0']:.4f}, NDCG@20 {x['ndcg@20']:.5f}, Recall@10 {x['recall@10']:.5f}."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
