"""
bang_hinh_v3.py -- Hình và bảng v3 cho báo cáo (11/11/2026), chỉ ĐỌC kết quả đã có, ghi vào E:\\DATN\\phan_tich\\v3_bang_hinh\\.
Kế hoạch: docs/reviews/v3_eval_plan.md mục 4 ("đường cong": mỗi mô hình 5 seed trên một hình, đánh dấu epoch tốt nhất và
điểm dừng), mục 3, 6, 6.2 (dò lưới); E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 10.4.

  (a) Đường cong NDCG@20 val theo epoch (history trong result.json lúc huấn luyện): LightGCN, CaKG-Rec v2 A, KGAT, R-GCN,
      2 ablation; mỗi hình 5 seed; chấm tròn = epoch tốt nhất (checkpoint giữ lại), dấu x = điểm dừng (lần chấm cuối).
      Ví dụ: KGAT seed 3 tốt nhất epoch 560, dừng ở 610 (5 lần chấm liên tiếp không tăng sau 560).
  (b) Bảng dò lưới seed 1: mọi điểm lưới (lần cũ đã dừng sớm + đợt s1 + điểm thêm s1b), NDCG@20 val, giá trị chọn, có ở
      biên không, quy tắc. Số kiểm lại khớp results/v3/chain_20261106/select_*.json và v3_final.toml.
  (c) Bảng val và test 5 seed (trung bình ± độ lệch chuẩn mẫu, ddof = 1) của mọi mô hình đã có. Test lấy từ summary của
      b1 (LightGCN), b6 (CaKG-Rec), tong_hop_test_mohinh_v3 (KGAT, R-GCN, ablation, ItemKNN), 09/10 (Popularity,
      MountAware: tất định). Mô hình chưa chấm test ghi "chưa chấm".
PNG 300 dpi + CSV. Không ghi đè: tên đã có thì thêm _<thời điểm>. Log bang_hinh_<thời điểm>.log cùng thư mục.
Chạy: E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/bang_hinh_v3.py [--phan a b c] [--nhan-test 20261111]
"""
import argparse
import csv
import importlib
import json
import os
import sys
import time
import tomllib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = Path(r"E:\DATN\camera-store")
RES = SRC / "results"
OUT = Path(r"E:\DATN\phan_tich\v3_bang_hinh")
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
STAMP = time.strftime("%Y%m%d_%H%M%S")
DPI = 300

LGCN = [(1, "results/v3/s1_20261106/lightgcn_l2-1e-03_s1")] + \
    [(s, f"results/v3/s25_20261106/lightgcn_l2-1e-03_s{s}") for s in range(2, 6)]
CAKG = [(1, "results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1")] + \
    [(s, f"results/v3/s25_20261106/cakg_v2A_lam1-1e-01_s{s}") for s in range(2, 6)]


def mohinh_runs():
    """Thư mục 5 seed của KGAT, R-GCN, 2 ablation: lấy đúng danh sách của cham_test_mohinh_v3 (không chép tay lần hai)."""
    src = (HERE / "cham_test_mohinh_v3.py").read_text(encoding="utf-8")
    i = src.index("MODELS = {")
    j = src.index("\nOLD_ONLY_DIFF")
    ns = {"VAL_PRE": None, "VAL_PRE_MASK": None, "ALL3": None}
    exec(src[i:j], ns)                    # chỉ khối hằng MODELS (không nạp torch / dữ liệu)
    return {m: [(r[0], r[1]) for r in v["runs"]] for m, v in ns["MODELS"].items()}


class Log:
    def __init__(self, p):
        self.f = open(p, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def out_path(name):
    p = OUT / name
    if p.exists():
        p = OUT / f"{p.stem}_{STAMP}{p.suffix}"
    return p


def rj(d):
    return json.loads((SRC / d / "result.json").read_text(encoding="utf-8"))


def ms(v):
    v = np.asarray(v, dtype=np.float64)
    return float(v.mean()), (float(v.std(ddof=1)) if len(v) > 1 else None)


def fmt(m, s, nd=4):
    if m is None:
        return "—"
    return f"{m:.{nd}f}" + (f" ± {s:.{nd}f}" if s is not None else "")


def table_png(rows, header, title, path, col_w=None):
    n = len(rows) + 1
    fig_h = 0.32 * n + 0.8
    fig_w = col_w or max(8, 1.25 * len(header))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.axis("off")
    t = ax.table(cellText=[[str(c) for c in r] for r in rows], colLabels=header, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(6.5)
    t.auto_set_column_width(list(range(len(header))))
    for (r, _c), cell in t.get_celld().items():
        if r == 0:
            cell.set_text_props(weight="bold")
            cell.set_facecolor("#e8e8e8")
    ax.set_title(title, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------------------------------------------------------- (a)
def phan_a(log):
    mods = mohinh_runs()
    groups = [("lightgcn", "LightGCN (λ2 = 1e-3)", LGCN), ("cakg", "CaKG-Rec v2 A (λ1 = 0,1)", CAKG),
              ("kgat", "KGAT (lr = 1e-4)", mods["kgat"]), ("rgcn", "R-GCN (lr = 1e-3)", mods["rgcn"]),
              ("abl0", "Ablation CaKG-Rec v2 A, λ1 = 0", mods["abl0"]),
              ("ablns", "Ablation CaKG-Rec v2 A, bỏ suitable_for", mods["ablns"])]
    rows = []
    colors = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e"]
    for key, title, runs in groups:
        fig, ax = plt.subplots(figsize=(7.5, 4.2))
        notes = []
        for (s, d), col in zip(runs, colors):
            r = rj(d)
            h = r["history"]
            ev = [(x["epoch"], x["val_ndcg@20"]) for x in h if "val_ndcg@20" in x]
            be, stop = r["best_epoch"], ev[-1][0]
            bv = dict(ev)[be]
            assert abs(bv - r["val"]["full"]["ndcg@20"]) < 1e-4, (d, bv, r["val"]["full"]["ndcg@20"])
            ax.plot([e for e, _ in ev], [v for _, v in ev], lw=0.9, color=col, label=f"seed {s}: tốt nhất {be}, dừng {stop}")
            ax.plot([be], [bv], "o", color=col, ms=5)
            ax.plot([stop], [dict(ev)[stop]], "x", color=col, ms=6, mew=1.5)
            cap = json.loads((SRC / d / "config.json").read_text(encoding="utf-8"))["cfg"]["max_epoch"]
            status = "dừng sớm" if r["stopped_early"] else "chạm trần"
            notes.append(f"s{s} {status} (trần {cap})")
            for e, v in ev:
                rows.append([key, s, e, v, int(e == be), int(e == stop), be, stop, r["epochs_run"], cap, status, d])
            log(f"  (a) {key} seed {s}: {len(ev)} lần chấm, tốt nhất epoch {be} ({bv:.5f}), dừng ở {stop}, "
                f"chạy {r['epochs_run']} epoch, {status}, trần {cap} | {d}")
        ax.set_xlabel("epoch")
        ax.set_ylabel("NDCG@20 val (full ranking, trước mặt nạ)")
        ax.set_title(f"{title} — 5 seed; ● epoch tốt nhất, × điểm dừng", fontsize=9)
        ax.legend(fontsize=7, loc="lower right")
        ax.grid(alpha=0.3)
        fig.text(0.01, 0.005, "; ".join(notes), fontsize=6, color="gray")
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        p = out_path(f"a_duong_cong_val_{key}.png")
        fig.savefig(p, dpi=DPI)
        plt.close(fig)
        log(f"  -> {p}")
    p = out_path("a_duong_cong_val.csv")
    write_csv(p, ["mo_hinh", "seed", "epoch", "val_ndcg@20", "la_epoch_tot_nhat", "la_diem_dung", "best_epoch",
                  "epoch_dung", "epochs_run", "tran_epoch", "trang_thai", "thu_muc"], rows)
    log(f"  -> {p} ({len(rows)} dòng)")


# ---------------------------------------------------------------------------------------------------------------- (b)
def phan_b(log):
    sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
    VC = importlib.import_module("v3_chain")              # GRID, fmt: đúng lưới / tên thư mục đã dùng (không sửa)
    sel_p = sorted((RES / "v3" / "chain_20261106").glob("select_*.json"))
    assert len(sel_p) == 1, sel_p
    sel = json.loads(sel_p[0].read_text(encoding="utf-8"))
    fin = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))
    log(f"  (b) nguồn chọn: {sel_p[0]} | v3_final.toml (clone)")
    header = ["mo_hinh", "tham_so", "gia_tri", "ndcg20_val_s1", "recall20_val_s1", "epoch_tot_nhat", "epoch_chay", "tran",
              "trang_thai", "dot", "duoc_chon", "o_bien", "quy_tac", "thu_muc"]
    rows = []
    rule = "NDCG@20 val seed 1 (full ranking, trước mặt nạ) lớn nhất; hòa lấy giá trị đứng trước"
    for m in ("lightgcn", "kgat", "rgcn"):
        g, s = VC.GRID[m], sel[m]
        assert fin[m][g["key"]] == float(s["best"]), (m, fin[m], s["best"])
        ext = s.get("ext_value")
        for v in s["values_final"]:
            name = g["name"].format(v=VC.fmt(v)) + "_s1"
            if v in g["old_s1"]:
                d, dot = "results/" + g["old_s1"][v], "lần cũ (dừng sớm, giữ)"
            elif (RES / "v3" / "s1_20261106" / name).exists():
                d, dot = f"results/v3/s1_20261106/{name}", "s1"
            else:
                d, dot = f"results/v3/s1b_20261106/{name}", "s1b (điểm thêm ở biên)"
            r = rj(d)
            cap = json.loads((SRC / d / "config.json").read_text(encoding="utf-8"))["cfg"]["max_epoch"]
            nd = r["val"]["full"]["ndcg@20"]
            assert nd == s["scores_final"][VC.fmt(v)], (d, nd, s["scores_final"])
            chosen = VC.fmt(v) == s["best"]
            if chosen:
                edge = "không" if not s["still_at_edge_after_extension"] else "VẪN Ở BIÊN sau khi thêm"
            else:
                edge = ""
            q = rule + (f"; vòng 1 chọn {s['best_round1']} ở biên {'dưới' if s['edge_round1'] == 'low' else 'trên'} -> "
                        f"thêm {ext} (s1b), chọn lại một lần" if s.get("edge_round1") else "; vòng 1 không ở biên")
            rows.append([m, g["key"], VC.fmt(v), nd, r["val"]["full"]["recall@20"], r["best_epoch"], r["epochs_run"], cap,
                         "dừng sớm" if r["stopped_early"] else "chạm trần", dot, "CHỌN" if chosen else "", edge, q, d])
    c1 = rj(CAKG[0][1])
    rows.append(["cakg_v2A", "lam1", "1e-01", c1["val"]["full"]["ndcg@20"], c1["val"]["full"]["recall@20"],
                 c1["best_epoch"], c1["epochs_run"], 1000, "dừng sớm" if c1["stopped_early"] else "chạm trần", "s1",
                 "CHỌN", "—", "không dò lại λ1 cho v2 A (HỎI 11, 06/11): 0,1 không ở biên ở lưới v1 {0,01; 0,1; 1}",
                 CAKG[0][1]])
    ik = fin["itemknn"]
    them = ik.get("them", [])                # điểm thêm ở biên (kế hoạch chấm test 10.1a), chạy ở clone
    for ks in ik["grid"]:
        k = int(ks)
        d = ik["grid_dir"][ks] if "grid_dir" in ik else f"results/v3/itemknn_20261106/itemknn_k{k}"
        r = rj(d)
        assert r["val"]["full"]["ndcg@20"] == ik["grid"][ks]
        chosen = k == ik["k"]
        if ik["at_edge"] == "high":
            edge = ("trên (đã thêm một điểm, không thêm nữa)" if them else
                    "trên (không thêm điểm: mục 6.2 bước 6 không quy định)")
        else:
            edge = ik["at_edge"]
        rows.append(["itemknn", "k", k, r["val"]["full"]["ndcg@20"], r["val"]["full"]["recall@20"], "—", "—", "—",
                     "tất định (1 lần)", "itemknn" + (" (điểm thêm)" if k in them else ""), "CHỌN" if chosen else "",
                     edge if chosen else "", "NDCG@20 val lớn nhất; hòa lấy giá trị đứng trước; shrink 0"
                     + ("; nhóm thêm k = 400 ở biên (kế hoạch chấm test 10.1a)" if them else ""), d])
    for r_ in rows:
        log("  (b) " + " | ".join(str(x) for x in r_[:12]))
    p = out_path("b_do_luoi_seed1.csv")
    write_csv(p, header, rows)
    log(f"  -> {p}")
    show = [[r_[0], f"{r_[1]} = {r_[2]}", f"{r_[3]:.5f}", f"{r_[4]:.5f}", r_[5], r_[6], r_[7], r_[8], r_[9], r_[10], r_[11]]
            for r_ in rows]
    p = out_path("b_do_luoi_seed1.png")
    table_png(show, ["mô hình", "điểm lưới", "NDCG@20 val", "Recall@20 val", "epoch tốt", "epoch chạy", "trần",
                     "trạng thái", "đợt", "chọn", "ở biên"],
              "Dò lưới seed 1 (chọn theo NDCG@20 val, trước mặt nạ; hòa lấy giá trị đứng trước; ở biên thêm đúng 1 điểm "
              "một lần — v3_eval_plan mục 6.2)", p, col_w=12)
    log(f"  -> {p}")


# ---------------------------------------------------------------------------------------------------------------- (c)
def latest(glob_dir, pat):
    ps = sorted(p for p in glob_dir.glob(pat))
    return ps[-1] if ps else None


def phan_c(log, nhan):
    mods = mohinh_runs()
    v3c = ROOT / "results" / "v3"
    sl = latest(v3c / "test_lightgcn_20261107_lan1", "summary_test_*.json")
    sc = latest(v3c / "test_cakg_20261108", "summary_test_*.json")
    sm = latest(v3c / f"tong_hop_mohinh_{nhan}", "summary_test_*.json")
    sn = RES / "n5" / "test_final_20261009" / "summary_test_20261009_125536.json"
    T = {}
    for p, pre in ((sl, "lgcn"), (sc, "cakg"), (sm, "")):
        if p is None:
            log(f"  (c) chưa có summary {pre or 'tong_hop_mohinh_' + nhan} -> test ghi 'chưa chấm'")
            continue
        tb = json.loads(p.read_text(encoding="utf-8"))["tables"]
        for k, v in tb.items():
            T[f"{pre}|{k}" if pre else k] = v
        log(f"  (c) test: {p}")
    tn = json.loads(sn.read_text(encoding="utf-8"))["tables"]
    T["pop|truoc_mat_na"], T["popma|truoc_mat_na"] = tn["Popularity"], tn["Popularity-MountAware"]
    log(f"  (c) test Popularity / MountAware: {sn} (tất định, 09/10)")
    ik = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))["itemknn"]
    spec = [  # (khóa test, tên, thư mục val 5 seed hoặc None, khóa val trong result.json)
        ("lgcn|truoc_mat_na", "LightGCN v3", LGCN, "val"),
        ("lgcn|mat_na_qd49", "LightGCN v3 + mặt nạ QĐ 4-9", None, None),
        ("cakg|truoc_mat_na", "CaKG-Rec v2 A, trước mặt nạ", CAKG, "val"),
        ("cakg|mat_na_qd49", "CaKG-Rec v2 A, mặt nạ QĐ 4-9", CAKG, "val_mask"),
        ("cakg|mat_na_exists", "CaKG-Rec v2 A, mặt nạ ∃b", None, None),
        ("kgat|truoc_mat_na", "KGAT (lr 1e-4)", mods["kgat"], "val"),
        ("rgcn|truoc_mat_na", "R-GCN (lr 1e-3)", mods["rgcn"], "val"),
        ("abl0|truoc_mat_na", "Ablation λ1 = 0, trước mặt nạ", mods["abl0"], "val"),
        ("abl0|mat_na_qd49", "Ablation λ1 = 0, mặt nạ QĐ 4-9", mods["abl0"], "val_mask"),
        ("ablns|truoc_mat_na", "Ablation bỏ suitable_for, trước mặt nạ", mods["ablns"], "val"),
        ("ablns|mat_na_qd49", "Ablation bỏ suitable_for, mặt nạ QĐ 4-9", mods["ablns"], "val_mask"),
        ("itemknn|truoc_mat_na", f"ItemKNN (k = {ik['k']}, tất định)",
         [(None, Path(ik.get("repo", SRC)) / ik["run_dir"])], "val"),
        ("pop|truoc_mat_na", "Popularity (tất định, test 09/10)", None, None),
        ("popma|truoc_mat_na", "Popularity-MountAware (tất định, test 09/10)", None, None),
    ]
    vm = ("ndcg@20", "recall@20")
    tm = ("recall@10", "ndcg@10", "recall@20", "ndcg@20")
    header = ["mo_hinh", "khoa", "so_seed_val"] + [f"val_{x}_{y}" for x in vm for y in ("mean", "sd")] + \
        ["so_seed_test"] + [f"test_{x}_{y}" for x in tm + ("cvr@10",) for y in ("mean", "sd")]
    rows, show = [], []
    for key, name, runs, vkey in spec:
        row, sh = [name, key], [name]
        if runs:
            vals = [rj(d)[vkey]["full"] for _s, d in runs]
            row.append(len(vals))
            for x in vm:
                m_, s_ = ms([v[x] for v in vals])
                row += [m_, s_]
                sh.append(fmt(m_, s_))
        else:
            row += [0] + [None] * 4
            sh += ["—", "—"]
        t = T.get(key)
        if t is None:
            row += [0] + [None] * 10
            sh += ["chưa chấm"] * 5
        else:
            row.append(t["n_seeds"])
            for x in tm:
                d = t["full"][x]
                row += [d["mean"], d["sd"]]
                sh.append(fmt(d["mean"], d["sd"]))
            d = t["cvr"]["cvr@10"]
            row += [d["mean"], d["sd"]]
            sh.append(fmt(d["mean"], d["sd"]))
        rows.append(row)
        show.append(sh)
        log("  (c) " + " | ".join(sh))
    p = out_path("c_val_test_5seed.csv")
    write_csv(p, header, rows)
    log(f"  -> {p}")
    p = out_path("c_val_test_5seed.png")
    table_png(show, ["mô hình", "val NDCG@20", "val Recall@20", "test Recall@10", "test NDCG@10", "test Recall@20",
                     "test NDCG@20", "test CVR@10"],
              "Val và test, trung bình ± độ lệch chuẩn mẫu qua 5 seed (ItemKNN, Popularity, MountAware: tất định, 1 lần). "
              "Test không mù.", p, col_w=13)
    log(f"  -> {p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phan", nargs="+", default=["a", "b", "c"], choices=["a", "b", "c"])
    ap.add_argument("--nhan-test", default="20261111", help="nhãn thư mục tong_hop_mohinh_<nhãn> (phần c)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    log = Log(OUT / f"bang_hinh_{STAMP}.log")
    import subprocess
    g = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    d = bool(subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"],
                            capture_output=True, text=True).stdout.strip())
    log(f"bang_hinh_v3 | {STAMP} | clone {g[:10]} {'BẨN' if d else 'sạch'} | phần {a.phan} | đọc {RES} | ghi {OUT}")
    if "a" in a.phan:
        phan_a(log)
    if "b" in a.phan:
        phan_b(log)
    if "c" in a.phan:
        phan_c(log, a.nhan_test)
    log("xong")


if __name__ == "__main__":
    main()
