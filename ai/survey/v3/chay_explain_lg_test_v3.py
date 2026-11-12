"""
chay_explain_lg_test_v3.py -- C9-LG trên test cho hệ thống cuối v3 = LightGCN v3 (λ2 1e-3, 5 seed) + mặt nạ QĐ 4-9, đúng
như C9-LG đợt 16/10 (docs/reviews/final_system_explain_plan.md, ai/pipeline/09_explain_lightgcn.py), chỉ đổi checkpoint
và mảng test sang bản v3 (12/11/2026). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 12.

Ví dụ: u có D750, D500 (cả hai lắp được ống l trong top-10 sau mặt nạ); e_D750ᵀe_l = 1,2 > e_D500ᵀe_l = 0,4 -> b* = D750.
Bỏ cạnh (u, D750) khỏi đồ thị train, lan truyền lại 3 lớp cùng tham số, chấm lại riêng u: l rơi khỏi top-10 -> FS_PN = 1.
Đối chứng b' = D500 làm y hệt. C9-LG = FS_PN(b*) − FS_PN(b'), bootstrap ghép cặp B = 2.000, seed 20261009.

Dùng lại nguyên hàm của 09_explain_lightgcn.py (không sửa): LGExplainer, AdjBuilder, propagate, faithfulness_lg,
summarize. Vòng lặp chính viết lại ở đây vì main() của 09 gắn cứng với n5_final.toml và mảng 15/10; phần câu, kiểm sự
kiện, Faithfulness giống hệt main() của 09. Khác 16/10: b1 không lưu pc_counts -> PC chỉ tính lại và báo; không đo độ trễ.

Các bước (--phase):
  seed    : một seed một tiến trình (GPU). Kiểm: sha256 best.pt = RUNS của cham_test_lightgcn_v3.py, cfg = cfg chốt; mảng
            test b1 (mat_na_qd49 users, top20_full) khớp sha256 result.json; embedding lan truyền lại khớp emb_s<s>.npz của
            b1 (lệch ≤ 1e-5, không thì EXIT 3); cây git clone sạch. Đã có summary.json -> bỏ qua; thư mục dở -> đổi tên.
  tong_hop: CPU, chỉ đọc: bảng 5 seed như b11; đặt cạnh (mô tả) C9 CaKG-Rec v2 A (b11) và C9-LG 16/10. Lỗi sự kiện > 0
            -> EXIT 3 (số vẫn ghi).
Đầu ra: results/v3/explain_lg_test_<nhãn>/ trong clone. Repo gốc chỉ ĐỌC.
Chạy (từ camera-store-test, nên chạy bằng chay\\b17_c9lg_test.bat):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/chay_explain_lg_test_v3.py --label 20261112 --phase seed --seed-only 1
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (RUNS, WANT_CFG, E, C, EC, đường dẫn)
import cham_test_cakg_v3 as K  # noqa: E402  (set_aside, write_json)

import argparse  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

E, C, EC, SRC, ROOT = M.E, M.C, M.EC, M.SRC, M.ROOT
X9 = importlib.import_module("09_explain_lightgcn")
LG = ROOT / "results" / "v3" / "test_lightgcn_20261107_lan1"       # mảng test b1 + embedding đã lưu
BR = "mat_na_qd49"
MAX_FAITH = 2000
EMB_TOL = 1e-5
X9_SHA_LF_16_10 = "adea895ab1fbefe1453cdbbad172faeab453365678d4f87650b6564e6fa947b9"   # bản chạy 16/10 (log)
B11 = ROOT / "results" / "v3" / "explain_test_20261112"              # C9 CaKG-Rec v2 A (b11), chỉ đặt cạnh
OLD = SRC / "results" / "final_system" / "explain_test_20261016"      # C9-LG 16/10 (LightGCN n5, 3 seed), chỉ đặt cạnh


def done(sd):
    return all((sd / f).exists() for f in ("summary.json", "explanations.jsonl", "faithfulness_pairs.npz"))


def phase_seed(a, out):
    seed = a.seed_only
    run = M.RUNS[seed - 1]
    assert run[0] == seed
    sd = out / f"lightgcn_s{seed}"
    if done(sd):
        print(f"seed {seed}: đã có {sd / 'summary.json'} -> bỏ qua", flush=True)
        sys.exit(0)
    assert E.DEVICE.type == "cuda", "cần GPU"
    git = E.git_state()
    me = Path(__file__).resolve()
    git["script_tracked"] = subprocess.run(["git", "ls-files", "--error-unmatch", str(me)], cwd=ROOT,
                                           capture_output=True).returncode == 0
    if (git["dirty"] or not git["script_tracked"]) and not a.allow_dirty:
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    tag = E.now_tag()
    name = f"seed_s{seed}_{tag}"
    log = E.Log(out / f"run_{name}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_{name}.txt", "w", encoding="utf-8"), gpu=True)
    t0 = time.time()
    x9_lf = M.sha_lf(X9.__file__)
    log(f"chay_explain_lg_test_v3 | seed {seed} | clone git {git} | {M.meta_dev()} | torch {torch.__version__} | script "
        f"sha256 {E.sha256(me)[:12]} | 09_explain_lightgcn.py sha256 LF {x9_lf[:12]} "
        f"({'= bản 16/10' if x9_lf == X9_SHA_LF_16_10 else 'KHÁC bản 16/10'})")
    assert x9_lf == X9_SHA_LF_16_10, "09_explain_lightgcn.py khác bản chạy 16/10"

    # ---- kiểm checkpoint, mảng b1 -------------------------------------------------------------------------
    d = SRC / run[1]
    c = json.loads((d / "config.json").read_text(encoding="utf-8"))
    cfg = dict(c["cfg"])
    assert cfg.pop("seed") == seed and cfg == M.WANT_CFG, f"cfg khác cfg chốt: {d}"
    sv = LG / f"lightgcn_s{seed}"
    r = json.loads((sv / "result.json").read_text(encoding="utf-8"))[BR]
    assert r["checkpoint"]["dir"] == run[1] and r["checkpoint"]["seed"] == seed, r["checkpoint"]
    arr = {}
    for nm in ("users", "top20_full"):
        fn = sv / f"test_{BR}_{nm}.npy"
        assert E.sha256(fn) == r["arrays_sha256"][fn.name], f"sha256 khác result.json: {fn}"
        arr[nm] = np.load(fn)
    em = json.loads((LG / f"emb_s{seed}.json").read_text(encoding="utf-8"))
    npz = LG / f"emb_s{seed}.npz"
    assert em["best_pt_sha256"] == run[2] and E.sha256(npz) == em["embeddings_sha256"] == r["checkpoint"]["embeddings_sha256"]
    log(f"  best.pt {M.rel(run[1])} (best epoch {run[3]}), cfg = cfg chốt | top-20 sau mặt nạ: "
        f"{M.rel(sv.relative_to(ROOT))}/test_{BR}_*.npy (sha256 khớp result.json) | emb_s{seed}.npz sha256 khớp")
    K.set_aside(sd, tag, log)
    if sd.exists():
        sd.rmdir()

    train = C.load_train()
    ev = E.EvalContext("test", train)
    assert np.array_equal(arr["users"], ev.split.users)
    pctx = EC.PathContext(train, ev.item_type)
    H = X9.CK.build_h()
    has = EC.h_edge_checker(H)
    order = list(H.node_names["usecase"])
    masks = EC.masks_on_device(ev)
    adjb = X9.AdjBuilder(train)
    m, _, sha = EC.load_lightgcn(d, train, expect_sha=run[2])
    eU0, eI0 = X9.propagate(m, m.adj)
    z = np.load(npz)
    mx = max(float(np.abs(eU0.cpu().numpy() - z["eU"]).max()), float(np.abs(eI0.cpu().numpy() - z["eI"]).max()))
    log(f"  embedding lan truyền lại (09.propagate) so với emb_s{seed}.npz của b1: lệch lớn nhất {mx:.2e} "
        f"({'ĐẠT' if mx <= EMB_TOL else 'KHÔNG ĐẠT'}, ngưỡng {EMB_TOL:g})")
    if mx > EMB_TOL:
        log("DỪNG: mô hình nạp khác mô hình đã chấm (EXIT 3).")
        log.close()
        sys.exit(3)
    top = arr["top20_full"]

    # ---- như main() của 09_explain_lightgcn.py ---------------------------------------------------------------
    pc, _ = EC.pc_from_top(ev.split.users, top, ev.bodies, ev.item_type, ev.ctx, pctx)
    log(f"  PC@10 {pc['pc@10']:.4f}, PC_ngắn@10 {pc['pc_ngan@10']:.4f}, PC@5 {pc['pc@5']:.4f} (tính lại từ top-10 đã lưu; "
        f"b1 không lưu pc_counts để so)")
    xp = X9.LGExplainer(eI0.cpu(), ev.bodies, pctx, order)
    expls, n_err, n_lens = [], 0, 0
    t = time.time()
    for rr, u in enumerate(ev.split.users.tolist()):
        if u not in ev.bodies:
            continue
        for l in top[rr, :10].tolist():
            if ev.item_type[l] != 1:
                continue
            n_lens += 1
            ex = xp.explain(u, l)
            if ex is None:
                continue
            sent = EC.sentence(ex, pctx)
            err = EC.verify_explanation(ex, sent, pctx, has)
            n_err += len(err)
            if err and n_err <= 20:
                log(f"  LỖI (u {u}, l {l}): {err}")
            ex["sentence"], ex["errors"] = sent, err
            expls.append(ex)
    n_full = sum(e["c_star"] is not None for e in expls)
    n_tie = sum(len(e["cand_bodies"]) > 1 and sorted(e["e_score"].values())[-1] == sorted(e["e_score"].values())[-2]
                for e in expls)
    log(f"  câu: {len(expls):,} / {n_lens:,} ống (người có thân, top-10 sau mặt nạ); đủ 3 bước {n_full:,}; "
        f"lỗi sự kiện {n_err}; b* phải phá hòa {n_tie} ({time.time() - t:.1f}s)")
    pairs = EC.sample_faith_pairs(expls, MAX_FAITH)
    t = time.time()
    fs = X9.faithfulness_lg(m, adjb, ev, pairs, *masks["qd49"], eU0, eI0, np.random.default_rng(EC.FAITH_SEED))
    sm = X9.summarize(fs)
    log(f"  Faithfulness ({time.time() - t:.1f}s): lấy {sm['n_pairs_sampled']:,} cặp (seed {EC.FAITH_SEED}); chấm lại "
        f"không bỏ gì mà l rơi khỏi top-10: {sm['n_excluded_base_not_in_top10']} (loại); còn {sm['n_pairs']:,}")
    log(f"  FS_PN@10 = {sm['fs_pn']:.4f}, ΔS = {sm['dS_mean']:.5f} | 1 thân: {sm['n_pairs_mot_than']:,} cặp, FS_PN "
        f"{sm['fs_pn_mot_than']:.4f} | ≥ 2 thân: {sm['n_pairs_tu_hai_than']:,} cặp, FS_PN {sm['fs_pn_tu_hai_than']:.4f}")
    for k_, v in sm.get("c9_lg", {}).items():
        log(f"    C9-LG {k_}: {v[0]:.4f} [{v[1]:.4f}; {v[2]:.4f}] ({sm['n_pairs_with_ctrl_body']:,} cặp có b')")
    if sm["c9_chi_mo_ta"]:
        log(f"  C9-LG: dưới {EC.C9_MIN_PAIRS} cặp có đối chứng thân -> CHỈ MÔ TẢ")
    sd.mkdir()
    with open(sd / "explanations.jsonl", "x", encoding="utf-8") as f:
        for e in expls:
            f.write(json.dumps({k: (v if not isinstance(v, dict) else {str(b): c_ for b, c_ in v.items()})
                                for k, v in e.items()}, ensure_ascii=False) + "\n")
    np.savez(sd / "faithfulness_pairs.npz", **fs)
    res = {"split": "test", "seed": seed, "git": git, "run_dir": run[1], "best_pt_sha256": sha, "cfg": c["cfg"],
           "saved_dir": M.rel(sv.relative_to(ROOT)), "emb_max_abs_diff": mx, "n_lenses_body_users_top10": n_lens,
           "n_explanations": len(expls), "n_full_path": n_full, "n_fact_errors": n_err, "n_bstar_tie_broken": n_tie,
           "path_coverage_recomputed": pc, "faithfulness": sm, "explanations_sha256": E.sha256(sd / "explanations.jsonl"),
           "faithfulness_pairs_sha256": E.sha256(sd / "faithfulness_pairs.npz"), "script_sha256": E.sha256(me),
           "x9_sha256_lf": x9_lf, "device": M.meta_dev(), "torch": torch.__version__,
           "minutes": round((time.time() - t0) / 60, 1),
           "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 12"}
    K.write_json(sd / "summary.json", res, tag)                 # ghi sau cùng: có file = seed đã xong
    log(f"-> seed {seed} xong ({res['minutes']} phút), EXIT 0")
    log.close()
    sys.exit(0)


def ci(v):
    return "—" if v is None else f"{v[0]:+.4f} [{v[1]:+.4f}; {v[2]:+.4f}]"


def phase_tong_hop(a, out):
    tag = E.now_tag()
    log = E.Log(out / f"tong_hop_{tag}.log")
    log(f"chay_explain_lg_test_v3 | tổng hợp C9-LG | clone git {E.git_state()} | script sha256 "
        f"{E.sha256(Path(__file__))[:12]}")
    rows, bad = [], []
    for seed, d, sha, *_ in M.RUNS:
        sd = out / f"lightgcn_s{seed}"
        assert done(sd), f"DỪNG: seed {seed} chưa chạy xong ({sd})"
        s = json.loads((sd / "summary.json").read_text(encoding="utf-8"))
        assert s["seed"] == seed and s["best_pt_sha256"] == sha and s["run_dir"] == d and not s["git"]["dirty"], sd
        assert E.sha256(sd / "explanations.jsonl") == s["explanations_sha256"], sd
        assert E.sha256(sd / "faithfulness_pairs.npz") == s["faithfulness_pairs_sha256"], sd
        f = s["faithfulness"]
        c9 = f.get("c9_lg", {})
        if s["n_fact_errors"]:
            bad.append(f"seed {seed}: {s['n_fact_errors']} lỗi sự kiện")
        row = {"seed": seed, "n_explanations": s["n_explanations"], "n_full_path": s["n_full_path"],
               "n_fact_errors": s["n_fact_errors"], "pc@10": s["path_coverage_recomputed"]["pc@10"],
               "n_sampled": f["n_pairs_sampled"], "n_excluded": f["n_excluded_base_not_in_top10"], "n_pairs": f["n_pairs"],
               "fs_pn": f["fs_pn"], "dS_mean": f["dS_mean"], "n_mot_than": f["n_pairs_mot_than"],
               "fs_pn_mot_than": f["fs_pn_mot_than"], "n_tu_hai_than": f["n_pairs_tu_hai_than"],
               "fs_pn_tu_hai_than": f["fs_pn_tu_hai_than"], "n_ctrl": f["n_pairs_with_ctrl_body"],
               "expl": c9.get("expl"), "ctrl": c9.get("ctrl"), "c9_lg": c9.get("expl - ctrl"),
               "dS_diff": c9.get("dS_expl - dS_ctrl"), "c9_chi_mo_ta": f["c9_chi_mo_ta"]}
        row["chua_0"] = None if row["c9_lg"] is None else bool(row["c9_lg"][1] <= 0 <= row["c9_lg"][2])
        p = B11 / f"cakg_s{seed}" / "summary.json"
        if p.exists():
            fb = json.loads(p.read_text(encoding="utf-8"))["faithfulness"]
            row["c9_cakg_b11"] = fb.get("bootstrap_ctrl_body", {}).get("expl - ctrl")
            row["n_ctrl_cakg_b11"] = fb["n_pairs_with_ctrl_body"]
        rows.append(row)
        log(f"  seed {seed}: {row['n_explanations']:,} câu, lỗi {row['n_fact_errors']} | PC@10 {row['pc@10']:.4f} | "
            f"FS_PN@10 {row['fs_pn']:.4f} trên {row['n_pairs']:,} cặp (loại {row['n_excluded']}) | 1 thân {row['n_mot_than']:,} "
            f"(FS_PN {row['fs_pn_mot_than']:.4f}), ≥ 2 thân {row['n_tu_hai_than']:,} (FS_PN {row['fs_pn_tu_hai_than']:.4f}) | "
            f"C9-LG {ci(row['c9_lg'])} {'chứa 0' if row['chua_0'] else 'KHÁC 0'}" + (" (CHỈ MÔ TẢ)" if row["c9_chi_mo_ta"] else ""))
    old = {}
    if (OLD / "summary.json").exists():
        o = json.loads((OLD / "summary.json").read_text(encoding="utf-8"))
        old = {int(k): v["faithfulness"] for k, v in o["seeds"].items()}
    L = [f"# C9-LG trên test — hệ thống cuối v3 = LightGCN v3 + mặt nạ QĐ 4-9, 5 seed (nhãn {a.label})", "",
         "Như C9-LG 16/10 (`09_explain_lightgcn.py`, không sửa): b* = argmax e_bᵀe_l; bỏ cạnh (u, b*) khỏi đồ thị train, "
         "lan truyền lại, chấm lại riêng u; đối chứng b' rút đều trong các thân khác lắp được. C9-LG = FS_PN(b*) − FS_PN(b') "
         "trên cặp có b'; bootstrap ghép cặp B = 2.000, seed 20261009. Faithfulness trên tối đa 2.000 cặp có đường đủ 3 bước "
         "(seed 20261014); cặp mà l rơi khỏi top-10 khi chấm lại không bỏ gì bị loại. Dưới 30 cặp có b' -> chỉ mô tả.", "",
         "| Seed | Câu | Lỗi sự kiện | PC@10 | Cặp (loại) | FS_PN@10 | 1 thân: cặp / FS_PN | ≥ 2 thân: cặp / FS_PN | "
         "FS_PN b* | FS_PN b' | C9-LG [95%] | Chứa 0? | ΔS b* − b' [95%] |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['seed']} | {r['n_explanations']:,} | {r['n_fact_errors']} | {r['pc@10']:.4f} | {r['n_pairs']:,} "
                 f"({r['n_excluded']}) | {r['fs_pn']:.4f} | {r['n_mot_than']:,} / {r['fs_pn_mot_than']:.4f} | "
                 f"{r['n_tu_hai_than']:,} / {r['fs_pn_tu_hai_than']:.4f} | "
                 f"{'—' if r['expl'] is None else format(r['expl'][0], '.4f')} | "
                 f"{'—' if r['ctrl'] is None else format(r['ctrl'][0], '.4f')} | {ci(r['c9_lg'])} | "
                 f"{'—' if r['chua_0'] is None else ('có' if r['chua_0'] else 'KHÔNG')}"
                 f"{' (chỉ mô tả)' if r['c9_chi_mo_ta'] else ''} | {ci(r['dS_diff'])} |")
    m = [r["c9_lg"][0] for r in rows if r["c9_lg"]]
    if m:
        L += ["", f"Mô tả: C9-LG trung bình qua {len(m)} seed {np.mean(m):+.4f} (nhỏ nhất {min(m):+.4f}, lớn nhất "
              f"{max(m):+.4f}); seed có khoảng chứa 0: {sum(bool(r['chua_0']) for r in rows if r['c9_lg'])}/{len(m)}."]
    L += ["", "## Đặt cạnh (chỉ mô tả, không phải so sánh đăng ký)", "",
          "| Seed | C9-LG v3 (bảng trên) | C9 CaKG-Rec v2 A (b11) | C9-LG 16/10 (LightGCN n5) |", "|---|---|---|---|"]
    for r in rows:
        o = old.get(r["seed"], {}).get("c9_lg", {}).get("expl - ctrl")
        L.append(f"| {r['seed']} | {ci(r['c9_lg'])} | {ci(r.get('c9_cakg_b11'))} | {ci(o)} |")
    L += ["", "C9 của CaKG-Rec (b11) đo bằng 08_explain (bỏ cạnh của đường trong đồ thị H của CaKG), C9-LG bỏ cạnh (u, b) "
          "trong đồ thị tương tác của LightGCN: hai cách can thiệp khác nhau, chỉ đặt cạnh để đọc.",
          "", "KẾT LUẬN KIỂM: " + ("ĐẠT" if not bad else "KHÔNG ĐẠT: " + "; ".join(bad))]
    md = "\n".join(L) + "\n"
    (out / f"tong_hop_c9lg_{tag}.json").write_text(json.dumps({"rows": rows, "bad": bad, "label": a.label, "old_16_10": old},
                                                              indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"tong_hop_c9lg_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'tong_hop_c9lg_{tag}.md'}")
    log.close()
    sys.exit(3 if bad else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--phase", choices=["seed", "tong_hop"], required=True)
    ap.add_argument("--seed-only", type=int, default=None, choices=[1, 2, 3, 4, 5])
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    out = ROOT / "results" / "v3" / f"explain_lg_test_{a.label}"
    if a.phase == "seed":
        assert a.seed_only is not None, "--seed-only bắt buộc với --phase seed"
        phase_seed(a, out)
    else:
        phase_tong_hop(a, out)


if __name__ == "__main__":
    main()
