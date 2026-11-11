"""
cham_test_itemknn_v3.py -- Chấm test ItemKNN (RecBole 1.2.1, cấu hình chốt [itemknn] trong ai/config/v3_final.toml)
một lần, theo kế hoạch E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 10 (11/11/2026). CHẠY BẰNG VENV RECBOLE
(E:\\DATN\\venvs\\recbole), như run_recbole.py --group-eval lúc chọn k.

Ví dụ: u có train {A, B}; ItemKNN cho điểm sản phẩm X = sim(X, A) + sim(X, B) (mỗi sản phẩm giữ k = 200 láng giềng
giống nhất theo cosine). Chấm test bằng bộ chấm của NHÓM như mọi mô hình khác: full ranking bỏ train + item val, hòa
xếp theo π, CVR, kịch bản, Path Coverage — eval_cakg.evaluate_with_masks, chỉ nhánh trước mặt nạ (baseline).

Các bước (--phase):
  val : dựng lại cấu hình RecBole đúng như lần chạy chọn k (so từng khóa với config_used.json, trừ checkpoint_dir /
        log_root), nạp checkpoint (sha256 khớp toml), chấm lại val bằng bộ chấm nhóm, so với result.json và
        val_rank_full.npy lúc chạy (tiêu chí như mọi mô hình: lệch ≤ 1e-4, người có hạng khác ≤ 0,1%). Không ĐẠT -> EXIT 3.
  test: chỉ khi val đã ĐẠT; chấm test, lưu mảng từng người test_truoc_mat_na_*.npy + result.json.
Lịch sử dùng cho điểm = ma trận train (như lúc chọn k); test bỏ train + item val khỏi ứng viên (QĐ 5-1).

Repo gốc chỉ ĐỌC (dữ liệu RecBole camera_loo, checkpoint). Đầu ra: results/v3/test_itemknn_<nhãn>/ trong clone.
Chạy (từ camera-store-test, nên chạy bằng chay\\b8_cham_test_itemknn.bat):
  E:\\DATN\\venvs\\recbole\\Scripts\\python.exe -B ai/survey/v3/cham_test_itemknn_v3.py --label <nhãn> --phase val|test
"""
import argparse
import faulthandler
import hashlib
import json
import os
import subprocess
import sys
import time
import tomllib
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SRC = Path(r"E:\DATN\camera-store")
DATA_SRC = SRC / "ai" / "data" / "recbole"          # dữ liệu RecBole chỉ có ở repo gốc (không đưa vào git)
DATASET = "camera_loo"
FIN = tomllib.loads((ROOT / "ai" / "config" / "v3_final.toml").read_text(encoding="utf-8"))["itemknn"]
REPO = Path(FIN.get("repo", SRC))                # repo chứa lần chạy k chốt (k = 400 chạy ở clone, kế hoạch 10.1a)
VAL_MAX_ABS, VAL_MAX_FRAC_RANK = 1e-4, 0.001      # = cham_test_lightgcn_v3 (kế hoạch 4.1)
SKIP_KEYS = {"checkpoint_dir", "log_root"}         # đường dẫn ghi của lần chạy -> không so


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_state():
    def run(*a):
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return {"commit": run("rev-parse", "HEAD"), "dirty": bool(run("status", "--porcelain", "--untracked-files=no"))}


def write_json(p, obj, tag):
    tmp = p.with_name(f"{p.name}.tmp_{tag}")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    os.replace(tmp, p)


def strv(v):
    """Như run_recbole lúc ghi config_used.json."""
    return v if isinstance(v, (int, float, str, bool, list, dict, type(None))) else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--phase", choices=["check", "val", "test"], required=True,
                    help="check: chỉ so cấu hình / checkpoint / dữ liệu, không nạp dữ liệu, không chấm")
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    a = ap.parse_args()
    out = ROOT / "results" / "v3" / f"test_itemknn_{a.label}"
    vd, sd = out / "val", out / "itemknn"
    if a.phase == "val" and (vd / "result.json").exists():
        vc_ = json.loads((vd / "result.json").read_text(encoding="utf-8"))["check"]
        assert vc_.get("k") == FIN["k"], f"DỪNG: val đã kiểm với k = {vc_.get('k')}, toml chốt k = {FIN['k']}"
        ok = vc_["pass"]
        print(f"ItemKNN: val đã kiểm ở lần trước ({'ĐẠT' if ok else 'KHÔNG ĐẠT'}) -> bỏ qua", flush=True)
        sys.exit(0 if ok else 3)
    if a.phase == "test" and (sd / "result.json").exists():
        k_ = json.loads((sd / "result.json").read_text(encoding="utf-8"))["truoc_mat_na"]["checkpoint"]["k"]
        assert k_ == FIN["k"], f"DỪNG: test đã chấm với k = {k_}, toml chốt k = {FIN['k']}"
        print("ItemKNN: test đã chấm ở lần trước -> bỏ qua", flush=True)
        sys.exit(0)
    git = git_state()
    me = Path(__file__).resolve()
    git["script_tracked"] = subprocess.run(["git", "ls-files", "--error-unmatch", str(me)], cwd=ROOT,
                                           capture_output=True).returncode == 0
    if (git["dirty"] or not git["script_tracked"]) and not (a.allow_dirty or a.phase == "check"):
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True, exist_ok=True)
    tag = time.strftime("%Y%m%d_%H%M%S")
    name = f"{a.phase}_{tag}"
    lf = open(out / f"run_{name}.log", "w", encoding="utf-8")
    ff = open(out / f"faulthandler_{name}.txt", "w", encoding="utf-8")
    faulthandler.enable(file=ff, all_threads=True)

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    import numpy as np
    import torch
    _orig_load = torch.load

    def _load(*args, **kw):          # checkpoint RecBole 1.2.1 chứa đối tượng Config (như run_recbole.py)
        kw.setdefault("weights_only", False)
        return _orig_load(*args, **kw)
    torch.load = _load
    torch.set_num_threads(2)
    import recbole
    from recbole.config import Config
    from recbole.data import create_dataset, data_preparation
    from recbole.data.interaction import Interaction
    from recbole.utils import get_model, init_seed
    sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
    import common_05 as C
    import eval_05 as E
    import eval_cakg as EC

    rd = REPO / FIN["run_dir"]
    cu = json.loads((rd / "config_used.json").read_text(encoding="utf-8"))
    rj = json.loads((rd / "result.json").read_text(encoding="utf-8"))
    ckp = REPO / FIN["checkpoint"]
    log(f"cham_test_itemknn_v3 | {a.phase} | clone git {git} | RecBole {recbole.__version__} torch {torch.__version__} "
        f"numpy {np.__version__} | {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'} | "
        f"script sha256 {sha256(me)[:12]}")
    log(f"1. Kiểm cấu hình chốt: k = {FIN['k']}, shrink {FIN['shrink']} | {REPO.as_posix()}/{FIN['run_dir']}")
    assert rj["checkpoint"] == FIN["checkpoint"] and sha256(ckp) == FIN["checkpoint_sha256"], "checkpoint khác toml"
    assert not cu["git"]["dirty"] and not rj["git_at_finish"]["dirty"]
    assert cu["recbole"] == recbole.__version__ and cu["torch"] == torch.__version__, (cu["recbole"], cu["torch"])
    inputs = {p.name: sha256(p) for p in sorted((DATA_SRC / DATASET).glob(f"{DATASET}.*"))}
    assert inputs == cu["inputs_sha256"], "dữ liệu RecBole khác lần chạy"
    # cấu hình = run_recbole.py (ItemKNN, --epochs 1 --group-eval --set k=.. --set shrink=0.0), chỉ đổi thư mục ghi
    cfg = {
        "data_path": str(DATA_SRC), "benchmark_filename": ["train", "valid", "test"],
        "USER_ID_FIELD": "user_id", "ITEM_ID_FIELD": "item_id", "TIME_FIELD": None, "RATING_FIELD": None,
        "load_col": {"inter": ["user_id", "item_id"]},
        "user_inter_num_interval": "[0,inf)", "item_inter_num_interval": "[0,inf)", "rm_dup_inter": None,
        "filter_inter_by_user_or_item": False,
        "eval_args": {"group_by": "user", "order": "RO", "split": {"RS": [0.8, 0.1, 0.1]}, "mode": "full"},
        "metrics": ["Recall", "NDCG", "Hit"], "topk": [5, 10, 20], "valid_metric": "NDCG@20",
        "metric_decimal_place": 8, "eval_batch_size": 4096,
        "epochs": 1, "train_batch_size": 2048, "learner": "adam",
        "learning_rate": 1e-3, "train_neg_sample_args": {"distribution": "uniform", "sample_num": 1,
                                                         "dynamic": False, "candidate_num": 0},
        "eval_step": 1, "stopping_step": 4,
        "seed": 1, "reproducibility": True, "device": "cuda" if torch.cuda.is_available() else "cpu",
        "checkpoint_dir": str(out / "ckpt_khong_dung"), "log_root": str(out / "recbole_log") + "/",
        "show_progress": False, "save_dataset": False, "save_dataloaders": False, "log_wandb": False,
        "k": FIN["k"], "shrink": FIN["shrink"],
    }
    config = Config(model="ItemKNN", dataset=DATASET, config_dict=cfg)
    init_seed(config["seed"], config["reproducibility"])
    now = {k: strv(v) for k, v in config.final_config_dict.items()}
    old = cu["config"]
    diff = sorted(k for k in set(now) | set(old) if k not in SKIP_KEYS and json.dumps(now.get(k), default=str)
                  != json.dumps(old.get(k), default=str))
    assert not diff, f"cấu hình RecBole khác lần chạy chọn k: {[(k, now.get(k), old.get(k)) for k in diff]}"
    log(f"  cấu hình RecBole trùng config_used.json ({len(now)} khóa, trừ {sorted(SKIP_KEYS)}) | checkpoint sha256 khớp"
        f" | dữ liệu {len(inputs)} file khớp | git lần chạy {cu['git']['commit'][:7]} sạch")

    if a.phase == "check":
        log("KIỂM CẤU HÌNH: ĐẠT")
        lf.close()
        sys.exit(0)
    t0 = time.time()
    dataset = create_dataset(config)
    train_data, valid_data, test_data = data_preparation(config, dataset)
    chk = (dataset.user_num - 1, dataset.item_num - 1, len(train_data._dataset), len(valid_data.dataset),
           len(test_data.dataset))
    assert chk == (67661, 27940, 460193, 67661, 67661), chk
    model = get_model("ItemKNN")(config, train_data._dataset).to(config["device"])
    ck = torch.load(ckp, map_location=config["device"])
    model.load_state_dict(ck["state_dict"])
    model.load_other_parameter(ck.get("other_parameter"))
    model.eval()
    log(f"  dữ liệu + mô hình: {chk} ({time.time() - t0:.0f}s)")
    uf, itf = config["USER_ID_FIELD"], config["ITEM_ID_FIELD"]
    u_tok, i_tok = dataset.field2token_id[uf], dataset.field2token_id[itf]
    dev = config["device"]
    u_map = torch.as_tensor(np.array([u_tok[str(u)] for u in range(C.N_USERS)]), device=dev)
    i_map = torch.as_tensor(np.array([i_tok[str(i)] for i in range(C.N_ITEMS)]), device=dev)

    @torch.no_grad()
    def score_batch(uids):                       # = run_recbole.group_mode.score_batch
        s = model.full_sort_predict(Interaction({uf: u_map[uids.to(dev)]}).to(dev))
        return s.view(len(uids), -1)[:, i_map]

    meta = {"git_clone": git, "script_sha256": sha256(me), "phase": a.phase, "recbole": recbole.__version__,
            "torch": torch.__version__, "numpy": np.__version__, "device": str(dev), "cfg_toml": FIN,
            "started": time.strftime("%Y-%m-%d %H:%M:%S"), "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md mục 10"}
    if a.phase == "val":
        log("\n2. Kiểm val chấm lại (bộ chấm nhóm):")
        vd.mkdir(exist_ok=True)
        ev = E.EvalContext("val", C.load_train())
        t = time.time()
        r = E.evaluate(score_batch, ev, log=lambda s: None, save_dir=vd, prefix="val_")
        o = rj["val"]["full"]
        mx = max(abs(r["full"][k] - o[k]) for k in o)
        assert np.array_equal(np.load(vd / "val_users.npy"), np.load(rd / "val_users.npy"))
        ndf = int((np.load(vd / "val_rank_full.npy") != np.load(rd / "val_rank_full.npy")).sum())
        ok = mx <= VAL_MAX_ABS and ndf <= VAL_MAX_FRAC_RANK * len(ev.split.users)
        chk_ = {"ndcg20_new": r["full"]["ndcg@20"], "ndcg20_old": o["ndcg@20"], "max_abs": mx, "n_rank_diff": ndf,
                "n_users": int(len(ev.split.users)), "pass": bool(ok), "k": FIN["k"]}
        log(f"  NDCG@20 val chấm lại {r['full']['ndcg@20']:.6f} / result.json {o['ndcg@20']:.6f} | lệch lớn nhất {mx:.2e} | "
            f"người có hạng khác {ndf:,} | {'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({time.time() - t:.0f}s)")
        write_json(vd / "result.json", {"truoc_mat_na": r, "check": chk_}, tag)
        meta["val_check"] = chk_
        rc_ = 0 if ok else 3
    else:
        vr = vd / "result.json"
        if not vr.exists() or not json.loads(vr.read_text(encoding="utf-8"))["check"]["pass"]:
            log("DỪNG: val chưa kiểm hoặc KHÔNG ĐẠT, không chấm test.")
            lf.close()
            sys.exit(3)
        log("\n2. Chấm test (bỏ train + item val), nhánh trước mặt nạ:")
        assert not sd.exists() or not any(sd.iterdir()), f"thư mục test dở dang, đổi tên trước khi chạy lại: {sd}"
        train = C.load_train()
        ev = E.EvalContext("test", train)
        log(f"  test: {len(ev.split.users):,} người; người có thân {len(ev.bodies):,}")
        masks = EC.masks_on_device(ev, device=E.DEVICE)
        rc = EC.relaxed_context(ev.train, ev.bodies)
        pctx = EC.PathContext(ev.train, ev.item_type)
        t = time.time()
        res = EC.evaluate_with_masks(score_batch, ev, rc, pctx, log=lambda s: None, save_dir=sd, tag="itemknn ",
                                     branches=("truoc_mat_na",), masks=masks)
        r = res["truoc_mat_na"]
        r["checkpoint"] = {"repo": REPO.as_posix(), "dir": FIN["run_dir"], "k": FIN["k"],
                           "checkpoint_sha256": FIN["checkpoint_sha256"]}
        log(f"  R@10 {r['full']['recall@10']:.4f} NDCG@10 {r['full']['ndcg@10']:.4f} R@20 {r['full']['recall@20']:.4f} "
            f"NDCG@20 {r['full']['ndcg@20']:.4f} CVR@10 {r['cvr']['cvr@10']:.4f} PC@10 {r['path_coverage']['pc@10']:.4f} "
            f"({time.time() - t:.0f}s)")
        write_json(sd / "result.json", res, tag)
        rc_ = 0
    meta.update(finished=time.strftime("%Y-%m-%d %H:%M:%S"), exit=rc_)
    write_json(out / f"meta_cham_{name}.json", meta, tag)
    log(f"\n-> ItemKNN {a.phase} xong, EXIT {rc_}")
    lf.close()
    sys.exit(rc_)


if __name__ == "__main__":
    main()
