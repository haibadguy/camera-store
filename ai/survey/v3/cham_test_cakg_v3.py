"""
cham_test_cakg_v3.py -- Chấm test CaKG-Rec v2 A (lens_gate, λ1 = 0,1; 5 seed) một lần, theo kế hoạch viết trước
E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 9 (08/11/2026) và docs/reviews/v3_eval_plan.md mục 2, 5, 6.3.
Làm giống hệt cham_test_lightgcn_v3.py (GPU ngắn, batch người dùng 256, kiểm val trước khi chấm test); phần chấm test
dùng đúng eval_cakg.evaluate_with_masks như lần chấm CaKG-Rec v1 (06_test_final.py, 15/10): 3 nhánh từ cùng hàm điểm.

Ví dụ: u có thân Canon EF trong train; ống X (ngàm Nikon F) bị mặt nạ QĐ 4-9 chặn. Nhánh "trước mặt nạ" vẫn xếp X; nhánh
"mat_na_qd49" (số chính) đặt điểm X = −∞; nhánh "mat_na_exists" (mô tả) dùng mặt nạ ∃b. Mỗi nhánh: full ranking
(bỏ train + item val), CVR strict / relaxed R1 / R2, Path Coverage, kịch bản, sampled 1+99, số người bị chặn item cần đoán.

Mỗi tiến trình làm 1 bước của 1 seed (--phase val|test --seed-only S; 08/11, kế hoạch 8.5: tiến trình hay chết do access
violation nên b5 lặp từng seed và chạy lại seed chết, tối đa 3 lần). result.json ghi sau cùng, trọn vẹn (tmp + os.replace);
seed đã có result.json + sha256 mảng khớp thì bỏ qua; thư mục seed dở dang đổi tên sang bên (_do_dang_<tag>), không xóa.
Các bước:
  1. Kiểm 5 lần huấn luyện: sha256 best.pt, cfg = 06_cakg_train.make_cfg(0,1, seed, lens_gate, trần 1.000), git sạch ở
     mọi bản ghi, best_epoch, NDCG@20 val trước / sau mặt nạ, dừng sớm, dữ liệu đầu vào; sha256 code ở bản ghi mới nhất
     = code hiện tại, bản ghi cũ hơn chỉ được khác train_05.py (sửa 7ff0b40 cho tăng max_epoch khi chạy tiếp).
  2. Kiểm val từng seed: chấm lại val trước mặt nạ và mặt nạ QĐ 4-9, so với result.json ("val", "val_mask") và mảng hạng
     lúc huấn luyện. Tiêu chí như LightGCN (kế hoạch 4.1). Một seed không ĐẠT -> DỪNG, không chấm test.
  3. Chấm test 3 nhánh mỗi seed, chỉ khi cả 5 seed val ĐẠT. Sau mỗi tiến trình nghỉ cho chuỗi v3 hồi lại (wait_chain_ok).
Bảng + bootstrap: tong_hop_test_cakg_v3.py (CPU, chỉ đọc mảng đã lưu).

Repo gốc E:\\DATN\\camera-store chỉ được ĐỌC. Mọi đầu ra ghi vào clone này: results/v3/test_cakg_<nhãn>/.
Chạy (từ thư mục camera-store-test; nên chạy bằng chay\\b5_cham_test_cakg.bat trong Command Prompt riêng):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/cham_test_cakg_v3.py --label <nhãn> --phase val|test --seed-only <S>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (dùng chung: sha_lf, rel, ngưỡng kiểm val, đường dẫn)

import argparse  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

E, C, EC, SRC, ROOT = M.E, M.C, M.EC, M.SRC, M.ROOT
T06 = importlib.import_module("06_cakg_train")
DEV = E.DEVICE
# (seed, thư mục, sha256 best.pt, best_epoch, NDCG@20 val trước mặt nạ, NDCG@20 val mặt nạ QĐ 4-9) — kế hoạch mục 9.1
RUNS = [
    (1, "results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1",
     "a3077dd35b0f918984e453c6a42cbc6605623717c3ce56e7f4b1c073a5e8b754", 470, 0.0412565414411758, 0.041249736660469286),
    (2, "results/v3/s25_20261106/cakg_v2A_lam1-1e-01_s2",
     "732199029fb25aa7eefe03fb9d71d7acc1e54263606a4e8912dfe6970dd6b075", 400, 0.0406085363017053, 0.04060755889370136),
    (3, "results/v3/s25_20261106/cakg_v2A_lam1-1e-01_s3",
     "38c232623d91703662d9338bea6adee7d272d672d7691feb4c08ad91d3a34295", 390, 0.04084850048006432, 0.04085022008158186),
    (4, "results/v3/s25_20261106/cakg_v2A_lam1-1e-01_s4",
     "1ceb6ef3704bf7ae5cfb29cb4f91269ee0aa76a2dee1220d1053e127ac3dea11", 410, 0.04122699571809614, 0.04126171588673818),
    (5, "results/v3/s25_20261106/cakg_v2A_lam1-1e-01_s5",
     "40df4638166901681656c8b498d2abe38c4a07df3283ec659864a3f9a014649c", 300, 0.04078725196607828, 0.04079145530081115),
]
LAM1, VARIANT, MAX_EPOCH = 0.1, "lens_gate", 1000
OLD_ONLY_DIFF = {"train_05.py"}          # bản ghi code cũ (trước khi chạy tiếp) chỉ được khác file này
BR = EC.ALL_BRANCHES                     # truoc_mat_na, mat_na_qd49 (số chính), mat_na_exists (mô tả)
VAL_BR = (("truoc_mat_na", "val", "val_"), ("mat_na_qd49", "val_mask", "val_mask_"))


def check_runs(log):
    cur = E.inputs_sha256()
    code_now = {}
    for seed, d, sha, bep, nd, ndm in RUNS:
        d = SRC / d
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert E.sha256(d / "best.pt") == sha, f"sha256 best.pt khác: {d}"
        want = T06.make_cfg(LAM1, seed, False, MAX_EPOCH, 10, 5, VARIANT)
        assert c["cfg"] == want, f"cấu hình khác cấu hình chốt: {d}\n {c['cfg']}\n {want}"
        gits = [c["git"], r["git_at_finish"]] + [m["git"] for m in c.get("max_epoch_changes", [])]
        assert all(not g["dirty"] for g in gits), f"huấn luyện trên cây git không sạch: {d} {gits}"
        assert (r["best_epoch"] == bep and r["val"]["full"]["ndcg@20"] == nd and r["val_mask"]["full"]["ndcg@20"] == ndm
                and r["stopped_early"] and not r["chua_chac_hoi_tu"]), f"khác kế hoạch: {d}"
        ck = torch.load(d / "best.pt", map_location="cpu", weights_only=False)
        assert int(ck["epoch"]) == bep, f"epoch trong best.pt khác: {d}"
        note = []
        for k, v in c["inputs_sha256"].items():
            if cur.get(k) == v:
                continue
            assert k.endswith(".py") and M.sha_lf(ROOT / k) == v, f"đầu vào khác lần huấn luyện: {k} ({d})"
            note.append(Path(k).name)
        assert set(c["inputs_sha256"]) == set(cur), f"danh sách đầu vào khác: {d}"
        recs = [c["code_sha256"]] + [m["code_sha256"] for m in c.get("max_epoch_changes", [])]
        for k in recs[-1]:
            if k not in code_now:
                p = next(q for q in (ROOT / "ai" / "pipeline" / k, ROOT / "ai" / "data" / "kg" / k) if q.exists())
                code_now[k] = (E.sha256(p), M.sha_lf(p))
        assert all(v in code_now[k] for k, v in recs[-1].items()), f"code bản ghi mới nhất khác code hiện tại: {d}"
        old_diff = sorted({k for rc in recs[:-1] for k, v in rc.items() if v not in code_now[k]})
        assert set(old_diff) <= OLD_ONLY_DIFF, f"bản ghi code cũ khác ngoài {OLD_ONLY_DIFF}: {old_diff} ({d})"
        log(f"  seed {seed}: {M.rel(d.relative_to(SRC))} | best epoch {bep} / chạy {r['epochs_run']} dừng sớm | NDCG@20 "
            f"val {nd:.6f}, mặt nạ {ndm:.6f} | git {[g['commit'][:7] for g in gits]} sạch | sha256 best.pt khớp | "
            f"code bản ghi mới nhất khớp ({len(recs[-1])} file)"
            + (f"; bản ghi cũ khác {old_diff} (sửa 7ff0b40, chạy tiếp)" if old_diff else "")
            + (f" | {', '.join(note)}: chỉ khác CRLF/LF" if note else ""))


def load_model(seed, d, train, log):
    d = SRC / d
    cfg = json.loads((d / "config.json").read_text(encoding="utf-8"))["cfg"]
    m = T06.build_cakg(cfg, train, log=lambda s: None)
    m.load_state_dict(torch.load(d / "best.pt", map_location=DEV, weights_only=False)["model"], strict=True)
    m.eval()
    return m


def arrays_ok(sd, res, keys=("arrays_sha256", "arrays_sha256_extra")):
    for k in keys:
        for fn, h in res.get(k, {}).items():
            if not (sd / fn).exists() or E.sha256(sd / fn) != h:
                return False
    return True


def set_aside(d, tag, log):
    """Thư mục seed dở dang (tiến trình chết giữa seed): đổi tên sang bên, KHÔNG xóa, rồi chấm lại seed đó."""
    if d.exists() and any(d.iterdir()):
        to = d.with_name(f"{d.name}_do_dang_{tag}")
        assert not to.exists()
        d.rename(to)
        log(f"  {d.name}: dở dang từ lần chạy trước (crash) -> đổi tên {to.name} (giữ làm bằng chứng), chấm lại")


def write_json(p, obj, tag):
    tmp = p.with_name(f"{p.name}.tmp_{tag}")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)                   # result.json ghi sau cùng và trọn vẹn: có file = seed đã xong


def val_done(vd):
    """check của val_s<seed>/result.json nếu đã kiểm xong (sha256 mảng khớp), không thì None."""
    rp = vd / "result.json"
    if not rp.exists():
        return None
    res = json.loads(rp.read_text(encoding="utf-8"))
    if "check" in res and all(arrays_ok(vd, res[br], ("arrays_sha256",)) for br, *_ in VAL_BR):
        return res["check"]
    return None


def test_done(sd):
    rp = sd / "result.json"
    if not rp.exists():
        return False
    res = json.loads(rp.read_text(encoding="utf-8"))
    assert all(arrays_ok(sd, res[br]) for br in BR), f"DỪNG: {sd} có result.json nhưng mảng sai sha256"
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True, help="cùng nhãn = chạy tiếp (bỏ qua seed đã xong)")
    ap.add_argument("--phase", choices=["val", "test"], required=True,
                    help="(08/11, kế hoạch 8.5) val: kiểm val 1 seed; test: chấm test 1 seed, chỉ khi cả 5 seed val ĐẠT")
    ap.add_argument("--seed-only", type=int, required=True, choices=[r[0] for r in RUNS],
                    help="mỗi tiến trình 1 seed (tiến trình hay chết do access violation); b5 lặp và chạy lại")
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    seed = a.seed_only
    assert RUNS[seed - 1][0] == seed
    d = RUNS[seed - 1][1]
    out = ROOT / "results" / "v3" / f"test_cakg_{a.label}"
    vd, sd = out / f"val_s{seed}", out / f"cakg_s{seed}"
    if a.phase == "val" and val_done(vd) is not None:
        ok = val_done(vd)["pass"]
        print(f"seed {seed}: val đã kiểm ở lần trước ({'ĐẠT' if ok else 'KHÔNG ĐẠT'}), sha256 mảng khớp -> bỏ qua", flush=True)
        sys.exit(0 if ok else 3)
    if a.phase == "test" and test_done(sd):
        print(f"seed {seed}: test đã chấm ở lần trước, sha256 mảng khớp -> bỏ qua", flush=True)
        sys.exit(0)
    assert DEV.type == "cuda", "cần GPU (CPU crash trong torch.sort, 07/11)"
    git = E.git_state()
    me = Path(__file__).resolve()
    git["script_tracked"] = subprocess.run(["git", "ls-files", "--error-unmatch", str(me)], cwd=ROOT,
                                           capture_output=True).returncode == 0
    src_git = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if (git["dirty"] or not git["script_tracked"]) and not a.allow_dirty:
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    tag = E.now_tag()
    name = f"{a.phase}_s{seed}_{tag}"
    log = E.Log(out / f"run_{name}.log")
    TN.setup(log, E, fault_file=open(out / f"faulthandler_{name}.txt", "w", encoding="utf-8"), gpu=True)
    t_all = time.time()
    meta = {"git_clone": git, "repo_goc_head": src_git, "script_sha256": E.sha256(me), "inputs_sha256": E.inputs_sha256(),
            "device": f"{DEV} ({torch.cuda.get_device_name(0)})", "torch": torch.__version__, "phase": a.phase,
            "seed": seed, "started": time.strftime("%Y-%m-%d %H:%M:%S"),
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 9, 8.5"}
    log(f"cham_test_cakg_v3 | {a.phase} seed {seed} | clone git {git} | repo gốc {src_git[:10]} (chỉ đọc) | "
        f"{M.meta_dev()} | torch {torch.__version__} | script sha256 {meta['script_sha256'][:12]}")

    log("\n1. Kiểm 5 lần huấn luyện:")
    check_runs(log)

    if a.phase == "val":
        log(f"\n2. Kiểm val chấm lại seed {seed} (trước mặt nạ, mặt nạ QĐ 4-9):")
        set_aside(vd, tag, log)
        vd.mkdir(exist_ok=True)
        ev = E.EvalContext("val")
        masks = EC.masks_on_device(ev, device=DEV)
        model = load_model(seed, d, ev.train, log)
        sf = model.score_fn()
        res, chk = {}, {"pass": True}
        for br, key, pre in VAL_BR:
            t = time.time()
            f_ = sf if br == "truoc_mat_na" else EC.mask_scorer(sf, *masks["qd49"])
            r = E.evaluate(f_, ev, log=lambda s: None, save_dir=vd, prefix=pre)
            old = json.loads((SRC / d / "result.json").read_text(encoding="utf-8"))[key]["full"]
            mx = max(abs(r["full"][k] - old[k]) for k in old)
            assert np.array_equal(np.load(vd / f"{pre}users.npy"), np.load(SRC / d / f"{pre}users.npy"))
            ndf = int((np.load(vd / f"{pre}rank_full.npy") != np.load(SRC / d / f"{pre}rank_full.npy")).sum())
            ok = mx <= M.VAL_MAX_ABS and ndf <= M.VAL_MAX_FRAC_RANK * len(ev.split.users)
            chk[br] = {"ndcg20_new": r["full"]["ndcg@20"], "ndcg20_old": old["ndcg@20"], "max_abs": mx, "n_rank_diff": ndf,
                       "n_users": int(len(ev.split.users)), "pass": bool(ok)}
            chk["pass"] &= bool(ok)
            res[br] = r
            log(f"  seed {seed} {br}: NDCG@20 val chấm lại {r['full']['ndcg@20']:.6f} / result.json {old['ndcg@20']:.6f} | "
                f"lệch lớn nhất {mx:.2e} | người có hạng khác {ndf:,} | {'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({time.time() - t:.0f}s)")
        res["check"] = chk
        write_json(vd / "result.json", res, tag)
        TN.mem(log, f"sau val seed {seed}")
        meta["val_check"] = chk
        rc_ = 0 if chk["pass"] else 3
        if rc_:
            log(f"DỪNG: kiểm val seed {seed} KHÔNG ĐẠT, không chấm test.")
    else:
        log(f"\n2. Điều kiện chấm test: cả {len(RUNS)} seed đã kiểm val và ĐẠT:")
        vc = {s: val_done(out / f"val_s{s}") for s, *_ in RUNS}
        for s, c in vc.items():
            log(f"  seed {s}: {'chưa kiểm' if c is None else ('ĐẠT' if c['pass'] else 'KHÔNG ĐẠT')}")
        if not all(c is not None and c["pass"] for c in vc.values()):
            log("DỪNG: chưa đủ 5 seed val ĐẠT, không chấm test.")
            log.close()
            sys.exit(3)
        meta["val_check"] = vc
        log(f"\n3. Chấm test 3 nhánh seed {seed} (bỏ train + item val):")
        set_aside(sd, tag, log)
        train = C.load_train()           # = EvalContext("val").train của bản cũ (cùng C.load_train())
        ev = E.EvalContext("test", train)
        sp = ev.split
        log(f"  test: {len(sp.users):,} người; người có thân {len(ev.bodies):,}; kịch bản "
            + ", ".join(f"{g} {int((ev.scn_lab == g).sum()):,}" for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")))
        masks = EC.masks_on_device(ev, device=DEV)
        rc = EC.relaxed_context(ev.train, ev.bodies)
        pctx = EC.PathContext(ev.train, ev.item_type)
        TN.mem(log, "sau khi nạp tập test + mặt nạ")
        t = time.time()
        model = load_model(seed, d, train, log)
        res = EC.evaluate_with_masks(model.score_fn(), ev, rc, pctx, log=lambda s: None, save_dir=sd,
                                     tag=f"cakg_s{seed} ", branches=BR, masks=masks)
        for br, r in res.items():
            r["checkpoint"] = {"dir": d, "seed": seed, "best_pt_sha256": RUNS[seed - 1][2]}
            log(f"  seed {seed} {br}: R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} "
                f"R@20 {r['full']['recall@20']:.4f} NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} "
                f"PC@10 {r['path_coverage']['pc@10']:.4f}"
                + (f" | bị chặn {r['n_target_blocked']}" if "n_target_blocked" in r else ""))
        write_json(sd / "result.json", res, tag)
        log(f"  seed {seed}: xong {time.time() - t:.0f}s")
        TN.mem(log, f"sau test seed {seed}")
        rc_ = 0
    meta.update(finished=time.strftime("%Y-%m-%d %H:%M:%S"), minutes=round((time.time() - t_all) / 60, 1),
                peak_ram_gb={"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)},
                peak_vram_reserved_gb=round(TN.PEAK.get("vram", 0.0), 3), exit=rc_)
    write_json(out / f"meta_cham_{name}.json", meta, tag)
    if rc_ == 0:
        TN.wait_chain_ok(log)            # cho chuỗi v3 hồi lại trước tiến trình kế tiếp
    log(f"\n-> {a.phase} seed {seed} xong ({meta['minutes']} phút), EXIT {rc_}. Bảng + bootstrap (sau cả 5 seed test): "
        f"tong_hop_test_cakg_v3.py --dir results/v3/test_cakg_{a.label}")
    log.close()
    sys.exit(rc_)


if __name__ == "__main__":
    main()
