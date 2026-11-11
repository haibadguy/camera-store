"""
baseline_v3.py -- Tìm và kiểm (không nạp mô hình) 5 lần chạy seed của một baseline Kaggle theo cấu hình đã chốt
(12/11/2026; kế hoạch chấm test E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 11). Dùng chung cho
cham_test_recbole_v3.py (KGIN, SimGCL, BPR RecBole; venv RecBole) và cham_test_nhom_v3.py (BPR-MF, UltraGCN; ai/.venv).
Chỉ dùng thư viện chuẩn (chạy được ở cả hai venv).

Nguồn (chỉ ĐỌC):
  - cấu hình chốt: E:\\DATN\\camera-store-kaggle\\ai\\config\\v3_final_<mô hình>.toml (do kaggle/chot_kgin.py /
    chot_baseline.py sinh, phải đã commit, không sửa dở);
  - lần chạy: output Kaggle đã tải về E:\\DATN\\kaggle_pkg\\ket_qua\\**\\results\\<tên>_s<seed> (seed 1 = seed1_run trong
    toml; seed 2–5 = cùng tên, đổi hậu tố seed). Mỗi seed đúng 1 thư mục (nhiều bản sao thì result.json phải trùng sha256).

Ví dụ: v3_final_kgin.toml có seed1_run = "results/kaggle/thu2_s1_nam/kgin_hops1_s1" -> seed 1 ở
ket_qua/thu2_s1_nam/results/kgin_hops1_s1; seed 2 tìm thư mục tên kgin_hops1_s2 (thấy ở ket_qua/s25_nam/results).
Thiếu seed nào -> CHỜ (mã 5), không phải lỗi.
"""
import hashlib
import json
import subprocess
import tomllib
from pathlib import Path

KQ = Path(r"E:\DATN\kaggle_pkg\ket_qua")
KREPO = Path(r"E:\DATN\camera-store-kaggle")
SEEDS = (1, 2, 3, 4, 5)
EXIT_CHO = 5
# kind: recbole (run_recbole.py --group-eval, RecBole / RecBole-GNN) hoặc nhom (train_05, code nhóm)
BASELINES = {
    "kgin": {"ten": "KGIN (RecBole)", "kind": "recbole", "model": "KGIN", "toml": "v3_final_kgin.toml", "sec": "kgin"},
    "simgcl": {"ten": "SimGCL (RecBole-GNN)", "kind": "recbole", "model": "SimGCL", "toml": "v3_final_simgcl.toml",
               "sec": "simgcl", "gnn": True},
    "recbole_bpr": {"ten": "BPR (RecBole, đối chiếu)", "kind": "recbole", "model": "BPR",
                    "toml": "v3_final_recbole_bpr.toml", "sec": "recbole_bpr"},
    "bprmf": {"ten": "BPR-MF (code nhóm)", "kind": "nhom", "model": "BPR-MF", "toml": "v3_final_bprmf.toml",
              "sec": "bprmf"},
    "ultragcn": {"ten": "UltraGCN (code nhóm)", "kind": "nhom", "model": "UltraGCN", "toml": "v3_final_ultragcn.toml",
                 "sec": "ultragcn"},
}


class Cho(Exception):
    """Chưa đủ dữ liệu để chấm (thiếu toml chốt hoặc thiếu seed) -> mã 5, không phải lỗi."""


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_lf(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)


def read_toml(key):
    """Khối cấu hình chốt + commit của file toml trong repo Kaggle (phải đã commit, không sửa dở)."""
    spec = BASELINES[key]
    rel = f"ai/config/{spec['toml']}"
    p = KREPO / rel
    if not p.exists():
        raise Cho(f"{spec['ten']}: chưa có cấu hình chốt {p} (chạy kaggle/chot_baseline.py --write rồi commit)")
    assert git(KREPO, "ls-files", "--error-unmatch", rel).returncode == 0, f"{rel} chưa commit ở {KREPO}"
    assert git(KREPO, "diff", "--quiet", "HEAD", "--", rel).returncode == 0, f"{rel} đang sửa dở ở {KREPO}"
    fin = tomllib.loads(p.read_text(encoding="utf-8"))[spec["sec"]]
    commit = git(KREPO, "log", "-1", "--format=%H", "--", rel).stdout.strip()
    return fin, {"file": rel, "commit": commit, "sha256": sha256(p)}


def _seed1_rel(fin):
    s1 = fin["seed1_run"].replace("\\", "/")
    if s1.startswith("results/kaggle/"):
        s1 = s1[len("results/kaggle/"):]
    lab, run = s1.split("/")
    assert run.endswith("_s1"), s1
    return lab, run


def find_runs(key):
    """{seed: thư mục} cho 5 seed; thiếu -> Cho. Trả thêm ghi chú bản sao."""
    fin, tinfo = read_toml(key)
    lab, run1 = _seed1_rel(fin)
    stem = run1[:-len("_s1")]
    cands = {s: sorted(p for p in KQ.rglob(f"{stem}_s{s}") if p.is_dir() and p.parent.name == "results"
                       and (p / "result.json").exists()) for s in SEEDS}
    s1 = [p for p in cands[1] if p.parent.parent.name == lab or p.parent.parent.name.endswith(lab)]
    assert s1, f"không thấy seed 1 {lab}/{run1} trong {KQ}"
    cands[1] = s1
    if "seed1_result_sha256" in fin:
        assert sha256(s1[0] / "result.json") == fin["seed1_result_sha256"], "result.json seed 1 khác toml"
    missing = [s for s in SEEDS if not cands[s]]
    if missing:
        raise Cho(f"{BASELINES[key]['ten']}: chưa có seed {missing} (tên {stem}_s<seed> trong {KQ})")
    runs, notes = {}, []
    for s in SEEDS:
        hs = {sha256(p / "result.json") for p in cands[s]}
        assert len(hs) == 1, f"seed {s}: {len(cands[s])} bản sao khác nhau: {cands[s]}"
        runs[s] = cands[s][0]
        if len(cands[s]) > 1:
            notes.append(f"seed {s}: {len(cands[s])} bản sao trùng sha256, dùng {cands[s][0]}")
    return fin, tinfo, runs, notes


def set_args(argv):
    out, i = [], 0
    while i < len(argv):
        if argv[i] == "--set":
            out.append(argv[i + 1])
            i += 2
        else:
            i += 1
    return sorted(out)


def argv_get(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def check_meta(key, runs, fin, log=print):
    """Kiểm không nạp mô hình. recbole: model/seed, --set giống seed 1, run_recbole.py ở commit huấn luyện trùng bản
    hiện tại của repo Kaggle, có 2 sửa khi chấm (bộ nhớ đệm; KGIN không bỏ cạnh khi chấm), kiem_cham_lai ĐẠT, dữ liệu
    trùng nhau, --set của seed 1 = seed1_set của toml. nhom: cfg giống seed 1 trừ seed, cfg seed 1 = seed1_cfg của toml
    (dữ liệu / code so với clone: cham_test_nhom_v3.py). Mọi seed: git sạch, dừng sớm (không chạm trần)."""
    spec = BASELINES[key]
    info = {}
    base = None
    for s, d in runs.items():
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert r["stopped_early"] and not r["chua_chac_hoi_tu"], f"seed {s} chạm trần / chưa chắc hội tụ: {d}"
        nd = r["val"]["full"]["ndcg@20"]
        if spec["kind"] == "recbole":
            c = json.loads((d / "config_used.json").read_text(encoding="utf-8"))
            assert (c["model"], c["seed"]) == (spec["model"], s), (c["model"], c["seed"], d)
            assert not c["git"]["dirty"] and not r["git_at_finish"]["dirty"], f"git bẩn: {d}"
            blob = git(KREPO, "rev-parse", f"{c['git']['commit']}:ai/recbole/run_recbole.py").stdout.strip()
            now = git(KREPO, "rev-parse", "HEAD:ai/recbole/run_recbole.py").stdout.strip()
            assert blob and blob == now, f"run_recbole.py lúc huấn luyện ({c['git']['commit'][:7]}) khác bản hiện tại: {d}"
            pt = " ".join(c.get("patches", []))
            assert "load_other_parameter" in pt and (spec["model"] != "KGIN" or "edge_sampling" in pt), \
                f"thiếu sửa khi chấm: {c.get('patches')} ({d})"
            kc = r.get("kiem_cham_lai")
            assert kc is not None and kc["dat"], f"kiem_cham_lai không ĐẠT / không có: {d}"
            ck = sorted((d / "ckpt").glob("*.pth"))
            assert len(ck) == 1, f"cần đúng 1 checkpoint: {d / 'ckpt'}"
            sig = {"set": set_args(c["argv"]), "epochs": argv_get(c["argv"], "--epochs"),
                   "gnn": c.get("recbole_gnn_commit"), "inputs": c["inputs_sha256"], "recbole": c["recbole"]}
            if s == 1 and "seed1_set" in fin:
                assert sig["set"] == sorted(fin["seed1_set"]), f"--set seed 1 khác seed1_set của toml: {sig['set']}"
            extra = (f"set {sig['set']} | commit {c['git']['commit'][:7]} | ckpt {ck[0].name} | RecBole {c['recbole']} "
                     f"torch {c['torch']} | {c.get('gpu')}")
        else:
            c = json.loads((d / "config.json").read_text(encoding="utf-8"))
            assert c["cfg"]["seed"] == s and c["model"] == spec["model"], (c["model"], c["cfg"]["seed"], d)
            assert not c["git"]["dirty"] and not r["git_at_finish"]["dirty"], f"git bẩn: {d}"
            ck = torch_free_best(d)
            sig = {"cfg": {k: v for k, v in c["cfg"].items() if k != "seed"}, "code": c["code_sha256"]}
            if s == 1 and "seed1_cfg" in fin:
                assert c["cfg"] == json.loads(fin["seed1_cfg"]), f"cfg seed 1 khác seed1_cfg của toml: {d}"
            extra = f"commit {c['git']['commit'][:7]} | best.pt {ck} | torch {c['torch']} | {c.get('device')}"
        if base is None:
            base = sig
        assert sig == base, f"seed {s} khác seed 1 ngoài seed: {d}"
        info[s] = {"dir": str(d), "best_epoch": r["best_epoch"], "epochs_run": r["epochs_run"], "val_ndcg20": nd}
        log(f"  seed {s}: {d.relative_to(KQ)} | best epoch {r['best_epoch']} / chạy {r['epochs_run']} dừng sớm | "
            f"NDCG@20 val {nd:.6f} | {extra}")
    return info, base


def torch_free_best(d):
    p = d / "best.pt"
    assert p.exists(), f"không có best.pt: {d}"
    return sha256(p)[:12]
