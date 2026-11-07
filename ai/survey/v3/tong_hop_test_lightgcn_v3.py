"""tong_hop_test_lightgcn_v3.py -- Bước 4 (tổng hợp 5 seed + bootstrap + bảng) của cham_test_lightgcn_v3.py, chạy riêng
từ các file ĐÃ LƯU của lần chấm test. KHÔNG nạp mô hình, KHÔNG chấm lại test, chạy CPU (numpy).

Vì sao có script này: lần chấm test 07/11 (results/v3/test_lightgcn_20261107_lan1) đã chấm xong val + test cả 5 seed và
lưu result.json + mảng từng người, rồi bị luồng canh chuỗi v3 ngắt ở đầu bước 4 (chuỗi chậm do dùng chung GPU). Bước 4
chỉ đọc mảng đã lưu nên chạy lại riêng bằng đúng các hàm của cham_test_lightgcn_v3.py (run_bootstrap, tables_md).

Chạy (từ thư mục camera-store-test):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/tong_hop_test_lightgcn_v3.py --dir results/v3/test_lightgcn_20261107_lan1
"""
import os
import sys
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (chỉ lấy hàm; không chạy main)

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

E, T05, SRC, BR = M.E, M.T05, M.SRC, M.BR


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    a = ap.parse_args()
    out = (M.ROOT / a.dir) if not Path(a.dir).is_absolute() else Path(a.dir)
    assert out.is_dir()
    log = E.Log(out / f"tong_hop_{E.now_tag()}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_tong_hop_{E.now_tag()}.txt", "w", encoding="utf-8"))
    git = E.git_state()
    log(f"tong_hop_test_lightgcn_v3 | clone git {git} | thư mục {out.name} | script sha256 "
        f"{E.sha256(Path(__file__))[:12]} | cham_test sha256 {E.sha256(Path(M.__file__))[:12]}")
    run_logs = sorted(out.glob("run_*.log"))
    log(f"log chấm gốc: {[p.name for p in run_logs]}")

    # kiểm val (tính lại từ mảng đã lưu, cùng công thức bước 2)
    valchk, embmeta = {}, {}
    for seed, d, h, bep, nd in M.RUNS:
        em = json.loads((out / f"emb_s{seed}.json").read_text(encoding="utf-8"))
        assert em["best_pt_sha256"] == h and E.sha256(out / f"emb_s{seed}.npz") == em["embeddings_sha256"]
        embmeta[seed] = em
        res = json.loads((out / f"val_s{seed}" / "result.json").read_text(encoding="utf-8"))
        old = json.loads((SRC / d / "result.json").read_text(encoding="utf-8"))["val"]["full"]
        mx = max(abs(res["full"][k] - old[k]) for k in old)
        r_new = np.load(out / f"val_s{seed}" / "val_rank_full.npy")
        r_old = np.load(SRC / d / "val_rank_full.npy")
        assert np.array_equal(np.load(out / f"val_s{seed}" / "val_users.npy"), np.load(SRC / d / "val_users.npy"))
        ndf = int((r_new != r_old).sum())
        ok = mx <= M.VAL_MAX_ABS and ndf <= M.VAL_MAX_FRAC_RANK * len(r_old)
        valchk[seed] = {"ndcg20_new": res["full"]["ndcg@20"], "ndcg20_old": old["ndcg@20"], "max_abs": mx,
                        "n_rank_diff": ndf, "n_users": int(len(r_old)), "pass": bool(ok)}
        log(f"  val seed {seed}: lệch {mx:.2e}, người có hạng khác {ndf}/{len(r_old)} -> {'ĐẠT' if ok else 'KHÔNG ĐẠT'}")
    assert all(v["pass"] for v in valchk.values())

    ev = E.EvalContext("test")
    TN.mem(log, "sau khi nạp tập test")
    results, per_seed, A, cmp_old = {br: [] for br in BR}, {br: [] for br in BR}, {br: [] for br in BR}, []
    for seed, d, *_ in M.RUNS:
        sd = out / f"lightgcn_s{seed}"
        rs = json.loads((sd / "result.json").read_text(encoding="utf-8"))
        for br in BR:
            r = rs[br]
            for fn, h in r["arrays_sha256"].items():
                assert E.sha256(sd / fn) == h, f"sha256 mảng khác: {sd / fn}"
            results[br].append(r)
            per_seed[br].append((seed, r))
            A[br].append(T05.load_arrays(sd, prefix=f"test_{br}_"))
            log(f"  test seed {seed} {br}: R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} "
                f"NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} | sha256 mảng khớp")
        if seed in (2, 3):
            for br, old in (("truoc_mat_na", M.OLD_N5 / f"lightgcn_s{seed}" / "rank_full.npy"),
                            ("mat_na_qd49", M.OLD_CAKG / f"lightgcn_s{seed}" / "test_mat_na_qd49_rank_full.npy")):
                n = int((np.load(sd / f"test_{br}_rank_full.npy") != np.load(old)).sum())
                cmp_old.append({"branch": br, "seed": seed, "n_diff": n, "old": M.rel(old.relative_to(SRC))})

    T = T05.build_tables(results)
    T["_blocked"] = {"n_target_blocked": T05.ms([r["n_target_blocked"] for r in results["mat_na_qd49"]]),
                     "by_scenario": {g: T05.ms([r["n_target_blocked_by_scenario"][g] for r in results["mat_na_qd49"]])
                                     for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")}}
    n5s, cks = sorted(M.OLD_N5.glob("summary_test_*.json")), sorted(M.OLD_CAKG.glob("summary_test_*.json"))
    assert len(n5s) == 1 and len(cks) == 1
    Told = {"truoc_mat_na": json.loads(n5s[0].read_text(encoding="utf-8"))["tables"]["LightGCN"],
            "mat_na_qd49": json.loads(cks[0].read_text(encoding="utf-8"))["tables"]["lightgcn|mat_na_qd49"]}
    OLD = {"truoc_mat_na": [T05.load_arrays(M.OLD_N5 / f"lightgcn_s{s}") for s in M.OLD_SEEDS],
           "mat_na_qd49": [T05.load_arrays(M.OLD_CAKG / f"lightgcn_s{s}", prefix="test_mat_na_qd49_")
                           for s in M.OLD_SEEDS]}
    boot = M.run_bootstrap(A, OLD, ev, log)
    for r in boot["comparisons"]:
        lo, hi = r["ci"]
        log(f"  {r['id']} {r['name']:<58} {r['metric']:<10} {r['set']:<28} hiệu {r['diff']:+.5f} "
            f"[{lo:+.5f}, {hi:+.5f}] {'KHÁC 0' if (lo > 0 or hi < 0) else 'chứa 0'}")
    TN.mem(log, "sau bootstrap")
    meta = {"git_clone": git, "dir": out.name, "run_logs": [p.name for p in run_logs],
            "note": "bước 4 chạy riêng từ file đã lưu; lần chấm gốc bị canh chuỗi v3 ngắt ở đầu bước 4",
            "device": "GPU NVIDIA GeForce GTX 1660 Ti (chấm), CPU (tổng hợp)", "torch": M.torch.__version__,
            "old_summaries": {M.rel(p.relative_to(SRC)): E.sha256(p) for p in (n5s[0], cks[0])},
            "peak_ram_gb_tong_hop": {"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)},
            "finished": time.strftime("%Y-%m-%d %H:%M:%S")}
    tag = E.now_tag()
    summary = {"meta": meta, "runs": [{"seed": s, "dir": d, "best_pt_sha256": h, "best_epoch": b, "val_ndcg20": n}
                                      for s, d, h, b, n in M.RUNS],
               "embeddings": embmeta, "val_check": valchk, "tables": T, "tables_old": Told, "bootstrap": boot,
               "compare_old_arrays": cmp_old}
    (out / f"summary_test_{tag}.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    md = M.tables_md(T, Told, boot, per_seed, valchk, cmp_old, meta)
    (out / f"summary_test_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'summary_test_{tag}.md'} | ĐỈNH RAM: working set {TN.PEAK['ws']:.2f} GB, commit riêng "
        f"{TN.PEAK['commit']:.2f} GB")
    log.close()


if __name__ == "__main__":
    main()
