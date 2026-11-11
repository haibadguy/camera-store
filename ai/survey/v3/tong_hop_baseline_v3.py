"""
tong_hop_baseline_v3.py -- Bảng val + test 5 seed của các baseline Kaggle đã chấm (KGIN, SimGCL, BPR RecBole, BPR-MF,
UltraGCN) và so sánh BK = baseline − LightGCN v3 (v3_eval_plan mục 6 bước 3), từ mảng từng người đã lưu (CPU, không tính
lại điểm). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 11.3 (12/11/2026). Cách tính như
tong_hop_test_mohinh_v3.py (BK của ItemKNN): chỉ số từng người = trung bình qua 5 seed; CVR = tổng tử / tổng mẫu cộng qua
seed; bootstrap ghép cặp theo người B = 2.000, seed 20261009 (cakg_final.toml); khác 0 khi khoảng 95% không chứa 0.

Ví dụ BK (KGIN − LightGCN, Recall@10, mọi người): u có item cần đoán ở hạng 4 / 12 / 7 / 9 / 3 qua 5 seed KGIN -> Recall@10
của u = 0,8; LightGCN v3 tương tự; hiệu = trung bình qua 67.661 người; bootstrap lấy lại người.

Baseline chưa chấm đủ (5 seed val ĐẠT + 5 seed test, sha256 mảng khớp) -> ghi "chờ", không lỗi.
Đầu ra: results/v3/tong_hop_baseline_<nhãn>/ (log, summary_test_<thời điểm>.json / .md, không ghi đè).
Chạy: E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/tong_hop_baseline_v3.py --label 20261112
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_v3 as BL  # noqa: E402
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402
import cham_test_cakg_v3 as K  # noqa: E402
import tong_hop_test_cakg_v3 as TH  # noqa: E402  (extra_tables)

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

E, C, EC, T05, ROOT = M.E, M.C, M.EC, M.T05, M.ROOT
SEEDS = BL.SEEDS
PRE = "truoc_mat_na"
V3 = ROOT / "results" / "v3"
LGCN_DIR = V3 / "test_lightgcn_20261107_lan1"


def hit10(r):
    return T05.hit(r, 10)


def ndcg10(r):
    return T05.ndcg(r, 10)


def scored(key, label):
    """(thư mục test 5 seed, kiểm val 5 seed) nếu đã chấm đủ, không thì (None, lý do)."""
    mo = V3 / f"test_{key}_{label}"
    vc, ds = {}, []
    for s in SEEDS:
        rp = mo / f"val_s{s}" / "result.json"
        if not rp.exists():
            return None, f"chưa kiểm val seed {s}"
        res = json.loads(rp.read_text(encoding="utf-8"))
        if not (res["check"]["pass"] and K.arrays_ok(mo / f"val_s{s}", res[PRE], ("arrays_sha256",))):
            return None, f"val seed {s} KHÔNG ĐẠT hoặc mảng sai sha256"
        vc[s] = res["check"]
        d = mo / f"{key}_s{s}"
        if not (d / "result.json").exists():
            return None, f"chưa chấm test seed {s}"
        rt = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert K.arrays_ok(d, rt[PRE]), f"DỪNG: mảng sai sha256: {d}"
        assert rt[PRE]["checkpoint"]["seed"] == s, d
        ds.append(d)
    return ds, vc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="nhãn của các thư mục test_<baseline>_<nhãn>")
    a = ap.parse_args()
    out = V3 / f"tong_hop_baseline_{a.label}"
    out.mkdir(parents=True, exist_ok=True)
    tag = E.now_tag()
    log = E.Log(out / f"tong_hop_{tag}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_tong_hop_{tag}.txt", "w", encoding="utf-8"))
    fin = tomllib.loads((ROOT / "ai" / "config" / "cakg_final.toml").read_text(encoding="utf-8"))
    B, bseed = fin["chung"]["bootstrap_B"], fin["chung"]["bootstrap_seed"]
    git = E.git_state()
    log(f"tong_hop_baseline_v3 | clone git {git} | nhãn {a.label} | script sha256 {E.sha256(Path(__file__))[:12]} | "
        f"B {B}, seed {bseed}")

    dirs, valchk, cho, results = {}, {}, {}, {}
    for key, spec in BL.BASELINES.items():
        ds, x = scored(key, a.label)
        if ds is None:
            cho[key] = x
            log(f"  {spec['ten']}: CHỜ ({x})")
            continue
        dirs[key], valchk[key] = ds, x
        results[f"{key}|{PRE}"] = [json.loads((d / "result.json").read_text(encoding="utf-8"))[PRE] for d in ds]
        log(f"  {spec['ten']}: 5 seed val ĐẠT + test đủ, sha256 mảng khớp")
    lg_dirs = [LGCN_DIR / f"lightgcn_s{s}" for s in SEEDS]
    for d in lg_dirs:
        rs = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert K.arrays_ok(d, rs[PRE], ("arrays_sha256",)), f"DỪNG: mảng LightGCN sai sha256: {d}"
    log("  LightGCN v3 (5 seed): sha256 mảng khớp result.json")
    md_cho = [f"| {BL.BASELINES[k]['ten']} | chờ: {v} |" for k, v in cho.items()]
    comps, per_model = [], []
    if dirs:
        T = T05.build_tables(results)
        X = {k: TH.extra_tables(v) for k, v in results.items()}
        dirs["lgcn"] = lg_dirs
        ev = E.EvalContext("test")
        users = ev.split.users
        body = np.array([u in ev.bodies for u in users.tolist()])
        lab = {int(u): g for u, g in zip(users.tolist(), ev.scn_lab.tolist())}

        def arr(d, nm):
            return np.load(d / f"test_{PRE}_{nm}.npy")
        for k, ds in dirs.items():
            for d in ds:
                assert np.array_equal(arr(d, "users"), users), d

        def series(key, f):
            return np.mean([f(arr(d, "rank_full")) for d in dirs[key]], axis=0)

        def cvr(key):
            return (sum(arr(d, "cvr_n_viol_at10").astype(np.float64) for d in dirs[key])[body],
                    sum(arr(d, "cvr_n_lenses_at10").astype(np.float64) for d in dirs[key])[body])

        def lens_only(key):
            su = arr(dirs[key][0], "scn_users")
            for d in dirs[key]:
                assert np.array_equal(arr(d, "scn_users"), su)
            gs = np.array([lab[int(u)] == "lap_duoc" for u in su])
            return np.mean([hit10(arr(d, "rank_lens_only")) for d in dirs[key]], axis=0)[gs], su

        def add(name, metric, set_name, bs, a_, b_):
            v = bs[f"{a_} - {b_}"]
            comps.append({"id": "BK", "name": name, "metric": metric, "set": set_name, "diff": v[0], "ci": [v[1], v[2]],
                          "khac_0": bool(v[1] > 0 or v[2] < 0), "a": bs[a_], "b": bs[b_]})
            log(f"  BK {name:<40} {metric:<18} {set_name:<30} hiệu {v[0]:+.5f} [{v[1]:+.5f}, {v[2]:+.5f}] "
                f"{'KHÁC 0' if (v[1] > 0 or v[2] < 0) else 'chứa 0'} | {bs[a_][0]:.5f} vs {bs[b_][0]:.5f}")

        bl = [k for k in dirs if k != "lgcn"]
        n_all, n_b = f"mọi người dùng ({len(users):,})", f"người có thân ({int(body.sum()):,})"
        t0 = time.time()
        log("\nMọi người dùng:")
        ser = {f"{k}|{m}": (series(k, f), None) for k in ["lgcn", *bl] for m, f in (("r", hit10), ("n", ndcg10))}
        P = [(f"{k}|{m}", f"lgcn|{m}") for k in bl for m in ("r", "n")]
        bs = E.bootstrap_paired(ser, pairs=P, B=B, seed=bseed)
        for k in bl:
            add(f"{BL.BASELINES[k]['ten']} − LightGCN", "Recall@10", n_all, bs, f"{k}|r", "lgcn|r")
            add(f"{BL.BASELINES[k]['ten']} − LightGCN", "NDCG@10", n_all, bs, f"{k}|n", "lgcn|n")
        per_model += [{"set": "mọi người dùng", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                      if " - " not in k]
        log("\nNgười có thân:")
        ser = {f"{k}|cvr": cvr(k) for k in ["lgcn", *bl]}
        bs = E.bootstrap_paired(ser, pairs=[(f"{k}|cvr", "lgcn|cvr") for k in bl], B=B, seed=bseed)
        for k in bl:
            add(f"{BL.BASELINES[k]['ten']} − LightGCN", "CVR@10", n_b, bs, f"{k}|cvr", "lgcn|cvr")
        per_model += [{"set": "người có thân", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                      if " - " not in k]
        log("\nKịch bản lắp_được, chỉ ống:")
        lg_, su = lens_only("lgcn")
        ser = {"lgcn": (lg_, None)}
        for k in bl:
            x_, su2 = lens_only(k)
            assert np.array_equal(su, su2)
            ser[k] = (x_, None)
        bs = E.bootstrap_paired(ser, pairs=[(k, "lgcn") for k in bl], B=B, seed=bseed)
        nset = f"kịch bản lap_duoc ({len(lg_):,}), chỉ ống"
        for k in bl:
            add(f"{BL.BASELINES[k]['ten']} − LightGCN", "Recall@10 chỉ ống", nset, bs, k, "lgcn")
        per_model += [{"set": nset, "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items() if " - " not in k]
        log(f"  bootstrap xong ({time.time() - t0:.0f}s)")
        TN.mem(log, "sau bootstrap")
    f = T05.fmt
    L = [f"# Test v3: baseline Kaggle (5 seed) − LightGCN v3 — tong_hop_baseline_v3.py ({a.label})", "",
         "**Test không mù.** Cấu hình chọn chỉ trên val (toml chốt ở repo Kaggle). Trung bình ± độ lệch chuẩn mẫu qua 5 seed.",
         "", "## 1. Kiểm val chấm lại từ checkpoint (máy nhóm) so với lúc huấn luyện (Kaggle)", "",
         "| Mô hình | Seed | NDCG@20 chấm lại | result.json | lệch lớn nhất | người có hạng khác | ĐẠT? |",
         "|---|---|---|---|---|---|---|"]
    for k, d in valchk.items():
        for s, c in d.items():
            L.append(f"| {BL.BASELINES[k]['ten']} | {s} | {c['ndcg20_new']:.6f} | {c['ndcg20_old']:.6f} | {c['max_abs']:.2e} | "
                     f"{c['n_rank_diff']:,} | {'ĐẠT' if c['pass'] else 'KHÔNG'} |")
    if dirs:
        L += ["", "## 2. Full ranking test, mọi người dùng (67.661); CVR@10 người có thân", "",
              "| Mô hình | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | PC@10 | Chỉ ống R@10, lắp được |",
              "|---|---|---|---|---|---|---|---|"]
        for key, t in T.items():
            m = key.split("|")[0]
            L.append(f"| {BL.BASELINES[m]['ten']} | {f(t['full']['recall@10'])} | {f(t['full']['ndcg@10'])} | "
                     f"{f(t['full']['recall@20'])} | {f(t['full']['ndcg@20'])} | {f(t['cvr']['cvr@10'])} | "
                     f"{f(X[key]['path_coverage']['pc@10'])} | {f(t['scenario']['lap_duoc']['lens_only']['recall@10'])} |")
        L += ["", f"## 3. BK = baseline − LightGCN v3 (K = 10), bootstrap ghép cặp B = {B}, seed {bseed}", "",
              "Không hiệu chỉnh đa so sánh, không giả định chiều.", "",
              "| So sánh | Chỉ số | Tập | A | B | Hiệu A − B | Khoảng 95% | Khác 0? |", "|---|---|---|---|---|---|---|---|"]
        for r in comps:
            L.append(f"| {r['name']} | {r['metric']} | {r['set']} | {r['a'][0]:.5f} | {r['b'][0]:.5f} | {r['diff']:+.5f} | "
                     f"[{r['ci'][0]:+.5f}, {r['ci'][1]:+.5f}] | {'có' if r['khac_0'] else 'không'} |")
    if md_cho:
        L += ["", "## 4. Chờ", "", "| Baseline | Tình trạng |", "|---|---|", *md_cho]
    md = "\n".join(L) + "\n"
    meta = {"git_clone": git, "label": a.label, "B": B, "bootstrap_seed": bseed, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
            "dirs": {k: [str(Path(d).relative_to(ROOT)).replace("\\", "/") for d in v] for k, v in dirs.items()},
            "cho": cho}
    (out / f"summary_test_{tag}.json").write_text(json.dumps(
        {"meta": meta, "val_check": valchk, "tables": T if dirs else {}, "comparisons": comps, "per_model": per_model},
        indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"summary_test_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'summary_test_{tag}.md'}")
    log.close()


if __name__ == "__main__":
    main()
