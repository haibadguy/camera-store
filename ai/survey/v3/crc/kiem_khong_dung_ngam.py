"""kiem_khong_dung_ngam.py -- Kiểm LightGCN v3 KHÔNG dùng tri thức ngàm (thiết kế CRC 2.4, RT R1, QĐ 20) trước khi
chạy CRC bản cuối. Nếu LightGCN học cả từ M (ma trận tương thích) hay thuộc tính ngàm, thì che ngàm của tập H rồi
dùng nhúng để đoán sẽ rò nhãn: nhúng đã "biết" ống H lắp được thân nào.

Ví dụ: ống X ngàm EF bị che trong H. Nếu đồ thị học có cạnh (X, ngàm EF) thì cos(X, thân EF) cao vì cạnh đó, không phải
vì người dùng mua chung -> r(X) không còn là dự báo từ tương tác. Phải chắc đồ thị học CHỈ có cạnh người–sản phẩm train.

Kiểm (mỗi mục in ĐẠT / KHÔNG ĐẠT; thoát mã 1 nếu có mục không đạt):
  1. Lệnh huấn luyện của cả 5 seed là 05b_lightgcn_train.py, chỉ các cờ --l2 --seed --run-dir --max-epoch.
  2. Code huấn luyện: 05b_lightgcn_train.py, train_05.py không đổi (git) giữa mọi commit đã dùng để huấn luyện 5 seed
     và commit hiện tại; sha256 train_05.py ghi trong config.json (bản LF) khớp bản hiện tại.
  3. Quét mã nguồn 05b / train_05: mọi chỗ nhắc tới dữ liệu ngàm (KG, M, item_attributes, judge_lens, ctx, ...).
  4. Động: ghi mọi file được mở (sys.addaudithook) trong lúc DỰNG mô hình + chạy 2 bước tối ưu BPR đúng như train_05
     (CPU; mục 7 chạy GPU vì torch.sort ổn định trên CPU crash 07/11). Không được mở file nào trong ai/data/kg/.
  5. Ma trận kề có đúng 2 × số cặp train phần tử khác 0, chỉ nối người–sản phẩm (không cạnh sản phẩm–sản phẩm).
  6. best.pt của 5 seed chỉ có user_emb.weight [67.661 × 64] và item_emb.weight [27.940 × 64].
  7. Chỉ số chọn epoch (NDCG@20 val trước mặt nạ, train_05.val_ndcg20) chỉ gọi eval_05.full_rank(score, split, π):
     chạy lại full_rank cho seed 1 với EvalContext đã XÓA ctx / bodies (tri thức ngàm) -> phải chạy được và ra đúng
     NDCG@20 val của result.json (trong giới hạn lệch CPU/GPU của kế hoạch chấm test 4.1).
Chạy (từ thư mục camera-store-test):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/crc/kiem_khong_dung_ngam.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tainguyen as TN  # noqa: E402

import ast  # noqa: E402
import hashlib  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
import common_05 as C  # noqa: E402
import eval_05 as E  # noqa: E402
import train_05 as T  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
L05B = importlib.import_module("05b_lightgcn_train")
SRC = Path(r"E:\DATN\camera-store")
RUNS = {1: "results/v3/s1_20261106/lightgcn_l2-1e-03_s1", 2: "results/v3/s25_20261106/lightgcn_l2-1e-03_s2",
        3: "results/v3/s25_20261106/lightgcn_l2-1e-03_s3", 4: "results/v3/s25_20261106/lightgcn_l2-1e-03_s4",
        5: "results/v3/s25_20261106/lightgcn_l2-1e-03_s5"}
OUTD = ROOT / "results" / "v3" / "crc"
OUTD.mkdir(parents=True, exist_ok=True)
LOGP = OUTD / f"kiem_khong_dung_ngam_{time.strftime('%Y%m%d_%H%M%S')}.log"
assert not LOGP.exists()
LOG = open(LOGP, "w", encoding="utf-8")
res = []


def log(s=""):
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def check(name, cond, detail=""):
    res.append(bool(cond))
    log(f"[{'ĐẠT' if cond else 'KHÔNG ĐẠT'}] {name}" + (f" | {detail}" if detail else ""))


def git(*a, cwd=SRC):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)


def sha_lf(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


TN.setup(log, E, gpu=True)   # mục 4 chạy CPU (dựng + 2 bước BPR); mục 7 (full_rank) chạy GPU như lúc huấn luyện
log(f"kiem_khong_dung_ngam | clone git {E.git_state()} | repo gốc {git('rev-parse', 'HEAD').stdout.strip()[:10]}")
cfgs = {s: json.loads((SRC / d / "config.json").read_text(encoding="utf-8")) for s, d in RUNS.items()}
ress = {s: json.loads((SRC / d / "result.json").read_text(encoding="utf-8")) for s, d in RUNS.items()}

# 1. lệnh huấn luyện
ok, det = True, []
for s, c in cfgs.items():
    argvs = [c["argv"]] + [m["argv"] for m in c.get("max_epoch_changes", [])]
    for av in argvs:
        flags = sorted(x for x in av[1:] if x.startswith("--"))
        good = Path(av[0]).name == "05b_lightgcn_train.py" and set(flags) <= {"--l2", "--seed", "--run-dir", "--max-epoch"}
        ok &= good
        det.append(f"s{s}: {Path(av[0]).name} {flags}")
check("1. lệnh huấn luyện chỉ là 05b_lightgcn_train.py với --l2/--seed/--run-dir/--max-epoch", ok, "; ".join(det))

# 2. code huấn luyện không đổi giữa các commit đã dùng
commits = set()
for s in RUNS:
    commits.add(cfgs[s]["git"]["commit"])
    commits.add(ress[s]["git_at_finish"]["commit"])
    for m in cfgs[s].get("max_epoch_changes", []):
        commits.add(m["git"]["commit"])
head = git("rev-parse", "HEAD").stdout.strip()
files = ["ai/pipeline/05b_lightgcn_train.py", "ai/pipeline/train_05.py", "ai/pipeline/eval_05.py",
         "ai/pipeline/common_05.py"]
diffs = {c[:7]: git("diff", "--stat", c, head, "--", *files).stdout.strip() for c in sorted(commits)}
check("2a. 05b / train_05 / eval_05 / common_05 trùng (git diff rỗng) giữa mọi commit huấn luyện và HEAD repo gốc",
      all(v == "" for v in diffs.values()), f"commit {sorted(diffs)} -> HEAD {head[:7]}; lệch: "
      + str({k: v for k, v in diffs.items() if v}))
cur_t5 = sha_lf(ROOT / "ai/pipeline/train_05.py")
rec = []
for s, c in cfgs.items():
    for d in [c.get("code_sha256", {})] + [m.get("code_sha256", {}) for m in c.get("max_epoch_changes", [])]:
        if "train_05.py" in d:
            rec.append((s, d["train_05.py"]))
check("2b. sha256 train_05.py ghi trong config.json (mọi lần có ghi) = bản LF hiện tại",
      rec and all(v == cur_t5 for _, v in rec), f"{len(rec)} bản ghi, seed {sorted({s for s, _ in rec})}")
clone_same = all(sha_lf(ROOT / f) == sha_lf(SRC / f) for f in files)
check("2c. 4 file code ở clone trùng repo gốc (bản LF)", clone_same)

# 3. quét mã nguồn
WORDS = ("KG", "kg_", "M1_EDGE", "ITEM_ATTR", "UNKNOWN", "BODY_INDEX", "LENS_INDEX", "judge_lens", "cvr_context",
         "ctx", "mount", "ngam", "bodies", "certain_violation", "item_type", "load_item_type")
for f in ("ai/pipeline/05b_lightgcn_train.py", "ai/pipeline/train_05.py"):
    src = (ROOT / f).read_text(encoding="utf-8")
    tree = ast.parse(src)
    names = sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} |
                   {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)})
    hits = [w for w in names if any(k.lower() in w.lower() for k in WORDS)]
    lines = [f"{i + 1}: {ln.strip()[:110]}" for i, ln in enumerate(src.splitlines())
             if any(k in ln for k in ("EvalContext", "monitor", "final_evals", "ctx", "KG", "judge"))]
    log(f"3. {f}: tên nhắc tới dữ liệu ngàm trong mã: {hits or 'không có'}")
    for ln in lines:
        log(f"     {ln}")
log("   Đọc mã: train_05 dựng EvalContext('val') (có nạp ctx ngàm) CHỈ để chấm val; với LightGCN, 05b gọi T.run(...)"
    " không có monitor / final_evals, và val_ndcg20 chỉ gọi E.full_rank(score, split, π) (mục 7 kiểm động).")
check("3. 05b_lightgcn_train.py không nhắc tới dữ liệu ngàm nào",
      not [w for w in {n.id for n in ast.walk(ast.parse((ROOT / 'ai/pipeline/05b_lightgcn_train.py').read_text(encoding='utf-8')))
                       if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(ast.parse((ROOT / 'ai/pipeline/05b_lightgcn_train.py').read_text(encoding='utf-8')))
                                                      if isinstance(n, ast.Attribute)}
           if any(k.lower() in w.lower() for k in WORDS)])

# 4. động: file được mở khi dựng mô hình + 2 bước tối ưu
train = C.load_train()
opened = []
REC = {"on": False}


def hook(ev, a):
    if (REC["on"] and ev == "open" and a and isinstance(a[0], (str, bytes, os.PathLike))
            and threading.current_thread() is threading.main_thread()):      # bỏ luồng canh chuỗi v3
        opened.append(str(a[0]))


sys.addaudithook(hook)
REC["on"] = True
cfg = cfgs[1]["cfg"]
torch.manual_seed(1)
rng = np.random.default_rng(1)
pu, pi_ = T.train_pairs(train)
sampler = T.NegSampler(pu, pi_, C.N_ITEMS)
adj = L05B.build_norm_adj(train, C.N_USERS, C.N_ITEMS)
model = L05B.LightGCN(C.N_USERS, C.N_ITEMS, cfg["dim"], cfg["n_layers"], adj, cfg["l2"])
opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
neg = torch.as_tensor(sampler.sample(pu, rng))
perm = torch.as_tensor(rng.permutation(len(pu)))
pu_t, pi_t = torch.as_tensor(pu), torch.as_tensor(pi_)
for s in range(0, 2 * cfg["batch"], cfg["batch"]):
    idx = perm[s:s + cfg["batch"]]
    opt.zero_grad(set_to_none=True)
    loss = model.loss(pu_t[idx], pi_t[idx], neg[idx])
    loss.backward()
    opt.step()
REC["on"] = False
kg_dir = str((ROOT / "ai" / "data" / "kg").resolve()).lower()
bad = [p for p in opened if str(Path(p).resolve()).lower().startswith(kg_dir)]
data_opened = sorted({p for p in opened if "ai" in p and "data" in p})
check("4. dựng mô hình + 2 bước BPR (CPU): không mở file nào trong ai/data/kg/", not bad,
      f"{len(opened)} lần mở file; file dữ liệu: {data_opened or 'không'}; file kg: {bad or 'không'}; loss {float(loss):.4f}")

# 5. ma trận kề
A = adj.coalesce()
r_, c_ = A.indices()
n_pairs = len(pu)
uu = (r_ < C.N_USERS) & (c_ < C.N_USERS)
ii = (r_ >= C.N_USERS) & (c_ >= C.N_USERS)
check("5. ma trận kề: nnz = 2 × số cặp train, không có cạnh người–người hay sản phẩm–sản phẩm",
      A._nnz() == 2 * n_pairs and not bool(uu.any()) and not bool(ii.any()), f"nnz {A._nnz():,}; cặp train {n_pairs:,}")

# 6. best.pt
ok, det = True, []
for s, d in RUNS.items():
    ck = torch.load(SRC / d / "best.pt", map_location="cpu", weights_only=False)
    shp = {k: tuple(v.shape) for k, v in ck["model"].items()}
    ok &= shp == {"user_emb.weight": (C.N_USERS, 64), "item_emb.weight": (C.N_ITEMS, 64)}
    det.append(f"s{s} {shp}")
check("6. best.pt 5 seed chỉ có user_emb [67.661 × 64], item_emb [27.940 × 64]", ok, "; ".join(det[:1]) + " ...")

# 7. chỉ số chọn epoch không dùng ctx: full_rank với EvalContext đã xóa ctx / bodies
ev = E.EvalContext("val", train)
ev.ctx, ev.bodies, ev.adapter, ev.scn_lab = None, None, None, None
ck = torch.load(SRC / RUNS[1] / "best.pt", map_location=E.DEVICE, weights_only=False)
adj_g = L05B.build_norm_adj(train, C.N_USERS, C.N_ITEMS).to(E.DEVICE)
model = L05B.LightGCN(C.N_USERS, C.N_ITEMS, cfg["dim"], cfg["n_layers"], adj_g, cfg["l2"]).to(E.DEVICE)
model.load_state_dict(ck["model"])
model.eval()
t0 = time.time()
fr = E.full_rank(model.score_fn(), ev.split, ev.pi)
nd = float(np.where(fr["rank"] <= 20, 1.0 / np.log2(fr["rank"] + 1.0), 0.0).mean())
old = ress[1]["val"]["full"]["ndcg@20"]
check("7. NDCG@20 val (chỉ số chọn epoch) tính được khi đã xóa ctx / bodies, khớp result.json seed 1 (≤ 1e-4)",
      abs(nd - old) <= 1e-4, f"{nd:.6f} so với {old:.6f}, lệch {abs(nd - old):.2e} ({time.time() - t0:.0f}s)")

TN.mem(log, "cuối")
ok = all(res)
log(f"\nTỔNG: {sum(res)}/{len(res)} ĐẠT -> {'LightGCN v3 KHÔNG dùng tri thức ngàm' if ok else 'CÓ MỤC KHÔNG ĐẠT'}")
LOG.close()
sys.exit(0 if ok else 1)
