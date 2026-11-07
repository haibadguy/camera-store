"""tong_hop_test_cakg_v3.py -- Bảng 5 seed + so sánh đăng ký trước của CaKG-Rec v2 A trên test, từ mảng ĐÃ LƯU của
cham_test_cakg_v3.py (không nạp mô hình, không chấm lại; CPU). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md
mục 9.

Ví dụ (C1, 3 người, 1 seed cho gọn): Recall@10 CaKG-Rec (mặt nạ) = (1, 0, 1), LightGCN v3 = (1, 0, 0) -> hiệu 1/3. Một
mẫu bootstrap rút lại 3 người có hoàn lại, (người 3, người 3, người 2) -> hiệu (0 + 0 + 0)/3 ... lặp B = 2.000 lần, lấy
phân vị 2,5% và 97,5%. Chỉ số từng người = trung bình 5 seed; CVR = tổng vi phạm / tổng ống chấm được qua 5 seed.

So sánh (cakg_eval_plan mục 8, cách tính như 06_test_compare.py; LightGCN = LightGCN v3 5 seed của
test_lightgcn_20261107_lan1, đã tổng hợp ở b1):
  C1  CaKG-Rec (mặt nạ) − LightGCN v3                  Recall@10, NDCG@10   mọi người dùng
  C2  CaKG-Rec (mặt nạ) − LightGCN v3 + mặt nạ         Recall@10, NDCG@10   mọi người dùng; người có thân
  C3  CaKG-Rec (trước) − LightGCN v3 (trước)           CVR_strict@10        người có thân
  C6  chỉ ống: CaKG-Rec (mặt nạ) − LightGCN v3 + mặt nạ; − LightGCN v3   Recall@10   nhóm lắp được; không lắp được
  Chưa làm ở đây (thiếu mô hình v3): C4, C8 (ablation, đợt abl đang chạy), C5 (R-GCN), C7 (KGAT), C9 (Faithfulness).
CaKG-Rec v1 (test 15/10, 3 seed): chỉ đặt cạnh trong bảng để mô tả (khác mô hình), không bootstrap.

Chạy (từ thư mục camera-store-test; nên chạy bằng chay\\b6_tong_hop_test_cakg.bat):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/tong_hop_test_cakg_v3.py --dir results/v3/test_cakg_<nhãn>
"""
import os
import sys
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

E, C, EC, T05, SRC, ROOT = M.E, M.C, M.EC, M.T05, M.SRC, M.ROOT
SEEDS = (1, 2, 3, 4, 5)
BR = ("truoc_mat_na", "mat_na_qd49", "mat_na_exists")
Q, PRE = "mat_na_qd49", "truoc_mat_na"
LGCN_DIR = ROOT / "results" / "v3" / "test_lightgcn_20261107_lan1"
OLD_CAKG = SRC / "results" / "cakg" / "test_final_20261015"
NAME = {"truoc_mat_na": "CaKG-Rec v2 A, trước mặt nạ", "mat_na_qd49": "CaKG-Rec v2 A, mặt nạ QĐ 4-9",
        "mat_na_exists": "CaKG-Rec v2 A, mặt nạ ∃b"}
hit, ndcg = T05.hit, T05.ndcg


def extra_tables(rl):
    """Chép đúng 06_test_final.extra_tables: CVR_relaxed, Path Coverage, người bị chặn — trung bình ± sd qua seed."""
    t = {"cvr_relaxed": {k: T05.ms([r["cvr_relaxed"][k] for r in rl]) for k in rl[0]["cvr_relaxed"]},
         "path_coverage": {k: T05.ms([r["path_coverage"][k] for r in rl]) for k in rl[0]["path_coverage"]}}
    if "n_target_blocked" in rl[0]:
        t["n_target_blocked"] = T05.ms([r["n_target_blocked"] for r in rl])
        t["n_target_blocked_by_scenario"] = {g: T05.ms([r["n_target_blocked_by_scenario"][g] for r in rl])
                                             for g in rl[0]["n_target_blocked_by_scenario"]}
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    a = ap.parse_args()
    out = (ROOT / a.dir) if not Path(a.dir).is_absolute() else Path(a.dir)
    assert out.is_dir()
    tag = E.now_tag()
    log = E.Log(out / f"tong_hop_{tag}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_tong_hop_{tag}.txt", "w", encoding="utf-8"))
    fin = tomllib.loads((ROOT / "ai" / "config" / "cakg_final.toml").read_text(encoding="utf-8"))
    B, bseed = fin["chung"]["bootstrap_B"], fin["chung"]["bootstrap_seed"]
    git = E.git_state()
    log(f"tong_hop_test_cakg_v3 | clone git {git} | {out.name} | script sha256 {E.sha256(Path(__file__))[:12]} | "
        f"B {B}, seed {bseed} (cakg_final.toml)")
    # kiểm val: đọc "check" trong val_s<seed>/result.json (08/11: b5 chạy mỗi seed một tiến trình, kế hoạch 8.5)
    metas = sorted(out.glob("meta_cham_*.json"))
    val_check = {}
    for s in SEEDS:
        vd = out / f"val_s{s}"
        rv = json.loads((vd / "result.json").read_text(encoding="utf-8"))
        for br in (PRE, Q):
            for fn, h in rv[br]["arrays_sha256"].items():
                assert E.sha256(vd / fn) == h, f"sha256 mảng val khác: {vd / fn}"
        val_check[str(s)] = rv["check"]
    assert all(v["pass"] for v in val_check.values()) and len(val_check) == 5, "kiểm val chưa đủ 5 seed ĐẠT"
    meta_c = {"val_check": val_check}
    log("kiểm val: val_s1..5/result.json có 'check' ĐẠT, sha256 mảng val khớp")

    # CaKG-Rec v2 A: kết quả từng seed, kiểm sha256 mảng
    results, per_seed = {br: [] for br in BR}, {br: [] for br in BR}
    for s in SEEDS:
        sd = out / f"cakg_s{s}"
        rs = json.loads((sd / "result.json").read_text(encoding="utf-8"))
        for br in BR:
            for k in ("arrays_sha256", "arrays_sha256_extra"):
                for fn, h in rs[br][k].items():
                    assert E.sha256(sd / fn) == h, f"sha256 mảng khác: {sd / fn}"
            results[br].append(rs[br])
            per_seed[br].append((s, rs[br]))
    log("CaKG-Rec v2 A: result.json + sha256 mảng 5 seed × 3 nhánh khớp")
    T = T05.build_tables(results)
    X = {br: extra_tables(results[br]) for br in BR}

    # LightGCN v3 (b1) và CaKG-Rec v1 (15/10): bảng để đặt cạnh
    ls = sorted(LGCN_DIR.glob("summary_test_*.json"))
    assert len(ls) == 1, f"cần đúng 1 summary_test LightGCN v3 (chạy b1 trước): {ls}"
    TL = json.loads(ls[0].read_text(encoding="utf-8"))["tables"]
    os_ = sorted(OLD_CAKG.glob("summary_test_*.json"))
    assert len(os_) == 1
    S1 = json.loads(os_[0].read_text(encoding="utf-8"))
    TV1, XV1 = S1["tables"], S1["extra"]
    log(f"LightGCN v3: {ls[0].name} sha256 {E.sha256(ls[0])[:12]} | CaKG-Rec v1: {M.rel(os_[0].relative_to(SRC))}")

    # mảng từng người
    def arr(d, br, nm):
        return np.load(d / f"test_{br}_{nm}.npy")

    lg_dirs = []
    for s in SEEDS:
        d = LGCN_DIR / f"lightgcn_s{s}"
        rs = json.loads((d / "result.json").read_text(encoding="utf-8"))
        for br in (PRE, Q):
            for fn, h in rs[br]["arrays_sha256"].items():
                assert E.sha256(d / fn) == h, f"sha256 mảng LightGCN khác: {d / fn}"
        lg_dirs.append(d)
    ck_dirs = [out / f"cakg_s{s}" for s in SEEDS]
    ev = E.EvalContext("test")
    users = ev.split.users
    for d in ck_dirs + lg_dirs:
        for br in (PRE, Q):
            assert np.array_equal(arr(d, br, "users"), users)
    body = np.array([u in ev.bodies for u in users.tolist()])
    lab = {int(u): g for u, g in zip(users.tolist(), ev.scn_lab.tolist())}
    TN.mem(log, "sau khi nạp mảng")

    def series(dirs, br, f):
        return np.mean([f(arr(d, br, "rank_full"), 10) for d in dirs], axis=0)

    def cvr(dirs, br):
        return (sum(arr(d, br, "cvr_n_viol_at10").astype(np.float64) for d in dirs),
                sum(arr(d, br, "cvr_n_lenses_at10").astype(np.float64) for d in dirs))

    def lens_only(dirs, br, g):
        su = arr(dirs[0], br, "scn_users")
        for d in dirs:
            assert np.array_equal(arr(d, br, "scn_users"), su)
        gs = np.array([lab[int(u)] == g for u in su])
        return np.mean([hit(arr(d, br, "rank_lens_only"), 10) for d in dirs], axis=0)[gs], su

    comps, per_model = [], []

    def add(cid, name, metric, set_name, bs, a_, b_):
        v = bs[f"{a_} - {b_}"]
        comps.append({"id": cid, "name": name, "metric": metric, "set": set_name, "diff": v[0], "ci": [v[1], v[2]],
                      "khac_0": bool(v[1] > 0 or v[2] < 0), "a": bs[a_], "b": bs[b_]})
        log(f"  {cid:<3} {name:<48} {metric:<16} {set_name:<30} hiệu {v[0]:+.5f} [{v[1]:+.5f}, {v[2]:+.5f}] "
            f"{'KHÁC 0' if (v[1] > 0 or v[2] < 0) else 'chứa 0'} | {bs[a_][0]:.5f} vs {bs[b_][0]:.5f}")

    n_all, n_b = f"mọi người dùng ({len(users):,})", f"người có thân ({int(body.sum()):,})"
    t0 = time.time()
    log("\nMọi người dùng:")
    ser = {"cakg_q|r": (series(ck_dirs, Q, hit), None), "cakg_q|n": (series(ck_dirs, Q, ndcg), None),
           "lgcn|r": (series(lg_dirs, PRE, hit), None), "lgcn|n": (series(lg_dirs, PRE, ndcg), None),
           "lgcn_q|r": (series(lg_dirs, Q, hit), None), "lgcn_q|n": (series(lg_dirs, Q, ndcg), None)}
    bs = E.bootstrap_paired(ser, pairs=[("cakg_q|r", "lgcn|r"), ("cakg_q|n", "lgcn|n"), ("cakg_q|r", "lgcn_q|r"),
                                        ("cakg_q|n", "lgcn_q|n")], B=B, seed=bseed)
    add("C1", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3", "Recall@10", n_all, bs, "cakg_q|r", "lgcn|r")
    add("C1", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3", "NDCG@10", n_all, bs, "cakg_q|n", "lgcn|n")
    add("C2", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3 + mặt nạ", "Recall@10", n_all, bs, "cakg_q|r", "lgcn_q|r")
    add("C2", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3 + mặt nạ", "NDCG@10", n_all, bs, "cakg_q|n", "lgcn_q|n")
    per_model += [{"set": "mọi người dùng", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                  if " - " not in k]
    log(f"  ({time.time() - t0:.0f}s)")

    log("\nNgười có thân:")
    cq, cl = cvr(ck_dirs, PRE), cvr(lg_dirs, PRE)
    ser = {"cakg_q|r": (ser["cakg_q|r"][0][body], None), "cakg_q|n": (ser["cakg_q|n"][0][body], None),
           "lgcn_q|r": (ser["lgcn_q|r"][0][body], None), "lgcn_q|n": (ser["lgcn_q|n"][0][body], None),
           "cakg_pre|cvr": (cq[0][body], cq[1][body]), "lgcn_pre|cvr": (cl[0][body], cl[1][body])}
    bs = E.bootstrap_paired(ser, pairs=[("cakg_q|r", "lgcn_q|r"), ("cakg_q|n", "lgcn_q|n"),
                                        ("cakg_pre|cvr", "lgcn_pre|cvr")], B=B, seed=bseed)
    add("C2", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3 + mặt nạ", "Recall@10", n_b, bs, "cakg_q|r", "lgcn_q|r")
    add("C2", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3 + mặt nạ", "NDCG@10", n_b, bs, "cakg_q|n", "lgcn_q|n")
    add("C3", "CaKG-Rec v2 A (trước) − LightGCN v3 (trước)", "CVR_strict@10", n_b, bs, "cakg_pre|cvr", "lgcn_pre|cvr")
    per_model += [{"set": "người có thân", "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                  if " - " not in k]

    for g in ("lap_duoc", "khong_lap_duoc"):
        cq_, su = lens_only(ck_dirs, Q, g)
        lq_, su2 = lens_only(lg_dirs, Q, g)
        lp_, su3 = lens_only(lg_dirs, PRE, g)
        assert np.array_equal(su, su2) and np.array_equal(su, su3)
        log(f"\nKịch bản {g}, chỉ ống:")
        bs = E.bootstrap_paired({"cakg_q": (cq_, None), "lgcn_q": (lq_, None), "lgcn": (lp_, None)},
                                pairs=[("cakg_q", "lgcn_q"), ("cakg_q", "lgcn")], B=B, seed=bseed)
        nset = f"kịch bản {g} ({len(cq_):,})"
        add("C6", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3 + mặt nạ", "Recall@10 chỉ ống", nset, bs, "cakg_q", "lgcn_q")
        add("C6", "CaKG-Rec v2 A (mặt nạ) − LightGCN v3", "Recall@10 chỉ ống", nset, bs, "cakg_q", "lgcn")
        per_model += [{"set": nset, "series": k, "value": v[0], "ci": [v[1], v[2]]} for k, v in bs.items()
                      if " - " not in k]
    log(f"  bootstrap xong ({time.time() - t0:.0f}s)")
    TN.mem(log, "sau bootstrap")

    # -- bảng
    f = T05.fmt
    rows = [(NAME[b], T[b], X[b]) for b in BR] + \
        [("LightGCN v3", TL["truoc_mat_na"], None), ("LightGCN v3 + mặt nạ QĐ 4-9", TL["mat_na_qd49"], None)] + \
        [(f"CaKG-Rec v1 (test 15/10, 3 seed), {lb}", TV1[f"cakg|{b}"], XV1[f"cakg|{b}"])
         for b, lb in (("truoc_mat_na", "trước mặt nạ"), ("mat_na_qd49", "mặt nạ QĐ 4-9"), ("mat_na_exists", "mặt nạ ∃b"))]
    L = ["# CaKG-Rec v2 A (lens_gate, λ1 = 0,1) — kết quả test, 5 seed (cham_test_cakg_v3.py + tong_hop_test_cakg_v3.py)", "",
         "**Test không mù** (test đã được chấm và đọc 09/10, 15/10; CaKG-Rec v2 chấm test lần đầu). Mọi lựa chọn chỉ dựa "
         "trên val. Trung bình ± độ lệch chuẩn mẫu (ddof = 1) qua 5 seed. CaKG-Rec v1 (3 seed, trần 300) chỉ để mô tả.", "",
         "## 1. Kiểm val chấm lại từ best.pt", "", "| Seed | Nhánh | NDCG@20 chấm lại | result.json | lệch lớn nhất | "
         "người có hạng khác | ĐẠT? |", "|---|---|---|---|---|---|---|"]
    for s, v in sorted(meta_c["val_check"].items(), key=lambda x: int(x[0])):
        for br in (PRE, Q):
            c = v[br]
            L.append(f"| {s} | {br} | {c['ndcg20_new']:.6f} | {c['ndcg20_old']:.6f} | {c['max_abs']:.2e} | "
                     f"{c['n_rank_diff']:,} | {'ĐẠT' if c['pass'] else 'KHÔNG'} |")
    L += ["", "## 2. Bảng chính (full ranking, mọi người dùng 67.661; CVR@10 người có thân)", "",
          "| Mô hình | Recall@5 | NDCG@5 | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | Chỉ ống R@10, lắp được | "
          "Chỉ ống R@10, không lắp được |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lb, t, _ in rows:
        sc = t["scenario"]
        L.append(f"| {lb} | " + " | ".join(f(t["full"][f"{x}@{k}"]) for k in (5, 10, 20) for x in ("recall", "ndcg"))
                 + f" | {f(t['cvr']['cvr@10'])} | {f(sc['lap_duoc']['lens_only']['recall@10'])} | "
                 f"{f(sc['khong_lap_duoc']['lens_only']['recall@10'])} |")
    L += ["", "### Từng seed (CaKG-Rec v2 A)", "", "| Nhánh | Seed | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | "
          "PC@10 |", "|---|---|---|---|---|---|---|---|"]
    for br in BR:
        for s, r in per_seed[br]:
            L.append(f"| {br} | {s} | {r['full']['recall@10']:.4f} | {r['full']['ndcg@10']:.4f} | {r['full']['recall@20']:.4f} | "
                     f"{r['full']['ndcg@20']:.4f} | {r['cvr']['cvr@10']:.4f} | {r['path_coverage']['pc@10']:.4f} |")
    L += ["", "## 3. CVR strict / relaxed R1 (relaxed chính) / R2 (phụ) @10, người có thân", "",
          "| Mô hình | strict | R1 | R2 | vi phạm | nới R1 | nới R2 | ống chấm được |", "|---|---|---|---|---|---|---|---|"]
    for lb, _, x in rows:
        if x is not None:
            r = x["cvr_relaxed"]
            L.append(f"| {lb} | {f(r['cvr_strict@10'])} | {f(r['cvr_relaxed_r1@10'])} | {f(r['cvr_relaxed_r2@10'])} | "
                     f"{f(r['n_violations@10'], 1)} | {f(r['n_relaxed_r1@10'], 1)} | {f(r['n_relaxed_r2@10'], 1)} | "
                     f"{f(r['n_lenses@10'], 1)} |")
    L += ["", "## 4. Mặt nạ: người có item cần đoán bị chặn", "", "| Mô hình | tổng | lắp được | không lắp được | "
          "không phán được |", "|---|---|---|---|---|"]
    for lb, _, x in rows:
        if x is not None and "n_target_blocked" in x:
            b = x["n_target_blocked_by_scenario"]
            L.append(f"| {lb} | {f(x['n_target_blocked'], 1)} | {f(b['lap_duoc'], 1)} | {f(b['khong_lap_duoc'], 1)} | "
                     f"{f(b['khong_phan_duoc'], 1)} |")
    L += ["", "## 5. Path Coverage (người có thân)", "", "| Mô hình | PC@10 | PC_ngắn@10 | PC_mọi_sp@10 | PC@5 | PC_ngắn@5 |",
          "|---|---|---|---|---|---|"]
    for lb, _, x in rows:
        if x is not None:
            p = x["path_coverage"]
            L.append(f"| {lb} | {f(p['pc@10'])} | {f(p['pc_ngan@10'])} | {f(p['pc_moi_sp@10'])} | {f(p['pc@5'])} | "
                     f"{f(p['pc_ngan@5'])} |")
    L += ["", "## 6. Kịch bản \"ống cho người đã có thân\", chỉ ống", "", "| Nhóm | Mô hình | Recall@10 | NDCG@10 | "
          "Recall@20 | NDCG@20 | CVR@10 |", "|---|---|---|---|---|---|---|"]
    for g in ("lap_duoc", "khong_lap_duoc"):
        for lb, t, _ in rows:
            s_ = t["scenario"][g]
            L.append(f"| {g} | {lb} | " + " | ".join(f(s_["lens_only"][x]) for x in ("recall@10", "ndcg@10", "recall@20",
                                                                                     "ndcg@20"))
                     + f" | {f(s_['lens_only_cvr']['cvr@10'])} |")
    L += ["", "## 7. Loại sản phẩm trong top-10; sampled 1+99 (số phụ)", "", "| Mô hình | thân | ống | phụ kiện | khác | "
          "Hit@10 sampled | NDCG@10 sampled |", "|---|---|---|---|---|---|---|"]
    for lb, t, _ in rows:
        tm, s_ = t["top10_type_mix"], t["sampled_1_99"]
        L.append(f"| {lb} | " + " | ".join(f(tm[c], 2) for c in ("than", "ong", "phu_kien", "khac"))
                 + f" | {f(s_['hit@10'])} | {f(s_['ndcg@10'])} |")
    L += ["", f"## 8. So sánh đăng ký trước (K = 10), bootstrap ghép cặp B = {B}, seed {bseed}", "",
          "LightGCN = LightGCN v3 (5 seed, cùng tập test). C4, C5, C7, C8, C9 chưa có (thiếu ablation / R-GCN / KGAT v3, "
          "Faithfulness).", "",
          "| # | So sánh | Chỉ số | Tập | A | B | Hiệu A − B | Khoảng 95% | Khác 0? |", "|---|---|---|---|---|---|---|---|---|"]
    order = {"C1": 1, "C2": 2, "C3": 3, "C6": 6}
    for r in sorted(comps, key=lambda r: order[r["id"]]):
        L.append(f"| {r['id']} | {r['name']} | {r['metric']} | {r['set']} | {r['a'][0]:.5f} | {r['b'][0]:.5f} | "
                 f"{r['diff']:+.5f} | [{r['ci'][0]:+.5f}, {r['ci'][1]:+.5f}] | {'có' if r['khac_0'] else 'không'} |")
    L.append(f"\nSố khoảng tin cậy: {len(comps)}.")
    md = "\n".join(L) + "\n"
    meta = {"git_clone": git, "dir": out.name, "meta_cham": [m.name for m in metas], "val_check": val_check, "lightgcn_summary": ls[0].name,
            "lightgcn_summary_sha256": E.sha256(ls[0]), "cakg_v1_summary": M.rel(os_[0].relative_to(SRC)),
            "B": B, "bootstrap_seed": bseed, "finished": time.strftime("%Y-%m-%d %H:%M:%S"),
            "peak_ram_gb": {"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)}}
    (out / f"summary_test_{tag}.json").write_text(json.dumps(
        {"meta": meta, "tables": T, "extra": X, "per_seed": {br: [{"seed": s, **r["full"]} for s, r in per_seed[br]]
                                                             for br in BR},
         "comparisons": comps, "per_model": per_model}, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"summary_test_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'summary_test_{tag}.md'} | ĐỈNH RAM: working set {TN.PEAK['ws']:.2f} GB, commit riêng "
        f"{TN.PEAK['commit']:.2f} GB")
    log.close()


if __name__ == "__main__":
    main()
