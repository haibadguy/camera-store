"""
cham_test_mohinh_v3.py -- Chấm test KGAT, R-GCN và 2 ablation CaKG-Rec v2 A (5 seed mỗi mô hình) một lần, theo kế
hoạch viết trước E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 10 (11/11/2026) và docs/reviews/v3_eval_plan.md
mục 2, 5, 6.3. Làm giống hệt cham_test_cakg_v3.py (b5): GPU ngắn, batch người dùng 256, mỗi tiến trình 1 bước của 1
seed, kiểm val cả 5 seed trước rồi mới chấm test.

Ví dụ: KGAT seed 3 -> nạp best.pt (epoch 560), chấm lại val trước mặt nạ, so với result.json lúc huấn luyện (lệch ≤ 1e-4,
người có hạng khác ≤ 0,1%); đủ 5 seed ĐẠT thì chấm test: full ranking bỏ train + item val, CVR strict / relaxed, Path
Coverage, kịch bản, sampled 1+99 — đúng eval_cakg.evaluate_with_masks như các lần chấm trước.

Mô hình (--model) và nhánh chấm test:
  kgat  : KGAT lr 1e-4 (v3_final.toml)           — chỉ trước mặt nạ (như 06_test_final, cakg_eval_plan mục 3)
  rgcn  : R-GCN lr 1e-3 (v3_final.toml)          — chỉ trước mặt nạ (như 05_test_final); seed 1–3 là lần cũ đã dừng sớm
                                                    dưới trần 100 (giữ, v3_eval_plan mục 4), seed 4–5 mới (trần 1.000)
  abl0  : CaKG-Rec v2 A λ1 = 0                   — 3 nhánh (trước, mặt nạ QĐ 4-9, ∃b), như ablation ở 06_test_final
  ablns : CaKG-Rec v2 A λ1 = 0,1 bỏ suitable_for — 3 nhánh
Các bước:
  check (CPU, không cần GPU): kiểm 5 lần huấn luyện của mô hình: sha256 best.pt, cfg = cfg chốt (chỉ khác seed; R-GCN
        seed cũ khác thêm max_epoch 100), git sạch, best_epoch, NDCG@20 val (và val mặt nạ với ablation), dừng sớm, dữ
        liệu đầu vào, code (bản ghi mới nhất = code hiện tại; R-GCN lần cũ không ghi code -> git diff từ commit huấn
        luyện tới HEAD phải rỗng với các file R-GCN dùng). val và test đều chạy lại bước này trước.
  val : chấm lại val 1 seed; một seed không ĐẠT -> EXIT 3, không chấm test.
  test: chấm test 1 seed, chỉ khi cả 5 seed val ĐẠT.
Bảng + bootstrap + so sánh đăng ký trước: tong_hop_test_mohinh_v3.py (CPU, chỉ đọc mảng đã lưu).

Repo gốc E:\\DATN\\camera-store chỉ được ĐỌC. Đầu ra: results/v3/test_<model>_<nhãn>/ trong clone này.
Chạy (từ camera-store-test, nên chạy bằng chay\\b7_cham_test_mohinh.bat):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/cham_test_mohinh_v3.py --model kgat --label <nhãn> --phase check|val|test [--seed-only S]
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402
import cham_test_lightgcn_v3 as M  # noqa: E402  (sha_lf, rel, ngưỡng kiểm val, đường dẫn)
import cham_test_cakg_v3 as K  # noqa: E402  (arrays_ok, set_aside, write_json — cùng cách của b5)

import argparse  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import tomllib  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

E, C, EC, SRC, ROOT = M.E, M.C, M.EC, M.SRC, M.ROOT
T05 = M.T05
T06 = K.T06
T07 = importlib.import_module("07_kgat_train")
T06F = importlib.import_module("06_test_final")       # load_model (cakg, kgat) — dùng lại, không sửa
DEV = E.DEVICE
FIN = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))
ALL3 = EC.ALL_BRANCHES
VAL_PRE = (("truoc_mat_na", "val", "val_"),)
VAL_PRE_MASK = (("truoc_mat_na", "val", "val_"), ("mat_na_qd49", "val_mask", "val_mask_"))
# (seed, thư mục ở repo gốc, sha256 best.pt, best_epoch, NDCG@20 val trước mặt nạ, NDCG@20 val mặt nạ hoặc None)
# — ghi ở kế hoạch mục 10.2 trước khi chạy (đọc từ result.json / best.pt 11/11)
MODELS = {
    "kgat": {"ten": "KGAT (lr 1e-4)", "kind": "kgat", "branches": ("truoc_mat_na",), "val": VAL_PRE, "runs": [
        (1, "results/v3/s1_20261106/kgat_lr-1e-04_s1",
         "e9518022f6386d7be3c34d9338cc32ff23331b73b77037872d973835c0e22384", 620, 0.03322484724899499, None),
        (2, "results/v3/s25_20261106/kgat_lr-1e-04_s2",
         "5bbb45a22bec6e8e3717848e2244b4e00fc457915d0280f12cb2875b049d56af", 560, 0.03300771459531189, None),
        (3, "results/v3/s25_20261106/kgat_lr-1e-04_s3",
         "6b35f792370625db701a1de9c0adfbab00c96aa7068e40f8d85b1ac8aa56715e", 560, 0.0336572046090278, None),
        (4, "results/v3/s25_20261106/kgat_lr-1e-04_s4",
         "3652e194fb78b32060de7e0e60c220497d591f2dd50373419263c52affa6a927", 600, 0.032698477854196516, None),
        (5, "results/v3/s25_20261106/kgat_lr-1e-04_s5",
         "55e7f855ea74ff728fb60c43cd9071cc8749f7aed5dcd4ee5f886a3f6f077d15", 530, 0.03260122121882598, None)]},
    "rgcn": {"ten": "R-GCN (lr 1e-3)", "kind": "rgcn", "branches": ("truoc_mat_na",), "val": VAL_PRE, "runs": [
        (1, "results/n5/val_sweep_20261010/val_rgcn_lr-1e-03_s1",
         "946a4cbf638b7f298d8d947c7474b57749747bfa92feafbe1260ba146ff42b45", 20, 0.022866474314740273, None),
        (2, "results/n5/final_20261009/rgcn_lr-1e-03_s2",
         "92152f6f8a1e72d967008e4ea3cf602f1f889c19b41918016e4b177a67801b77", 15, 0.023238819749362264, None),
        (3, "results/n5/final_20261009/rgcn_lr-1e-03_s3",
         "8cb7cb85e53f57857fee66ea5c34da7f7b9a8116a95c6b79df54a96a6eb8abe5", 35, 0.02271578558029027, None),
        (4, "results/v3/s25_20261106/rgcn_lr-1e-03_s4",
         "baefe222dbbee269dc0ee17386e6bf13575a99e6058775416d220142f2ecabf4", 20, 0.022683416867995406, None),
        (5, "results/v3/s25_20261106/rgcn_lr-1e-03_s5",
         "b9ba6f018cce8425e70bc64a5e624d0ac87e1843862eacffecc06e236bd3407f", 30, 0.021868487499663164, None)]},
    "abl0": {"ten": "CaKG-Rec v2 A λ1 = 0", "kind": "cakg", "lam1": 0.0, "drop": False, "branches": ALL3,
             "val": VAL_PRE_MASK, "runs": [
        (1, "results/v3/abl_20261106/abl_v2A_lam1-0_s1",
         "50184f64d8f807263c12bd72b674059d19d13abfd41d64608587035ae478aa9a", 340, 0.040760488145266886, 0.04079346890523783),
        (2, "results/v3/abl_20261106/abl_v2A_lam1-0_s2",
         "cc3555f9d58230119f12ac66b090edd97651ae344fbc0cca40b7dc98af453143", 330, 0.04043269482655971, 0.04042941744829492),
        (3, "results/v3/abl_20261106/abl_v2A_lam1-0_s3",
         "88ab8137eb505733f817ae8b05710316ae9712e893752420ed7ea9673778085a", 430, 0.04100588069993779, 0.04098252634906856),
        (4, "results/v3/abl_20261106/abl_v2A_lam1-0_s4",
         "4b935fd3c5ff06751c6a67bd32ddaff9e0b05e5d71595ab1e11921d03559f070", 510, 0.04158901997418081, 0.04165266084224264),
        (5, "results/v3/abl_20261106/abl_v2A_lam1-0_s5",
         "ec71d7e1ccf8b17a43f20cf97cc06d2e4db435b521794c7e1ee5078aae100a7b", 300, 0.04082161682312985,
         0.040844875259280294)]},
    "ablns": {"ten": "CaKG-Rec v2 A λ1 = 0,1 bỏ suitable_for", "kind": "cakg", "lam1": 0.1, "drop": True,
              "branches": ALL3, "val": VAL_PRE_MASK, "runs": [
        (1, "results/v3/abl_20261106/abl_v2A_lam1-1e-01_nosuit_s1",
         "9d9882e61705a939e6808579453b2759a31684f913f40a0e7c70150fff3f4ee2", 560, 0.041120364882461555,
         0.041120218754827624),
        (2, "results/v3/abl_20261106/abl_v2A_lam1-1e-01_nosuit_s2",
         "876cd23722d26e5a02b4a0b5fd14729d9320ca46196f5f277bdf71b83791d4f2", 350, 0.041114430263014, 0.04113277099989888),
        (3, "results/v3/abl_20261106/abl_v2A_lam1-1e-01_nosuit_s3",
         "b4e54c01f0c0776f47931ce00620543645bd7b44219e3dbc216989f07da6633d", 390, 0.04056871699965604, 0.04055898721461537),
        (4, "results/v3/abl_20261106/abl_v2A_lam1-1e-01_nosuit_s4",
         "f904d45422780e55a4bc21752483ec9d1245dbf094028c383ce358ede872e4f5", 620, 0.04148325799792011, 0.04146750176728366),
        (5, "results/v3/abl_20261106/abl_v2A_lam1-1e-01_nosuit_s5",
         "eda771bd9cf8a77a34447768d355fed86098406d17a61565b703673826ba7c84", 390, 0.04087700202025191,
         0.04084533044058222)]},
}
OLD_ONLY_DIFF = {"train_05.py"}          # bản ghi code cũ (trước khi chạy tiếp) chỉ được khác file này (như b5)
RGCN_FILES = ("ai/pipeline/05c_rgcn_train.py", "ai/pipeline/common_05.py", "ai/pipeline/eval_05.py")
RGCN_OLD_MAX_EPOCH = 100                 # lần cũ 09–10/10 (n5), đã dừng sớm -> giữ (v3_eval_plan mục 4)


def want_cfg(spec, seed, c):
    """cfg chốt cho seed này (để so ==)."""
    if spec["kind"] == "kgat":
        return T07.make_cfg(FIN["kgat"]["lr"], seed, 1000, 10, 5)
    if spec["kind"] == "cakg":
        return T06.make_cfg(spec["lam1"], seed, spec["drop"], 1000, 10, 5, "lens_gate")
    base = {"dim": 64, "n_layers": 2, "num_bases": 2, "aggr": "mean", "root_weight": True, "edge_dropout": 0.4,
            "decoder": "DistMult", "l2_decoder": 0.01, "loss": "BPR", "lr": FIN["rgcn"]["lr"], "batch": 2048,
            "drop_ngam_khong_chac": True, "init": "xavier_uniform", "seed": seed,
            "max_epoch": 1000, "eval_every": 5, "patience": 5, "select_metric": "val ndcg@20 full ranking"}
    if c["cfg"].get("max_epoch") == RGCN_OLD_MAX_EPOCH:
        base["max_epoch"] = RGCN_OLD_MAX_EPOCH
    return base


def check_runs(spec, log):
    cur = E.inputs_sha256()
    code_now = {}
    for seed, d, sha, bep, nd, ndm in spec["runs"]:
        d = SRC / d
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert E.sha256(d / "best.pt") == sha, f"sha256 best.pt khác: {d}"
        want = want_cfg(spec, seed, c)
        assert c["cfg"] == want, f"cấu hình khác cấu hình chốt: {d}\n {c['cfg']}\n {want}"
        gits = [c["git"], r["git_at_finish"]] + [m["git"] for m in c.get("max_epoch_changes", [])]
        assert all(not g["dirty"] for g in gits), f"huấn luyện trên cây git không sạch: {d} {gits}"
        ok = (r["best_epoch"] == bep and r["val"]["full"]["ndcg@20"] == nd and r["stopped_early"]
              and not r["chua_chac_hoi_tu"] and (ndm is None or r["val_mask"]["full"]["ndcg@20"] == ndm))
        assert ok, f"khác kế hoạch (best_epoch / NDCG@20 val / dừng sớm): {d}"
        ck = torch.load(d / "best.pt", map_location="cpu", weights_only=False)
        assert int(ck["epoch"]) == bep, f"epoch trong best.pt khác: {d}"
        note = []
        for k, v in c["inputs_sha256"].items():
            if cur.get(k) == v:
                continue
            assert k.endswith(".py") and M.sha_lf(ROOT / k) == v, f"đầu vào khác lần huấn luyện: {k} ({d})"
            note.append(Path(k).name)
        assert set(c["inputs_sha256"]) == set(cur), f"danh sách đầu vào khác: {d}"
        recs = [c.get("code_sha256", {})] + [m["code_sha256"] for m in c.get("max_epoch_changes", [])]
        if recs[-1]:
            for k in recs[-1]:
                if k not in code_now:
                    p = next(q for q in (ROOT / "ai" / "pipeline" / k, ROOT / "ai" / "data" / "kg" / k) if q.exists())
                    code_now[k] = (E.sha256(p), M.sha_lf(p))
            assert all(v in code_now[k] for k, v in recs[-1].items()), f"code bản ghi mới nhất khác code hiện tại: {d}"
            old_diff = sorted({k for rc in recs[:-1] for k, v in rc.items() if v not in code_now[k]})
            assert set(old_diff) <= OLD_ONLY_DIFF, f"bản ghi code cũ khác ngoài {OLD_ONLY_DIFF}: {old_diff} ({d})"
            code_note = f"code bản ghi mới nhất khớp ({len(recs[-1])} file)" + (
                f"; bản ghi cũ khác {old_diff} (sửa 7ff0b40, chạy tiếp)" if old_diff else "")
        else:                            # R-GCN lần cũ (09–10/10): config.json chưa ghi sha256 code
            assert spec["kind"] == "rgcn", f"thiếu code_sha256: {d}"
            g = subprocess.run(["git", "diff", "--quiet", c["git"]["commit"], "HEAD", "--", *RGCN_FILES], cwd=ROOT)
            assert g.returncode == 0, f"code R-GCN đổi từ {c['git']['commit'][:7]} tới HEAD: {RGCN_FILES}"
            code_note = f"không ghi sha256 code (lần cũ); git diff {c['git']['commit'][:7]}..HEAD rỗng với 05c, common_05, eval_05"
        log(f"  seed {seed}: {M.rel(d.relative_to(SRC))} | best epoch {bep} / chạy {r['epochs_run']} dừng sớm (trần "
            f"{c['cfg']['max_epoch']}) | NDCG@20 val {nd:.6f}" + (f", mặt nạ {ndm:.6f}" if ndm is not None else "")
            + f" | git {[g['commit'][:7] for g in gits]} sạch | sha256 best.pt khớp | {code_note}"
            + (f" | {', '.join(note)}: chỉ khác CRLF/LF" if note else ""))


def load_model(spec, d, train, log):
    d = SRC / d
    if spec["kind"] == "rgcn":
        m, _ = T05.load_model("R-GCN", d, train, log)
        return m
    return T06F.load_model(spec["kind"], d, train, log)


def val_done(vd, spec):
    rp = vd / "result.json"
    if not rp.exists():
        return None
    res = json.loads(rp.read_text(encoding="utf-8"))
    if "check" in res and all(K.arrays_ok(vd, res[br], ("arrays_sha256",)) for br, *_ in spec["val"]):
        return res["check"]
    return None


def test_done(sd, spec):
    rp = sd / "result.json"
    if not rp.exists():
        return False
    res = json.loads(rp.read_text(encoding="utf-8"))
    assert all(K.arrays_ok(sd, res[br]) for br in spec["branches"]), f"DỪNG: {sd} có result.json nhưng mảng sai sha256"
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=list(MODELS))
    ap.add_argument("--label", required=True, help="cùng nhãn = chạy tiếp (bỏ qua seed đã xong)")
    ap.add_argument("--phase", choices=["check", "val", "test"], required=True)
    ap.add_argument("--seed-only", type=int, default=None, choices=[1, 2, 3, 4, 5])
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    spec = MODELS[a.model]
    out = ROOT / "results" / "v3" / f"test_{a.model}_{a.label}"
    if a.phase == "check":                           # chỉ đọc, CPU; log riêng tên mới
        out.mkdir(parents=True, exist_ok=True)
        log = E.Log(out / f"check_{E.now_tag()}.log")
        log(f"cham_test_mohinh_v3 | {a.model} | check | clone git {E.git_state()}")
        check_runs(spec, log)
        log("KIỂM 5 LẦN HUẤN LUYỆN: ĐẠT")
        log.close()
        sys.exit(0)
    assert a.seed_only is not None, "--seed-only bắt buộc với val / test"
    seed = a.seed_only
    run = spec["runs"][seed - 1]
    assert run[0] == seed
    d = run[1]
    vd, sd = out / f"val_s{seed}", out / f"{a.model}_s{seed}"
    if a.phase == "val" and val_done(vd, spec) is not None:
        ok = val_done(vd, spec)["pass"]
        print(f"{a.model} seed {seed}: val đã kiểm ở lần trước ({'ĐẠT' if ok else 'KHÔNG ĐẠT'}) -> bỏ qua", flush=True)
        sys.exit(0 if ok else 3)
    if a.phase == "test" and test_done(sd, spec):
        print(f"{a.model} seed {seed}: test đã chấm ở lần trước, sha256 mảng khớp -> bỏ qua", flush=True)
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
            "device": f"{DEV} ({torch.cuda.get_device_name(0)})", "torch": torch.__version__, "model": a.model,
            "phase": a.phase, "seed": seed, "started": time.strftime("%Y-%m-%d %H:%M:%S"),
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 10"}
    log(f"cham_test_mohinh_v3 | {spec['ten']} | {a.phase} seed {seed} | clone git {git} | repo gốc {src_git[:10]} (chỉ "
        f"đọc) | {M.meta_dev()} | torch {torch.__version__} | script sha256 {meta['script_sha256'][:12]}")
    log("\n1. Kiểm 5 lần huấn luyện:")
    check_runs(spec, log)

    if a.phase == "val":
        log(f"\n2. Kiểm val chấm lại seed {seed} ({', '.join(b for b, *_ in spec['val'])}):")
        K.set_aside(vd, tag, log)
        vd.mkdir(exist_ok=True)
        ev = E.EvalContext("val")
        masks = EC.masks_on_device(ev, device=DEV)
        model = load_model(spec, d, ev.train, log)
        sf = model.score_fn()
        res, chk = {}, {"pass": True}
        for br, key, pre in spec["val"]:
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
        K.write_json(vd / "result.json", res, tag)
        TN.mem(log, f"sau val seed {seed}")
        meta["val_check"] = chk
        rc_ = 0 if chk["pass"] else 3
        if rc_:
            log(f"DỪNG: kiểm val seed {seed} KHÔNG ĐẠT, không chấm test.")
    else:
        log(f"\n2. Điều kiện chấm test: cả 5 seed đã kiểm val và ĐẠT:")
        vc = {s: val_done(out / f"val_s{s}", spec) for s, *_ in spec["runs"]}
        for s, c in vc.items():
            log(f"  seed {s}: {'chưa kiểm' if c is None else ('ĐẠT' if c['pass'] else 'KHÔNG ĐẠT')}")
        if not all(c is not None and c["pass"] for c in vc.values()):
            log("DỪNG: chưa đủ 5 seed val ĐẠT, không chấm test.")
            log.close()
            sys.exit(3)
        meta["val_check"] = vc
        log(f"\n3. Chấm test seed {seed}, nhánh {', '.join(spec['branches'])} (bỏ train + item val):")
        K.set_aside(sd, tag, log)
        train = C.load_train()
        ev = E.EvalContext("test", train)
        sp = ev.split
        log(f"  test: {len(sp.users):,} người; người có thân {len(ev.bodies):,}; kịch bản "
            + ", ".join(f"{g} {int((ev.scn_lab == g).sum()):,}" for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")))
        masks = EC.masks_on_device(ev, device=DEV)
        rc = EC.relaxed_context(ev.train, ev.bodies)
        pctx = EC.PathContext(ev.train, ev.item_type)
        TN.mem(log, "sau khi nạp tập test + mặt nạ")
        t = time.time()
        model = load_model(spec, d, train, log)
        res = EC.evaluate_with_masks(model.score_fn(), ev, rc, pctx, log=lambda s: None, save_dir=sd,
                                     tag=f"{a.model}_s{seed} ", branches=spec["branches"], masks=masks)
        for br, r in res.items():
            r["checkpoint"] = {"dir": d, "seed": seed, "best_pt_sha256": run[2]}
            log(f"  seed {seed} {br}: R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} "
                f"R@20 {r['full']['recall@20']:.4f} NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} "
                f"PC@10 {r['path_coverage']['pc@10']:.4f}"
                + (f" | bị chặn {r['n_target_blocked']}" if "n_target_blocked" in r else ""))
        K.write_json(sd / "result.json", res, tag)
        log(f"  seed {seed}: xong {time.time() - t:.0f}s")
        TN.mem(log, f"sau test seed {seed}")
        rc_ = 0
    meta.update(finished=time.strftime("%Y-%m-%d %H:%M:%S"), minutes=round((time.time() - t_all) / 60, 1),
                peak_ram_gb={"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)},
                peak_vram_reserved_gb=round(TN.PEAK.get("vram", 0.0), 3), exit=rc_)
    K.write_json(out / f"meta_cham_{name}.json", meta, tag)
    if rc_ == 0:
        TN.wait_chain_ok(log)
    log(f"\n-> {a.model} {a.phase} seed {seed} xong ({meta['minutes']} phút), EXIT {rc_}.")
    log.close()
    sys.exit(rc_)


if __name__ == "__main__":
    main()
