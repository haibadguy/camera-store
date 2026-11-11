"""
cham_test_nhom_v3.py -- Chấm test baseline code nhóm huấn luyện trên Kaggle (BPR-MF = 05d, UltraGCN = 05e), 5 seed theo
cấu hình đã chốt (viết sẵn 12/11/2026, chạy khi đủ 5 seed). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md
mục 11.3. Làm giống cham_test_mohinh_v3.py (b7): GPU, batch người dùng 256, mỗi tiến trình một bước của một seed, kiểm
val cả 5 seed trước rồi mới chấm test (eval_cakg.evaluate_with_masks, nhánh trước mặt nạ).

Ví dụ: UltraGCN seed 2 -> dựng mô hình bằng chính hàm build của 05e (lấy qua train_05.run, KHÔNG huấn luyện; cfg dựng từ
argv lần chạy phải trùng config.json), nạp best.pt, score_fn(); chấm lại val, so result.json + val_rank_full.npy lúc
huấn luyện (lệch ≤ 1e-4, người có hạng khác ≤ 0,1%).
Kiểm thêm so với clone: đầu vào (eval_05.inputs_sha256) trùng, chỉ được khác CRLF/LF; code_sha256 (train_05, 05d / 05e,
05b) trùng code clone (cho phép khác CRLF/LF).

Mã thoát: 0 xong; 2 git clone bẩn; 3 kiểm val không ĐẠT / chưa đủ val; 5 CHỜ (chưa có toml chốt / chưa đủ 5 seed).
Đầu ra: results/v3/test_<mô hình>_<nhãn>/{val_s<s>, <mô hình>_s<s>} trong clone.
Chạy (từ camera-store-test, nên chạy bằng chay\\b13_cham_test_bprmf.bat / b14_cham_test_ultragcn.bat):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/cham_test_nhom_v3.py --model bprmf --label 20261112 --phase check
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_v3 as BL  # noqa: E402
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (E, C, EC, ROOT, sha_lf, ngưỡng kiểm val)
import cham_test_cakg_v3 as K  # noqa: E402  (arrays_ok, set_aside, write_json — cùng cách của b5)

import argparse  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

E, C, EC, ROOT = M.E, M.C, M.EC, M.ROOT
T = importlib.import_module("train_05")
DEV = E.DEVICE
PRE = "truoc_mat_na"
MODULE = {"bprmf": "05d_bprmf_train", "ultragcn": "05e_ultragcn_train"}
KEYS = [k for k, v in BL.BASELINES.items() if v["kind"] == "nhom"]


def val_done(vd):
    rp = vd / "result.json"
    if not rp.exists():
        return None
    res = json.loads(rp.read_text(encoding="utf-8"))
    return res["check"] if "check" in res and K.arrays_ok(vd, res[PRE], ("arrays_sha256",)) else None


def test_done(sd):
    rp = sd / "result.json"
    if not rp.exists():
        return False
    res = json.loads(rp.read_text(encoding="utf-8"))
    assert K.arrays_ok(sd, res[PRE]), f"DỪNG: {sd} có result.json nhưng mảng sai sha256"
    return True


def check_clone(runs, log):
    """Đầu vào và code lúc huấn luyện (Kaggle) so với clone: trùng, chỉ được khác CRLF/LF."""
    cur = E.inputs_sha256()
    code = {}
    for s, d in runs.items():
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        assert set(c["inputs_sha256"]) == set(cur), f"danh sách đầu vào khác: {d}"
        lf = sorted(Path(k).name for k, v in c["inputs_sha256"].items() if cur[k] != v)
        bad = [k for k, v in c["inputs_sha256"].items() if cur[k] != v and M.sha_lf(ROOT / k) != v]
        assert not bad, f"đầu vào khác clone (không chỉ CRLF/LF): {bad} ({d})"
        for k, v in c["code_sha256"].items():
            p = ROOT / "ai" / "pipeline" / k
            code.setdefault(k, (E.sha256(p), M.sha_lf(p)))
            assert v in code[k], f"code {k} lúc huấn luyện khác clone: {d}"
        log(f"  seed {s}: đầu vào {len(cur)} file trùng clone" + (f" (chỉ khác CRLF/LF: {', '.join(lf)})" if lf else "")
            + f"; code {sorted(c['code_sha256'])} trùng clone")


def build_model(key, spec, d, train, log):
    """Lấy hàm build của 05d / 05e: gọi main() với argv lần chạy, train_05.run được thay bằng hàm chỉ ghi lại."""
    c = json.loads((d / "config.json").read_text(encoding="utf-8"))
    mod = importlib.import_module(MODULE[key])
    assert mod.T is T
    got = {}
    run0 = T.run

    def capture(model_name, cfg, build, run_dir, **kw):
        got.update(model_name=model_name, cfg=cfg, build=build)
    T.run = capture
    try:
        argv = list(c["argv"][1:])
        argv[argv.index("--run-dir") + 1] = "khong_dung"
        sys.argv = [mod.__file__, *argv]
        mod.main()
    finally:
        T.run = run0
    assert got["model_name"] == spec["model"] and got["cfg"] == c["cfg"], (got["model_name"], got["cfg"], c["cfg"])
    m, _ = got["build"](train, log)
    ck = torch.load(d / "best.pt", map_location=DEV, weights_only=False)
    r = json.loads((d / "result.json").read_text(encoding="utf-8"))
    assert ck["epoch"] == r["best_epoch"] and ck["val_ndcg@20"] == r["best_val_ndcg@20_during_training"], d
    m.load_state_dict(ck["model"])
    m.eval()
    log(f"  {spec['model']}: cfg dựng từ argv lần chạy = config.json; best.pt epoch {ck['epoch']} "
        f"(sha256 {E.sha256(d / 'best.pt')[:12]})")
    return m, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=KEYS)
    ap.add_argument("--label", required=True)
    ap.add_argument("--phase", choices=["check", "val", "test"], required=True)
    ap.add_argument("--seed-only", type=int, default=None, choices=list(BL.SEEDS))
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    key, spec = a.model, BL.BASELINES[a.model]
    out = ROOT / "results" / "v3" / f"test_{key}_{a.label}"
    try:
        fin, tinfo, runs, notes = BL.find_runs(key)
    except BL.Cho as e:
        print(f"CHỜ: {e}", flush=True)
        sys.exit(BL.EXIT_CHO)
    if a.phase == "check":
        out.mkdir(parents=True, exist_ok=True)
        log = E.Log(out / f"check_{E.now_tag()}.log")
        log(f"cham_test_nhom_v3 | {spec['ten']} | check | toml {tinfo['file']} (commit {tinfo['commit'][:7]}) | "
            f"clone git {E.git_state()}")
        for n in notes:
            log(f"  {n}")
        BL.check_meta(key, runs, fin, log=log)
        check_clone(runs, log)
        log("KIỂM 5 LẦN HUẤN LUYỆN: ĐẠT")
        log.close()
        sys.exit(0)
    assert a.seed_only is not None, "--seed-only bắt buộc với val / test"
    seed = a.seed_only
    vd, sd = out / f"val_s{seed}", out / f"{key}_s{seed}"
    if a.phase == "val" and val_done(vd) is not None:
        ok = val_done(vd)["pass"]
        print(f"{key} seed {seed}: val đã kiểm ở lần trước ({'ĐẠT' if ok else 'KHÔNG ĐẠT'}) -> bỏ qua", flush=True)
        sys.exit(0 if ok else 3)
    if a.phase == "test" and test_done(sd):
        print(f"{key} seed {seed}: test đã chấm ở lần trước, sha256 mảng khớp -> bỏ qua", flush=True)
        sys.exit(0)
    assert DEV.type == "cuda", "cần GPU (CPU crash trong torch.sort, 07/11)"
    git = E.git_state()
    me = Path(__file__).resolve()
    git["script_tracked"] = all(BL.git(ROOT, "ls-files", "--error-unmatch", str(p)).returncode == 0
                                for p in (me, Path(BL.__file__).resolve()))
    if (git["dirty"] or not git["script_tracked"]) and not a.allow_dirty:
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    tag = E.now_tag()
    name = f"{a.phase}_s{seed}_{tag}"
    log = E.Log(out / f"run_{name}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_{name}.txt", "w", encoding="utf-8"), gpu=True)
    t_all = time.time()
    log(f"cham_test_nhom_v3 | {spec['ten']} | {a.phase} seed {seed} | clone git {git} | {M.meta_dev()} | torch "
        f"{torch.__version__} | script sha256 {E.sha256(me)[:12]} | toml {tinfo['file']} ({tinfo['commit'][:7]})")
    log("\n1. Kiểm 5 lần huấn luyện:")
    BL.check_meta(key, runs, fin, log=log)
    check_clone(runs, log)
    d = runs[seed]
    ckinfo = {"source_run": str(d), "seed": seed, "best_pt_sha256": E.sha256(d / "best.pt"), "toml": tinfo}
    if a.phase == "val":
        log(f"\n2. Kiểm val chấm lại seed {seed}:")
        K.set_aside(vd, tag, log)
        vd.mkdir(exist_ok=True)
        ev = E.EvalContext("val")
        m, r_old = build_model(key, spec, d, ev.train, log)
        t = time.time()
        r = E.evaluate(m.score_fn(), ev, log=lambda s: None, save_dir=vd, prefix="val_")
        old = r_old["val"]["full"]
        mx = max(abs(r["full"][k] - old[k]) for k in old)
        assert np.array_equal(np.load(vd / "val_users.npy"), np.load(d / "val_users.npy"))
        ndf = int((np.load(vd / "val_rank_full.npy") != np.load(d / "val_rank_full.npy")).sum())
        ok = mx <= M.VAL_MAX_ABS and ndf <= M.VAL_MAX_FRAC_RANK * len(ev.split.users)
        chk = {"ndcg20_new": r["full"]["ndcg@20"], "ndcg20_old": old["ndcg@20"], "max_abs": mx, "n_rank_diff": ndf,
               "n_users": int(len(ev.split.users)), "pass": bool(ok)}
        log(f"  seed {seed}: NDCG@20 val chấm lại {r['full']['ndcg@20']:.6f} / result.json {old['ndcg@20']:.6f} | lệch lớn "
            f"nhất {mx:.2e} | người có hạng khác {ndf:,} | {'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({time.time() - t:.0f}s)")
        r["checkpoint"] = ckinfo
        K.write_json(vd / "result.json", {PRE: r, "check": chk}, tag)
        rc_ = 0 if ok else 3
    else:
        log("\n2. Điều kiện chấm test: cả 5 seed đã kiểm val và ĐẠT:")
        vc = {s: val_done(out / f"val_s{s}") for s in BL.SEEDS}
        for s, c in vc.items():
            log(f"  seed {s}: {'chưa kiểm' if c is None else ('ĐẠT' if c['pass'] else 'KHÔNG ĐẠT')}")
        if not all(c is not None and c["pass"] for c in vc.values()):
            log("DỪNG: chưa đủ 5 seed val ĐẠT, không chấm test.")
            log.close()
            sys.exit(3)
        log(f"\n3. Chấm test seed {seed}, nhánh trước mặt nạ (bỏ train + item val):")
        K.set_aside(sd, tag, log)
        train = C.load_train()
        ev = E.EvalContext("test", train)
        masks = EC.masks_on_device(ev, device=DEV)
        rc = EC.relaxed_context(ev.train, ev.bodies)
        pctx = EC.PathContext(ev.train, ev.item_type)
        m, _ = build_model(key, spec, d, train, log)
        t = time.time()
        res = EC.evaluate_with_masks(m.score_fn(), ev, rc, pctx, log=lambda s: None, save_dir=sd, tag=f"{key}_s{seed} ",
                                     branches=(PRE,), masks=masks)
        r = res[PRE]
        r["checkpoint"] = ckinfo
        log(f"  seed {seed}: R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} R@20 "
            f"{r['full']['recall@20']:.4f} NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} PC@10 "
            f"{r['path_coverage']['pc@10']:.4f} ({time.time() - t:.0f}s)")
        K.write_json(sd / "result.json", res, tag)
        rc_ = 0
    meta = {"git_clone": git, "script_sha256": E.sha256(me), "baseline_v3_sha256": E.sha256(Path(BL.__file__)),
            "model": key, "phase": a.phase, "seed": seed, "toml": tinfo, "device": M.meta_dev(), "torch": torch.__version__,
            "minutes": round((time.time() - t_all) / 60, 1), "exit": rc_,
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 11.3"}
    K.write_json(out / f"meta_cham_{name}.json", meta, tag)
    log(f"\n-> {key} {a.phase} seed {seed} xong ({meta['minutes']} phút), EXIT {rc_}.")
    log.close()
    sys.exit(rc_)


if __name__ == "__main__":
    main()
