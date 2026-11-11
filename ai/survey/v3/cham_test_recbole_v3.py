"""
cham_test_recbole_v3.py -- Chấm test baseline RecBole huấn luyện trên Kaggle (KGIN; viết sẵn cho SimGCL, BPR RecBole),
5 seed theo cấu hình đã chốt (12/11/2026). Kế hoạch: E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 11.3.
CHẠY BẰNG VENV RECBOLE (E:\\DATN\\venvs\\recbole). Làm giống cham_test_mohinh_v3.py (b7): GPU, batch người dùng 256, mỗi
tiến trình một bước của một seed, kiểm val cả 5 seed trước rồi mới chấm test.

Ví dụ: KGIN seed 3 -> ket_qua/s25_nam/results/kgin_hops1_s3 (ckpt epoch 30). Dựng KGIN đúng như lúc huấn luyện bằng
run_recbole.py của repo Kaggle (cùng bản đã huấn luyện, có 2 sửa khi chấm), nạp checkpoint, chấm lại val bằng bộ chấm
nhóm, so với result.json + val_rank_full.npy lúc huấn luyện (lệch ≤ 1e-4, người có hạng khác ≤ 0,1%). Đủ 5 seed ĐẠT thì
chấm test: eval_cakg.evaluate_with_masks, nhánh trước mặt nạ.

Cách dựng: nạp run_recbole.py của E:\\DATN\\camera-store-kaggle (chỉ đọc) làm module, thay hàm rescore_mode của nó bằng
hàm chấm ở đây, gọi main() với argv của lần chạy (bỏ --group-eval, --run-dir = thư mục đầu ra trong clone, thêm
--rescore-from <lần chạy>; SimGCL: --gnn = clone RecBole-GNN cục bộ). Như vậy cấu hình, dữ liệu (camera-store-kaggle/ai/
data/recbole), sửa khi chấm (fix_eval) là của chính run_recbole.py. Bộ chấm = eval_05 / eval_cakg của clone (nạp trước,
trùng byte bản ở repo Kaggle), dữ liệu nhóm của clone.

Các bước (--phase): check (không nạp mô hình) | val (1 seed) | test (1 seed, chỉ khi 5 seed val ĐẠT).
Mã thoát: 0 xong; 2 git clone bẩn; 3 kiểm val không ĐẠT / chưa đủ val; 5 CHỜ (chưa có toml chốt / chưa đủ 5 seed).
Đầu ra: results/v3/test_<mô hình>_<nhãn>/{val_s<s>, <mô hình>_s<s>} trong clone.
Chạy (từ camera-store-test, nên chạy bằng chay\\b12_cham_test_kgin.bat):
  E:\\DATN\\venvs\\recbole\\Scripts\\python.exe -B ai/survey/v3/cham_test_recbole_v3.py --model kgin --label 20261112 --phase val --seed-only 1
"""
import argparse
import faulthandler
import functools
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_v3 as BL  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
RR_PATH = BL.KREPO / "ai" / "recbole" / "run_recbole.py"
KDATA = BL.KREPO / "ai" / "data" / "recbole" / "camera_loo"
GNN_SRC = Path(r"E:\DATN\venvs\src\recbole_gnn_src")
VAL_MAX_ABS, VAL_MAX_FRAC_RANK = 1e-4, 0.001        # kế hoạch 4.1
BATCH = 256
SKIP = {"checkpoint_dir", "log_root", "data_path", "device", "gpu_id", "epochs", "eval_step", "local_rank",
        "single_spec"}                               # = rescore_mode của run_recbole.py
PRE = "truoc_mat_na"
KEYS = [k for k, v in BL.BASELINES.items() if v["kind"] == "recbole"]


def write_json(p, obj, tag):
    tmp = p.with_name(f"{p.name}.tmp_{tag}")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    os.replace(tmp, p)


def arrays_ok(d, res, keys=("arrays_sha256",)):
    return all((d / fn).exists() and BL.sha256(d / fn) == h for k in keys for fn, h in res.get(k, {}).items())


def val_done(vd):
    rp = vd / "result.json"
    if not rp.exists():
        return None
    res = json.loads(rp.read_text(encoding="utf-8"))
    return res["check"] if "check" in res and arrays_ok(vd, res[PRE]) else None


def test_done(sd):
    rp = sd / "result.json"
    if not rp.exists():
        return False
    res = json.loads(rp.read_text(encoding="utf-8"))
    assert arrays_ok(sd, res[PRE], ("arrays_sha256", "arrays_sha256_extra")), f"DỪNG: {sd} có result.json, mảng sai sha256"
    return True


def set_aside(d, tag, log):
    if d.exists() and not (d / "result.json").exists() and any(d.iterdir()):
        to = d.with_name(f"{d.name}_do_dang_{tag}")
        assert not to.exists()
        d.rename(to)
        log(f"  {d.name}: dở dang từ lần chạy trước -> đổi tên {to.name} (giữ làm bằng chứng), chạy lại")


def kaggle_checks(key, base, log):
    """repo Kaggle sạch, run_recbole.py trên đĩa = HEAD, dữ liệu RecBole ở repo Kaggle = dữ liệu lúc huấn luyện."""
    st = BL.git(BL.KREPO, "status", "--porcelain", "--untracked-files=no").stdout.strip()
    assert not st, f"repo Kaggle có file đã theo dõi đang sửa: {st}"
    head = BL.git(BL.KREPO, "rev-parse", "HEAD").stdout.strip()
    blob = BL.git(BL.KREPO, "rev-parse", "HEAD:ai/recbole/run_recbole.py").stdout.strip()
    disk = BL.git(BL.KREPO, "hash-object", str(RR_PATH)).stdout.strip()
    assert blob == disk, (blob, disk)
    inputs = {p.name: BL.sha256(p) for p in sorted(KDATA.glob("camera_loo.*"))}
    assert inputs == base["inputs"], f"dữ liệu RecBole ở {KDATA} khác lần chạy"
    msg = f"repo Kaggle {head[:7]} sạch; run_recbole.py blob {blob[:7]}; dữ liệu {len(inputs)} file = lần chạy"
    if BL.BASELINES[key].get("gnn"):
        g = BL.git(GNN_SRC, "rev-parse", "HEAD").stdout.strip()
        gs = BL.git(GNN_SRC, "status", "--porcelain", "--untracked-files=no").stdout.strip()
        assert g == base["gnn"] and not gs, f"RecBole-GNN cục bộ {g[:7]} (bẩn: {bool(gs)}) khác lần chạy {base['gnn']}"
        msg += f"; RecBole-GNN cục bộ {g[:7]} = lần chạy, sạch"
    log(f"  {msg}")
    return {"kaggle_head": head, "run_recbole_blob": blob}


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
    tag = time.strftime("%Y%m%d_%H%M%S")
    if a.phase == "check":
        out.mkdir(parents=True, exist_ok=True)
        lf = open(out / f"check_{tag}.log", "x", encoding="utf-8")

        def logc(s=""):
            print(s, flush=True)
            lf.write(s + "\n")
        logc(f"cham_test_recbole_v3 | {spec['ten']} | check | toml {tinfo['file']} (commit {tinfo['commit'][:7]}, "
             f"sha256 {tinfo['sha256'][:12]}) | {len(runs)} seed")
        for n in notes:
            logc(f"  {n}")
        info, base = BL.check_meta(key, runs, fin, log=logc)
        kaggle_checks(key, base, logc)
        logc("KIỂM 5 LẦN HUẤN LUYỆN: ĐẠT")
        lf.close()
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
    me = Path(__file__).resolve()
    git = {"commit": BL.git(ROOT, "rev-parse", "HEAD").stdout.strip(),
           "dirty": bool(BL.git(ROOT, "status", "--porcelain", "--untracked-files=no").stdout.strip()),
           "script_tracked": all(BL.git(ROOT, "ls-files", "--error-unmatch", str(p)).returncode == 0
                                 for p in (me, Path(BL.__file__).resolve()))}
    if (git["dirty"] or not git["script_tracked"]) and not a.allow_dirty:
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    name = f"{a.phase}_s{seed}_{tag}"
    lf = open(out / f"run_{name}.log", "x", encoding="utf-8")
    ff = open(out / f"faulthandler_{name}.txt", "x", encoding="utf-8")
    faulthandler.enable(file=ff, all_threads=True)

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    t_all = time.time()
    log(f"cham_test_recbole_v3 | {spec['ten']} | {a.phase} seed {seed} | clone git {git} | script sha256 "
        f"{BL.sha256(me)[:12]} | toml {tinfo['file']} ({tinfo['commit'][:7]})")
    log("\n1. Kiểm 5 lần huấn luyện:")
    info, base = BL.check_meta(key, runs, fin, log=log)
    kinfo = kaggle_checks(key, base, log)
    if a.phase == "test":
        log("\n2. Điều kiện chấm test: cả 5 seed đã kiểm val và ĐẠT:")
        vc = {s: val_done(out / f"val_s{s}") for s in BL.SEEDS}
        for s, c in vc.items():
            log(f"  seed {s}: {'chưa kiểm' if c is None else ('ĐẠT' if c['pass'] else 'KHÔNG ĐẠT')}")
        if not all(c is not None and c["pass"] for c in vc.values()):
            log("DỪNG: chưa đủ 5 seed val ĐẠT, không chấm test.")
            lf.close()
            sys.exit(3)

    # bộ chấm của clone (nạp TRƯỚC run_recbole: group_evaluator của nó import common_05 / eval_05 sẽ dùng lại bản này)
    sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
    import numpy as np
    import torch
    import common_05 as C
    import eval_05 as E
    import eval_cakg as EC
    assert Path(C.__file__).resolve().parents[2] == ROOT and Path(E.__file__).resolve().parents[2] == ROOT
    assert E.DEVICE.type == "cuda", "cần GPU (CPU crash trong torch.sort, 07/11)"
    E.full_rank = functools.partial(E.full_rank, batch=BATCH)
    E.sampled_rank = functools.partial(E.sampled_rank, batch=BATCH)
    pipe_sha = {f: BL.sha256(ROOT / "ai" / "pipeline" / f) for f in ("common_05.py", "eval_05.py", "eval_cakg.py")}
    pipe_k = {f: BL.git(BL.KREPO, "hash-object", str(BL.KREPO / "ai" / "pipeline" / f)).stdout.strip() for f in pipe_sha}
    pipe_c = {f: BL.git(ROOT, "hash-object", str(ROOT / "ai" / "pipeline" / f)).stdout.strip() for f in pipe_sha}
    assert pipe_k == pipe_c, f"bộ chấm của clone khác repo Kaggle: {pipe_c} / {pipe_k}"
    log(f"  bộ chấm clone (common_05, eval_05, eval_cakg) trùng byte repo Kaggle; batch người dùng {BATCH}; "
        f"{torch.cuda.get_device_name(0)}")
    rspec = importlib.util.spec_from_file_location("run_recbole_kaggle", RR_PATH)
    RR = importlib.util.module_from_spec(rspec)
    rspec.loader.exec_module(RR)
    assert RR.ROOT == BL.KREPO and RR.DATA / RR.DATASET == KDATA, (RR.ROOT, RR.DATA)

    src = runs[seed]
    c_old = json.loads((src / "config_used.json").read_text(encoding="utf-8"))
    r_old = json.loads((src / "result.json").read_text(encoding="utf-8"))
    target = vd if a.phase == "val" else sd
    set_aside(target, tag, log)
    argv = list(c_old["argv"][1:])
    assert "--group-eval" in argv and "--rescore-from" not in argv, argv
    argv.remove("--group-eval")
    argv[argv.index("--run-dir") + 1] = str(target)
    if "--gnn" in argv:
        argv[argv.index("--gnn") + 1] = str(GNN_SRC)
    argv += ["--rescore-from", str(src)]
    state = {"rc": None}

    def cham(a_, run_dir, _log_rr, config, dataset, model, chk, meta_rr):
        """Thay rescore_mode của run_recbole.py: kiểm như rescore_mode, nạp checkpoint tốt nhất, chấm val hoặc test."""
        o, n = c_old["config"], meta_rr["config"]
        diff = {k: (o.get(k), n.get(k)) for k in sorted(set(o) | set(n)) if k not in SKIP and o.get(k) != n.get(k)}
        assert not diff, f"cấu hình RecBole khác lần chạy (cũ, mới): {diff}"
        assert meta_rr["inputs_sha256"] == c_old["inputs_sha256"], "dữ liệu RecBole khác lần chạy"
        assert (c_old["model"], c_old["seed"]) == (a_.model, a_.seed) == (spec["model"], seed)
        assert meta_rr["recbole"] == c_old["recbole"] and meta_rr["recbole_gnn_commit"] == c_old["recbole_gnn_commit"]
        assert set(c_old["patches"]) == set(meta_rr["patches"]), (c_old["patches"], meta_rr["patches"])
        log(f"  cấu hình RecBole trùng lần chạy ({len(n)} khóa, trừ {sorted(SKIP)}); dữ liệu {chk}; sửa khi chấm "
            f"{len(meta_rr['patches'])} = lần chạy | torch máy này {meta_rr['torch']}, lần chạy {c_old['torch']}")
        ckpts = sorted((src / "ckpt").glob("*.pth"))
        assert len(ckpts) == 1, ckpts
        dev = config["device"]
        ck = torch.load(ckpts[0], map_location=dev, weights_only=False)
        assert ck["epoch"] + 1 == r_old["best_epoch"], (ck["epoch"], r_old["best_epoch"])
        model.load_state_dict(ck["state_dict"])
        model.load_other_parameter(ck.get("other_parameter"))
        model.eval()
        cleared = RR.clear_caches(model)
        log(f"  checkpoint {ckpts[0].name} (epoch {r_old['best_epoch']}, sha256 {BL.sha256(ckpts[0])[:12]}); xóa đệm {cleared}")
        uf, itf = config["USER_ID_FIELD"], config["ITEM_ID_FIELD"]
        u_tok, i_tok = dataset.field2token_id[uf], dataset.field2token_id[itf]
        u_map = torch.as_tensor(np.array([u_tok[str(u)] for u in range(C.N_USERS)]), device=dev)
        i_map = torch.as_tensor(np.array([i_tok[str(i)] for i in range(C.N_ITEMS)]), device=dev)
        from recbole.data.interaction import Interaction

        @torch.no_grad()
        def score_batch(uids):                   # = group_evaluator.score_batch của run_recbole.py
            s = model.full_sort_predict(Interaction({uf: u_map[uids.to(dev)]}).to(dev))
            return s.view(len(uids), -1)[:, i_map]

        ckinfo = {"source_run": str(src), "seed": seed, "checkpoint": ckpts[0].name,
                  "checkpoint_sha256": BL.sha256(ckpts[0]), "best_epoch": r_old["best_epoch"], "toml": tinfo}
        t = time.time()
        if a.phase == "val":
            ev = E.EvalContext("val", C.load_train())
            r = E.evaluate(score_batch, ev, log=lambda s: None, save_dir=run_dir, prefix="val_")
            old = r_old["val"]["full"]
            mx = max(abs(r["full"][k] - old[k]) for k in old)
            assert np.array_equal(np.load(run_dir / "val_users.npy"), np.load(src / "val_users.npy"))
            ndf = int((np.load(run_dir / "val_rank_full.npy") != np.load(src / "val_rank_full.npy")).sum())
            ok = mx <= VAL_MAX_ABS and ndf <= VAL_MAX_FRAC_RANK * len(ev.split.users)
            chk_ = {"ndcg20_new": r["full"]["ndcg@20"], "ndcg20_old": old["ndcg@20"], "max_abs": mx, "n_rank_diff": ndf,
                    "n_users": int(len(ev.split.users)), "pass": bool(ok)}
            log(f"  seed {seed}: NDCG@20 val chấm lại {r['full']['ndcg@20']:.6f} / result.json {old['ndcg@20']:.6f} | lệch lớn "
                f"nhất {mx:.2e} | người có hạng khác {ndf:,} | {'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({time.time() - t:.0f}s)")
            r["checkpoint"] = ckinfo
            write_json(run_dir / "result.json", {PRE: r, "check": chk_}, tag)
            state.update(rc=0 if ok else 3, check=chk_)
        else:
            train = C.load_train()
            ev = E.EvalContext("test", train)
            masks = EC.masks_on_device(ev, device=E.DEVICE)
            rc = EC.relaxed_context(ev.train, ev.bodies)
            pctx = EC.PathContext(ev.train, ev.item_type)
            res = EC.evaluate_with_masks(score_batch, ev, rc, pctx, log=lambda s: None, save_dir=run_dir,
                                         tag=f"{key}_s{seed} ", branches=(PRE,), masks=masks)
            r = res[PRE]
            r["checkpoint"] = ckinfo
            log(f"  seed {seed}: R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} R@20 "
                f"{r['full']['recall@20']:.4f} NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} PC@10 "
                f"{r['path_coverage']['pc@10']:.4f} ({time.time() - t:.0f}s)")
            write_json(run_dir / "result.json", res, tag)
            state.update(rc=0)

    RR.rescore_mode = cham
    log(f"\n{'2' if a.phase == 'val' else '3'}. {'Kiểm val' if a.phase == 'val' else 'Chấm test'} seed {seed}: "
        f"{BL.KQ.name}/{src.relative_to(BL.KQ)} -> {target.relative_to(ROOT)}")
    log(f"  run_recbole.py (repo Kaggle) {' '.join(argv)}")
    sys.argv = [str(RR_PATH), *argv]
    RR.main()
    assert state["rc"] is not None, "hàm chấm không chạy"
    meta = {"git_clone": git, "script_sha256": BL.sha256(me), "baseline_v3_sha256": BL.sha256(BL.__file__),
            "model": key, "phase": a.phase, "seed": seed, "toml": tinfo, "kaggle": kinfo, "argv_run_recbole": argv,
            "torch": torch.__version__, "device": torch.cuda.get_device_name(0), "batch": BATCH,
            "minutes": round((time.time() - t_all) / 60, 1), "exit": state["rc"],
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 11.3"}
    write_json(out / f"meta_cham_{name}.json", meta, tag)
    log(f"\n-> {key} {a.phase} seed {seed} xong ({meta['minutes']} phút), EXIT {state['rc']}.")
    lf.close()
    sys.exit(state["rc"])


if __name__ == "__main__":
    main()
