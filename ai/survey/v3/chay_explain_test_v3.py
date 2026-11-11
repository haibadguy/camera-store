"""
chay_explain_test_v3.py -- C9 trên test cho CaKG-Rec v2 A (5 seed): chạy ai/pipeline/08_explain.py (KHÔNG sửa) cho từng
seed, rồi tổng hợp (12/11/2026). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 11.2;
docs/reviews/cakg_eval_plan.md mục 5, 8 (C9 = FS_PN@10 đường giải thích − đối chứng thân; dưới 30 cặp có đối chứng
thân thì chỉ báo mô tả).

Ví dụ: người có D750 và D500 (cả hai lắp được ống l), giải thích chọn b* = D750 -> bỏ cạnh của đường (D750, l, c*) xem l
còn trong top-10 không (FS_PN); đối chứng thân thay D750 bằng D500. C9 dương = đường được chọn cần thiết hơn đường đối
chứng.

Các bước (--phase):
  seed    : một seed một tiến trình (GPU, batch người dùng 256, faulthandler như b5). Kiểm sha256 best.pt = RUNS của b5
            (cham_test_cakg_v3.py), cây git clone sạch; gọi 08_explain.main() với --split test --allow-test --max-faith
            2000 --out-dir results/v3/explain_test_<nhãn>/cakg_s<s>. Đã có summary.json -> bỏ qua; thư mục dở -> đổi tên
            sang bên (không xóa) rồi chạy lại.
  tong_hop: CPU, chỉ đọc: bảng 5 seed (C9 từng seed, đối chứng nhãn, PC, lỗi sự kiện) + kiểm PC sau mặt nạ khớp mảng
            test b5 (cùng checkpoint, cùng top-10). Lỗi sự kiện > 0 hoặc số đếm PC lệch > 0,1% -> EXIT 3 (số vẫn ghi).
Repo gốc chỉ ĐỌC (best.pt). Chạy (từ camera-store-test, nên chạy bằng chay\\b11_c9_explain_test.bat):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/chay_explain_test_v3.py --label 20261112 --phase seed --seed-only 1
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (đường dẫn, E, C, EC)
import cham_test_cakg_v3 as K  # noqa: E402  (RUNS, set_aside, write_json — cùng cách của b5)

import argparse  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

E, C, EC, SRC, ROOT = M.E, M.C, M.EC, M.SRC, M.ROOT
B5 = ROOT / "results" / "v3" / "test_cakg_20261108"
MAX_FAITH = 2000
PC_TOL = 0.001                       # lệch tương đối tối đa của số đếm PC so với b5


def summary_ok(sd):
    p = sd / "summary.json"
    return p.exists() and (sd / "explanations.jsonl").exists() and (sd / "faithfulness_pairs.npz").exists()


def phase_seed(a, out):
    seed = a.seed_only
    run = K.RUNS[seed - 1]
    assert run[0] == seed
    sd = out / f"cakg_s{seed}"
    if summary_ok(sd):
        print(f"seed {seed}: đã có {sd / 'summary.json'} -> bỏ qua", flush=True)
        sys.exit(0)
    assert E.DEVICE.type == "cuda", "cần GPU (CPU crash trong torch.sort, 07/11)"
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
    d = SRC / run[1]
    sha = E.sha256(d / "best.pt")
    assert sha == run[2], f"sha256 best.pt khác RUNS của b5: {d}"
    src_git = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    log(f"chay_explain_test_v3 | seed {seed} | clone git {git} | repo gốc {src_git[:10]} (chỉ đọc) | {M.meta_dev()} | "
        f"torch {torch.__version__} | script sha256 {E.sha256(me)[:12]}")
    log(f"  best.pt {M.rel(Path(run[1]))} sha256 khớp RUNS b5 ({sha[:12]}), best epoch {run[3]}")
    K.set_aside(sd, tag, log)
    if sd.exists():                      # thư mục rỗng (tiến trình chết trước khi ghi gì): 08_explain không cho mkdir lại
        sd.rmdir()
    X = importlib.import_module("08_explain")
    argv = ["--run-dir", str(d), "--split", "test", "--allow-test", "--label", a.label, "--max-faith", str(MAX_FAITH),
            "--out-dir", str(sd)]
    log(f"  08_explain.py (sha256 {E.sha256(Path(X.__file__))[:12]}) {' '.join(argv)}")
    sys.argv = [X.__file__, *argv]
    X.main()
    assert summary_ok(sd), f"08_explain xong mà thiếu đầu ra: {sd}"
    s = json.loads((sd / "summary.json").read_text(encoding="utf-8"))
    f = s["faithfulness"]
    c9 = f.get("bootstrap_ctrl_body", {}).get("expl - ctrl")
    log(f"  seed {seed}: {s['n_explanations']:,} giải thích, lỗi sự kiện {s['n_fact_errors']} | FS_PN@10 {f['fs_pn']:.4f} "
        f"trên {f['n_pairs']:,} cặp | có đối chứng thân {f['n_pairs_with_ctrl_body']:,}"
        + (f" | C9 {c9[0]:+.4f} [{c9[1]:+.4f}; {c9[2]:+.4f}]" if c9 else ""))
    meta = {"git_clone": git, "repo_goc_head": src_git, "script_sha256": E.sha256(me), "seed": seed, "run_dir": run[1],
            "best_pt_sha256": sha, "argv_08_explain": argv, "explain_sha256": E.sha256(Path(X.__file__)),
            "device": M.meta_dev(), "torch": torch.__version__, "minutes": round((time.time() - t0) / 60, 1),
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 11.2"}
    K.write_json(out / f"meta_{name}.json", meta, tag)
    log(f"-> seed {seed} xong ({meta['minutes']} phút), EXIT 0")
    log.close()
    sys.exit(0)


def phase_tong_hop(a, out):
    tag = E.now_tag()
    log = E.Log(out / f"tong_hop_{tag}.log")
    log(f"chay_explain_test_v3 | tổng hợp C9 | clone git {E.git_state()} | script sha256 "
        f"{E.sha256(Path(__file__))[:12]}")
    rows, bad = [], []
    for seed, d, sha, *_ in K.RUNS:
        sd = out / f"cakg_s{seed}"
        assert summary_ok(sd), f"DỪNG: seed {seed} chưa chạy xong ({sd})"
        s = json.loads((sd / "summary.json").read_text(encoding="utf-8"))
        assert s["split"] == "test" and s["best_pt_sha256"] == sha and Path(s["run_dir"]) == SRC / d, sd
        assert E.sha256(sd / "explanations.jsonl") == s["explanations_sha256"], f"explanations.jsonl đổi: {sd}"
        assert not s["git"]["dirty"], sd
        b5 = json.loads((B5 / f"cakg_s{seed}" / "result.json").read_text(encoding="utf-8"))["mat_na_qd49"]["path_coverage"]
        pc = s["path_coverage_after_mask_qd49"]
        cnt = {k: (pc[k], b5[k]) for k in b5 if k.startswith("n_")}
        rel = max(abs(x - y) / max(y, 1) for x, y in cnt.values())
        flt = max(abs(pc[k] - b5[k]) for k in b5 if not k.startswith("n_"))
        if rel > PC_TOL:
            bad.append(f"seed {seed}: PC lệch b5 {rel:.2%} > {PC_TOL:.1%}")
        if s["n_fact_errors"]:
            bad.append(f"seed {seed}: {s['n_fact_errors']} lỗi sự kiện")
        f = s["faithfulness"]
        fp = np.load(sd / "faithfulness_pairs.npz")
        assert len(fp["drop"]) == f["n_pairs"] <= MAX_FAITH, sd
        row = {"seed": seed, "n_explanations": s["n_explanations"], "n_fact_errors": s["n_fact_errors"],
               "pc@10": pc["pc@10"], "pc_ngan@10": pc["pc_ngan@10"], "pc_lech_b5_so_dem": rel, "pc_lech_b5_ty_le": flt,
               "fs_pn": f["fs_pn"], "dS_mean": f["dS_mean"], "n_pairs": f["n_pairs"],
               "n_ctrl_body": f["n_pairs_with_ctrl_body"], "n_no_ctrl_body": f["n_pairs_no_ctrl_body"],
               "n_ctrl_label": f["n_pairs_with_ctrl_label"], "c9_chi_mo_ta": f["c9_chi_mo_ta"]}
        for x in ("body", "label"):
            bsx = f.get(f"bootstrap_ctrl_{x}", {})
            row[f"{x}_expl"], row[f"{x}_ctrl"], row[f"{x}_diff"] = (bsx.get("expl"), bsx.get("ctrl"),
                                                                   bsx.get("expl - ctrl"))
            dd = row[f"{x}_diff"]
            row[f"{x}_chua_0"] = None if dd is None else bool(dd[1] <= 0 <= dd[2])
        rows.append(row)
        log(f"  seed {seed}: {row['n_explanations']:,} giải thích, lỗi {row['n_fact_errors']} | PC@10 {row['pc@10']:.4f} "
            f"(số đếm lệch b5 {rel:.2%}, tỉ lệ lệch {flt:.1e}) | FS_PN@10 {row['fs_pn']:.4f}, ΔS {row['dS_mean']:.5f} "
            f"trên {row['n_pairs']:,} cặp | có đối chứng thân {row['n_ctrl_body']:,}, không {row['n_no_ctrl_body']:,}"
            + (f" | C9 {row['body_diff'][0]:+.4f} [{row['body_diff'][1]:+.4f}; {row['body_diff'][2]:+.4f}] "
               f"{'chứa 0' if row['body_chua_0'] else 'KHÁC 0'}" if row["body_diff"] else "")
            + (" (CHỈ MÔ TẢ: < 30 cặp)" if row["c9_chi_mo_ta"] else ""))
    L = [f"# C9 trên test — CaKG-Rec v2 A, 5 seed (08_explain.py, nhãn {a.label})", "",
         "C9 = FS_PN@10 đường giải thích − đối chứng thân (thay b* bằng thân khác lắp được), trên các cặp có đối chứng "
         "thân; bootstrap ghép cặp theo (u, l), B = 2.000, seed 20261009. Faithfulness trên tối đa 2.000 cặp có đường đủ "
         "3 bước (seed 20261014). Dưới 30 cặp có đối chứng thân -> chỉ mô tả. Báo theo từng seed (như 15/10).", "",
         "| Seed | Giải thích | Lỗi sự kiện | PC@10 | FS_PN@10 (mọi cặp) | Cặp | Có đối chứng thân | FS_PN giải thích | "
         "FS_PN đối chứng | C9 [95%] | Chứa 0? | Đối chứng nhãn: hiệu [95%] |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def ci(v):
        return "—" if v is None else f"{v[0]:+.4f} [{v[1]:+.4f}; {v[2]:+.4f}]"
    for r in rows:
        L.append(f"| {r['seed']} | {r['n_explanations']:,} | {r['n_fact_errors']} | {r['pc@10']:.4f} | {r['fs_pn']:.4f} | "
                 f"{r['n_pairs']:,} | {r['n_ctrl_body']:,} | {r['body_expl'][0]:.4f} | {r['body_ctrl'][0]:.4f} | "
                 f"{ci(r['body_diff'])} | {'—' if r['body_chua_0'] is None else ('có' if r['body_chua_0'] else 'KHÔNG')}"
                 f"{' (chỉ mô tả)' if r['c9_chi_mo_ta'] else ''} | {ci(r['label_diff'])} |"
                 if r["body_diff"] else f"| {r['seed']} | {r['n_explanations']:,} | {r['n_fact_errors']} | {r['pc@10']:.4f} | "
                 f"{r['fs_pn']:.4f} | {r['n_pairs']:,} | 0 | — | — | — | — | {ci(r['label_diff'])} |")
    m = [r["body_diff"][0] for r in rows if r["body_diff"]]
    L += ["", f"Mô tả (không phải phép so sánh đăng ký): C9 trung bình qua {len(m)} seed {np.mean(m):+.4f}, "
          f"nhỏ nhất {min(m):+.4f}, lớn nhất {max(m):+.4f}; seed có khoảng chứa 0: "
          f"{sum(bool(r['body_chua_0']) for r in rows if r['body_diff'])}/{len(m)}." if m else "",
          "", "Kiểm: PC sau mặt nạ của 08_explain so với mảng test b5 (`test_cakg_20261108`, mat_na_qd49): lệch số đếm lớn "
          f"nhất {max(r['pc_lech_b5_so_dem'] for r in rows):.2%} (ngưỡng {PC_TOL:.1%}).",
          "", "KẾT LUẬN KIỂM: " + ("ĐẠT" if not bad else "KHÔNG ĐẠT: " + "; ".join(bad))]
    md = "\n".join(L) + "\n"
    (out / f"tong_hop_c9_{tag}.json").write_text(json.dumps({"rows": rows, "bad": bad, "label": a.label},
                                                            indent=2, ensure_ascii=False), encoding="utf-8")
    (out / f"tong_hop_c9_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'tong_hop_c9_{tag}.md'}")
    log.close()
    sys.exit(3 if bad else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--phase", choices=["seed", "tong_hop"], required=True)
    ap.add_argument("--seed-only", type=int, default=None, choices=[1, 2, 3, 4, 5])
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    out = ROOT / "results" / "v3" / f"explain_test_{a.label}"
    if a.phase == "seed":
        assert a.seed_only is not None, "--seed-only bắt buộc với --phase seed"
        phase_seed(a, out)
    else:
        phase_tong_hop(a, out)


if __name__ == "__main__":
    main()
