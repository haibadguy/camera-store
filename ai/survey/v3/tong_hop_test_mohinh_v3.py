"""
tong_hop_test_mohinh_v3.py -- Bảng test 5 seed của KGAT, R-GCN, 2 ablation CaKG-Rec v2 A và ItemKNN (1 lần, tất định),
và các so sánh đăng ký trước còn thiếu, từ mảng từng người đã lưu (CPU, không tính lại điểm). Kế hoạch:
E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 10 (11/11/2026); cakg_eval_plan mục 8 (C4, C5, C7, C8);
n5_eval_plan mục 8 (S1, S2, S4); v3_eval_plan mục 6 bước 3 (baseline mới − LightGCN). Cách tính như 06_test_compare.py /
tong_hop_test_cakg_v3.py: chỉ số từng người = trung bình qua 5 seed; CVR, PC_ngắn = tổng tử / tổng mẫu cộng qua seed;
bootstrap ghép cặp theo người B = 2.000, seed 20261009 (cakg_final.toml); khác 0 khi khoảng 95% không chứa 0.

Ví dụ C7 (KGAT − LightGCN, Recall@10, mọi người): người u có item cần đoán ở hạng 4 / 12 / 7 / 9 / 3 qua 5 seed KGAT ->
Recall@10 của u = (1+0+1+1+1)/5 = 0,8; LightGCN v3 tương tự; hiệu = trung bình qua 67.661 người; bootstrap lấy lại người.

"LightGCN" = LightGCN v3 5 seed (b1, test_lightgcn_20261107_lan1); "CaKG-Rec" = CaKG-Rec v2 A 5 seed (b5,
test_cakg_20261108); Popularity: mảng test 09/10 (tất định, không chấm lại). Thiếu mảng của mô hình nào -> DỪNG (EXIT 1).
Đầu ra: results/v3/tong_hop_mohinh_<nhãn>/ (log, summary_test_<tag>.json / .md; tên theo thời điểm, không ghi đè).
Chạy: E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/tong_hop_test_mohinh_v3.py --label <nhãn>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402
import cham_test_mohinh_v3 as CM  # noqa: E402
import tong_hop_test_cakg_v3 as TH  # noqa: E402  (extra_tables)

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

E, C, EC, T05, SRC, ROOT = M.E, M.C, M.EC, M.T05, M.SRC, M.ROOT
SEEDS = (1, 2, 3, 4, 5)
PRE, Q = "truoc_mat_na", "mat_na_qd49"
V3 = ROOT / "results" / "v3"
LGCN_DIR = V3 / "test_lightgcn_20261107_lan1"
CAKG_DIR = V3 / "test_cakg_20261108"
POP_DIR = SRC / "results" / "n5" / "test_final_20261009" / "pop"
NAME = {"kgat": "KGAT (lr 1e-4)", "rgcn": "R-GCN (lr 1e-3)", "abl0": "CaKG-Rec v2 A λ1 = 0",
        "ablns": "CaKG-Rec v2 A bỏ suitable_for", "itemknn": "ItemKNN (k = {})"}
CHUA = [("C9", "FS_PN@10 đường giải thích − đường ngẫu nhiên (CaKG-Rec v2 A)",
         "chưa làm: cần chạy 08_explain.py trên test cho CaKG-Rec v2 A (GPU, bước riêng), không tính được từ mảng đã lưu"),
        ("B-Kaggle", "BPR-MF, UltraGCN, SimGCL, KGIN − LightGCN (Recall@10, NDCG@10, CVR@10, kịch bản lắp được)",
         "chờ baseline Kaggle (chưa đủ 5 seed, chưa chấm test)"),
        ("S3, S5", "MountAware − Popularity", "không đổi: hai mô hình tất định, số và khoảng tin cậy test 09/10 giữ nguyên")]


def hit10(r):
    return T05.hit(r, 10)


def ndcg10(r):
    return T05.ndcg(r, 10)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="nhãn của các thư mục test_<mô hình>_<nhãn>")
    ap.add_argument("--thu-B", type=int, default=None, help="CHỈ để thử code (nhãn phải bắt đầu bằng 'thu'): B nhỏ")
    a = ap.parse_args()
    assert a.thu_B is None or a.label.startswith("thu"), "--thu-B chỉ dùng với nhãn thử"
    out = V3 / f"tong_hop_mohinh_{a.label}"
    out.mkdir(parents=True, exist_ok=True)
    tag = E.now_tag()
    log = E.Log(out / f"tong_hop_{tag}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_tong_hop_{tag}.txt", "w", encoding="utf-8"))
    fin = tomllib.loads((ROOT / "ai" / "config" / "cakg_final.toml").read_text(encoding="utf-8"))
    B, bseed = fin["chung"]["bootstrap_B"], fin["chung"]["bootstrap_seed"]
    if a.thu_B:
        B = a.thu_B
    git = E.git_state()
    log(f"tong_hop_test_mohinh_v3 | clone git {git} | nhãn {a.label} | script sha256 {E.sha256(Path(__file__))[:12]} | "
        f"B {B}, seed {bseed}")

    # ---- thư mục seed + kiểm val + sha256 mảng ----------------------------------------------------------------
    dirs, results, valchk = {}, {}, {}
    for m, spec in CM.MODELS.items():
        mo = V3 / f"test_{m}_{a.label}"
        valchk[m] = {}
        for s in SEEDS:
            c = CM.val_done(mo / f"val_s{s}", spec)
            assert c is not None and c["pass"], f"DỪNG: {m} seed {s} chưa kiểm val ĐẠT"
            valchk[m][s] = c
        dirs[m] = [mo / f"{m}_s{s}" for s in SEEDS]
        for br in spec["branches"]:
            results[f"{m}|{br}"] = []
        for d in dirs[m]:
            assert CM.test_done(d, spec), f"DỪNG: chưa chấm test {d}"
            r = json.loads((d / "result.json").read_text(encoding="utf-8"))
            for br in spec["branches"]:
                results[f"{m}|{br}"].append(r[br])
    ik = V3 / f"test_itemknn_{a.label}"
    vk = json.loads((ik / "val" / "result.json").read_text(encoding="utf-8"))["check"]
    assert vk["pass"], "DỪNG: ItemKNN val chưa ĐẠT"
    valchk["itemknn"] = {"-": vk}
    rk = json.loads((ik / "itemknn" / "result.json").read_text(encoding="utf-8"))
    assert K_arrays_ok(ik / "itemknn", rk[PRE]), "DỪNG: mảng ItemKNN sai sha256"
    ik_k = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))["itemknn"]["k"]
    assert rk[PRE]["checkpoint"]["k"] == ik_k and vk.get("k") == ik_k, "DỪNG: k ItemKNN đã chấm khác toml"
    NAME["itemknn"] = NAME["itemknn"].format(ik_k)
    dirs["itemknn"] = [ik / "itemknn"]
    results[f"itemknn|{PRE}"] = [rk[PRE]]
    log("Kiểm val 5 seed ĐẠT + sha256 mảng test khớp: " + ", ".join(NAME[m] for m in dirs))

    def check_sha(d, shas):
        for fn, h in shas.items():
            assert E.sha256(d / fn) == h, f"sha256 mảng khác: {d / fn}"
    lg_dirs = [LGCN_DIR / f"lightgcn_s{s}" for s in SEEDS]
    for d in lg_dirs:
        rs = json.loads((d / "result.json").read_text(encoding="utf-8"))
        for br in (PRE, Q):
            check_sha(d, rs[br]["arrays_sha256"])
    ck_dirs = [CAKG_DIR / f"cakg_s{s}" for s in SEEDS]
    for d in ck_dirs:
        rs = json.loads((d / "result.json").read_text(encoding="utf-8"))
        for br in (PRE, Q):
            check_sha(d, rs[br]["arrays_sha256"])
            check_sha(d, rs[br]["arrays_sha256_extra"])
    pr = json.loads((POP_DIR / "result.json").read_text(encoding="utf-8"))
    check_sha(POP_DIR, pr["arrays_sha256"])
    log("LightGCN v3, CaKG-Rec v2 A (5 seed), Popularity (09/10): sha256 mảng khớp result.json")
    dirs["lgcn"], dirs["cakg"] = lg_dirs, ck_dirs

    # ---- bảng từng mô hình ----------------------------------------------------------------------------------
    T = T05.build_tables(results)
    X = {k: TH.extra_tables(v) for k, v in results.items()}

    # ---- mảng từng người -------------------------------------------------------------------------------------
    ev = E.EvalContext("test")
    users = ev.split.users
    body = np.array([u in ev.bodies for u in users.tolist()])
    lab = {int(u): g for u, g in zip(users.tolist(), ev.scn_lab.tolist())}

    def arr(d, br, nm):
        return np.load(d / f"test_{br}_{nm}.npy")

    for k, ds in dirs.items():
        for d in ds:
            assert np.array_equal(arr(d, PRE, "users"), users), d
    assert np.array_equal(np.load(POP_DIR / "users.npy"), users)

    def series(key, br, f):
        return np.mean([f(arr(d, br, "rank_full")) for d in dirs[key]], axis=0)

    def cvr(key, br):
        return (sum(arr(d, br, "cvr_n_viol_at10").astype(np.float64) for d in dirs[key])[body],
                sum(arr(d, br, "cvr_n_lenses_at10").astype(np.float64) for d in dirs[key])[body])

    def pc_ngan(key, br):
        c = sum(arr(d, br, "pc_counts_at10").astype(np.float64) for d in dirs[key])
        return c[:, 3][body], c[:, 1][body]          # n_short / n_lenses (eval_cakg.pc_from_top)

    def lens_only(key, br, g):
        su = arr(dirs[key][0], br, "scn_users")
        for d in dirs[key]:
            assert np.array_equal(arr(d, br, "scn_users"), su)
        gs = np.array([lab[int(u)] == g for u in su])
        return np.mean([hit10(arr(d, br, "rank_lens_only")) for d in dirs[key]], axis=0)[gs], su

    comps, per_model = [], []

    def add(cid, name, metric, set_name, bs, a_, b_):
        v = bs[f"{a_} - {b_}"]
        comps.append({"id": cid, "name": name, "metric": metric, "set": set_name, "diff": v[0], "ci": [v[1], v[2]],
                      "khac_0": bool(v[1] > 0 or v[2] < 0), "a": bs[a_], "b": bs[b_]})
        log(f"  {cid:<4} {name:<46} {metric:<16} {set_name:<30} hiệu {v[0]:+.5f} [{v[1]:+.5f}, {v[2]:+.5f}] "
            f"{'KHÁC 0' if (v[1] > 0 or v[2] < 0) else 'chứa 0'} | {bs[a_][0]:.5f} vs {bs[b_][0]:.5f}")

    n_all, n_b = f"mọi người dùng ({len(users):,})", f"người có thân ({int(body.sum()):,})"
    t0 = time.time()
    log("\nMọi người dùng:")
    pop_r = np.load(POP_DIR / "rank_full.npy")
    ser = {"cakg_pre|r": (series("cakg", PRE, hit10), None), "abl0_pre|r": (series("abl0", PRE, hit10), None),
           "cakg_q|r": (series("cakg", Q, hit10), None), "cakg_q|n": (series("cakg", Q, ndcg10), None),
           "rgcn|r": (series("rgcn", PRE, hit10), None), "rgcn|n": (series("rgcn", PRE, ndcg10), None),
           "kgat|r": (series("kgat", PRE, hit10), None), "kgat|n": (series("kgat", PRE, ndcg10), None),
           "lgcn|r": (series("lgcn", PRE, hit10), None), "lgcn|n": (series("lgcn", PRE, ndcg10), None),
           "ablns_q|r": (series("ablns", Q, hit10), None),
           "pop|r": (hit10(pop_r), None), "pop|n": (ndcg10(pop_r), None),
           "itemknn|r": (series("itemknn", PRE, hit10), None), "itemknn|n": (series("itemknn", PRE, ndcg10), None)}
    P = [("cakg_pre|r", "abl0_pre|r"), ("cakg_q|r", "rgcn|r"), ("cakg_q|n", "rgcn|n"), ("kgat|r", "lgcn|r"),
         ("kgat|n", "lgcn|n"), ("cakg_q|r", "ablns_q|r"), ("lgcn|r", "pop|r"), ("lgcn|n", "pop|n"),
         ("rgcn|r", "lgcn|r"), ("rgcn|n", "lgcn|n"), ("itemknn|r", "lgcn|r"), ("itemknn|n", "lgcn|n")]
    bs = E.bootstrap_paired(ser, pairs=P, B=B, seed=bseed)
    add("C4", "CaKG-Rec − λ1 = 0 (cả hai trước mặt nạ)", "Recall@10", n_all, bs, "cakg_pre|r", "abl0_pre|r")
    add("C5", "CaKG-Rec (mặt nạ) − R-GCN", "Recall@10", n_all, bs, "cakg_q|r", "rgcn|r")
    add("C5", "CaKG-Rec (mặt nạ) − R-GCN", "NDCG@10", n_all, bs, "cakg_q|n", "rgcn|n")
    add("C7", "KGAT − LightGCN", "Recall@10", n_all, bs, "kgat|r", "lgcn|r")
    add("C7", "KGAT − LightGCN", "NDCG@10", n_all, bs, "kgat|n", "lgcn|n")
    add("C8", "CaKG-Rec − bỏ suitable_for (cả hai mặt nạ)", "Recall@10", n_all, bs, "cakg_q|r", "ablns_q|r")
    add("S1", "LightGCN − Popularity", "Recall@10", n_all, bs, "lgcn|r", "pop|r")
    add("S1", "LightGCN − Popularity", "NDCG@10", n_all, bs, "lgcn|n", "pop|n")
    add("S2", "R-GCN − LightGCN", "Recall@10", n_all, bs, "rgcn|r", "lgcn|r")
    add("S2", "R-GCN − LightGCN", "NDCG@10", n_all, bs, "rgcn|n", "lgcn|n")
    add("BK", "ItemKNN − LightGCN", "Recall@10", n_all, bs, "itemknn|r", "lgcn|r")
    add("BK", "ItemKNN − LightGCN", "NDCG@10", n_all, bs, "itemknn|n", "lgcn|n")
    per_model += [{"set": "mọi người dùng", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                  if " - " not in k]
    log(f"  ({time.time() - t0:.0f}s)")

    log("\nNgười có thân:")
    ser = {"cakg_pre|cvr": cvr("cakg", PRE), "abl0_pre|cvr": cvr("abl0", PRE), "rgcn|cvr": cvr("rgcn", PRE),
           "lgcn|cvr": cvr("lgcn", PRE), "itemknn|cvr": cvr("itemknn", PRE),
           "cakg_q|pc_ngan": pc_ngan("cakg", Q), "ablns_q|pc_ngan": pc_ngan("ablns", Q)}
    P = [("cakg_pre|cvr", "abl0_pre|cvr"), ("cakg_q|pc_ngan", "ablns_q|pc_ngan"), ("rgcn|cvr", "lgcn|cvr"),
         ("itemknn|cvr", "lgcn|cvr")]
    bs = E.bootstrap_paired(ser, pairs=P, B=B, seed=bseed)
    add("C4", "CaKG-Rec − λ1 = 0 (cả hai trước mặt nạ)", "CVR_strict@10", n_b, bs, "cakg_pre|cvr", "abl0_pre|cvr")
    add("C8", "CaKG-Rec − bỏ suitable_for (cả hai mặt nạ)", "PC_ngắn@10", n_b, bs, "cakg_q|pc_ngan", "ablns_q|pc_ngan")
    add("S4", "R-GCN − LightGCN", "CVR@10", n_b, bs, "rgcn|cvr", "lgcn|cvr")
    add("BK", "ItemKNN − LightGCN", "CVR@10", n_b, bs, "itemknn|cvr", "lgcn|cvr")
    per_model += [{"set": "người có thân", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                  if " - " not in k]

    log("\nKịch bản lắp_được, chỉ ống:")
    ik_, su = lens_only("itemknn", PRE, "lap_duoc")
    lg_, su2 = lens_only("lgcn", PRE, "lap_duoc")
    assert np.array_equal(su, su2)
    bs = E.bootstrap_paired({"itemknn": (ik_, None), "lgcn": (lg_, None)}, pairs=[("itemknn", "lgcn")], B=B, seed=bseed)
    nset = f"kịch bản lap_duoc ({len(ik_):,}), chỉ ống"
    add("BK", "ItemKNN − LightGCN", "Recall@10 chỉ ống", nset, bs, "itemknn", "lgcn")
    per_model += [{"set": nset, "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items() if " - " not in k]
    log(f"  bootstrap xong ({time.time() - t0:.0f}s)")
    TN.mem(log, "sau bootstrap")

    # ---- markdown -------------------------------------------------------------------------------------------
    f = T05.fmt
    L = ["# Test v3: KGAT, R-GCN, 2 ablation CaKG-Rec v2 A (5 seed), ItemKNN (1 lần) — tong_hop_test_mohinh_v3.py", "",
         "**Test không mù** (test đã được chấm và đọc 09/10, 15/10). Mọi lựa chọn chỉ dựa trên val. Trung bình ± độ lệch "
         "chuẩn mẫu (ddof = 1) qua 5 seed; ItemKNN tất định, một lần.", "",
         "## 1. Kiểm val chấm lại từ checkpoint", "", "| Mô hình | Seed | Nhánh | NDCG@20 chấm lại | result.json | lệch lớn nhất "
         "| người có hạng khác | ĐẠT? |", "|---|---|---|---|---|---|---|---|"]
    for m, d in valchk.items():
        for s, c in d.items():
            for br in (PRE, Q):
                if br in c:
                    x = c[br]
                    L.append(f"| {NAME[m]} | {s} | {br} | {x['ndcg20_new']:.6f} | {x['ndcg20_old']:.6f} | {x['max_abs']:.2e} | "
                             f"{x['n_rank_diff']:,} | {'ĐẠT' if x['pass'] else 'KHÔNG'} |")
            if "ndcg20_new" in c:
                L.append(f"| {NAME[m]} | {s} | {PRE} | {c['ndcg20_new']:.6f} | {c['ndcg20_old']:.6f} | {c['max_abs']:.2e} | "
                         f"{c['n_rank_diff']:,} | {'ĐẠT' if c['pass'] else 'KHÔNG'} |")
    L += ["", "## 2. Full ranking test, mọi người dùng (67.661); CVR@10 người có thân", "",
          "| Mô hình | nhánh | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | CVR R1@10 | PC@10 | Chỉ ống R@10, lắp được | "
          "Chỉ ống R@10, không lắp được |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, t in T.items():
        m, br = key.split("|")
        sc, x = t["scenario"], X[key]
        L.append(f"| {NAME[m]} | {br} | {f(t['full']['recall@10'])} | {f(t['full']['ndcg@10'])} | {f(t['full']['recall@20'])} | "
                 f"{f(t['full']['ndcg@20'])} | {f(t['cvr']['cvr@10'])} | {f(x['cvr_relaxed']['cvr_relaxed_r1@10'])} | "
                 f"{f(x['path_coverage']['pc@10'])} | {f(sc['lap_duoc']['lens_only']['recall@10'])} | "
                 f"{f(sc['khong_lap_duoc']['lens_only']['recall@10'])} |")
    L += ["", f"## 3. So sánh đăng ký trước (K = 10), bootstrap ghép cặp B = {B}, seed {bseed}", "",
          "LightGCN = LightGCN v3 (5 seed); CaKG-Rec = CaKG-Rec v2 A (5 seed); Popularity = test 09/10 (tất định). "
          "BK = baseline mới − LightGCN (v3_eval_plan mục 6 bước 3). Không hiệu chỉnh đa so sánh, không giả định chiều.", "",
          "| # | So sánh | Chỉ số | Tập | A | B | Hiệu A − B | Khoảng 95% | Khác 0? |", "|---|---|---|---|---|---|---|---|---|"]
    order = {"C4": 4, "C5": 5, "C7": 7, "C8": 8, "S1": 11, "S2": 12, "S4": 14, "BK": 20}
    for r in sorted(comps, key=lambda r: order[r["id"]]):
        L.append(f"| {r['id']} | {r['name']} | {r['metric']} | {r['set']} | {r['a'][0]:.5f} | {r['b'][0]:.5f} | "
                 f"{r['diff']:+.5f} | [{r['ci'][0]:+.5f}, {r['ci'][1]:+.5f}] | {'có' if r['khac_0'] else 'không'} |")
    L += ["", f"Số khoảng tin cậy: {len(comps)}. C1, C2, C3, C6: tong_hop_test_cakg_v3.py (b6).", "",
          "## 4. Chưa làm / chờ", "", "| # | So sánh | Tình trạng |", "|---|---|---|"]
    L += [f"| {a_} | {b_} | {c_} |" for a_, b_, c_ in CHUA]
    md = "\n".join(L) + "\n"
    meta = {"git_clone": git, "label": a.label, "B": B, "bootstrap_seed": bseed, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
            "dirs": {k: [M.rel(Path(d).relative_to(ROOT if ROOT in Path(d).parents else SRC)) for d in v]
                     for k, v in dirs.items()},
            "popularity": M.rel(POP_DIR.relative_to(SRC)), "chua_lam": CHUA}
    (out / f"summary_test_{tag}.json").write_text(json.dumps(
        {"meta": meta, "val_check": valchk, "tables": T, "extra": X, "comparisons": comps, "per_model": per_model},
        indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"summary_test_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'summary_test_{tag}.md'}")
    log.close()


def K_arrays_ok(d, res):
    for k in ("arrays_sha256", "arrays_sha256_extra"):
        for fn, h in res.get(k, {}).items():
            if not (d / fn).exists() or E.sha256(d / fn) != h:
                return False
    return True


if __name__ == "__main__":
    main()
