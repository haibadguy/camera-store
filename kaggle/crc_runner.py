# %% [markdown]
# # camera-store v3 — CRC bản cuối (LightGCN v3, 5 seed) trên Kaggle, CPU
#
# Notebook này được sinh từ `kaggle/crc_runner.py` (định dạng `# %%`) bởi `kaggle/build_crc_package.py`.
# Kế hoạch: `E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md` mục 8.5. Lý do chạy ở đây: trên laptop, tiến trình CRC
# chết (access violation) ngẫu nhiên ở các bước numpy / torch CPU, kể cả khi 1 luồng, không luồng phụ (lan4).
#
# Quy tắc (như `v3_runner.py`):
# 1. Code: git bundle trong dataset `camera-store-v3-crc`, **checkout đúng commit** `EXPECT_COMMIT`; lệch thì dừng.
# 2. Dữ liệu: `ai/data/...` lấy từ dataset `camera-store-v3-data` (đã có), nhúng + log tham chiếu lấy từ
#    `camera-store-v3-crc`; **kiểm sha256 từng file** với `manifest_crc.json`; lệch thì dừng.
# 3. Môi trường: venv **Python 3.12.10** bằng uv, torch / numpy / scipy đúng `kaggle/requirements-kaggle.txt`, gói
#    phụ thuộc ghim theo `ai/requirements-lock.txt`. **CPU, không GPU.**
# 4. Cấu hình giống lan3 ở laptop: torch 2 luồng (`tainguyen`), BLAS để mặc định, mỗi seed một tiến trình
#    (`run_crc_v3.py --seed-only`); tiến trình chết (mã âm) thì chạy lại seed đó, tối đa 3 lần.
#    Khác lan3: không có chuỗi v3 nên không có luồng canh chuỗi (`TN_NO_CHAIN=1`); không đo RAM (`TN_NO_CTYPES=1`).
# 5. Kiểm tất định (`so_tat_dinh_crc.py`): seed 1 so lan2 / lan1; seed 1, 2 so lan3, bỏ phần độ dao động (lan1–3
#    chạy trước quy tắc bỏ lần rút rỗng). Chấp nhận lệch <= 1 bước float32 ở cos_dist (quyết định nhóm 08/11); lệch
#    khác thì báo độ lệch, KHÔNG tự chấp nhận. Bước gộp vẫn chạy để có số, nhưng số chỉ dùng khi nhóm đã xem kết quả kiểm.
# 6. Log tên mới, không ghi đè; mọi đầu ra ở `/kaggle/working/out/<RUN_LABEL>/` kèm sha256.

# %%
# ===== CẤU HÌNH CỦA PHIÊN BẢN NÀY =====
EXPECT_COMMIT = "__COMMIT__"          # build_crc_package.py điền
RUN_LABEL = "crc_v3_kaggle2"      # lần 2 (08/11): quy tắc bỏ lần rút rỗng ở độ dao động
OUT_REL = "results/v3/crc/run_crc_v3_final_kaggle2"
REF_LAN3 = "results/v3/crc/run_crc_v3_final_lan3"
EMB_DIR = "results/v3/test_lightgcn_20261107_lan1"
SEEDS = [1, 2, 3, 4, 5]
MAX_RETRY = 3
UV_VERSION = "0.13.5"
PY_VERSION = "3.12.10"

# %%
import hashlib, json, os, platform, shutil, subprocess, sys, time, zipfile
from pathlib import Path

T_START = time.time()
INP = Path("/kaggle/input")
WORK = Path("/kaggle/working")
REPO = Path("/tmp/camera-store")            # repo ở /tmp: output chỉ gồm kết quả, không chép cả dữ liệu
OUT = WORK / "out" / RUN_LABEL
LOGS = OUT / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
UNZ = Path("/tmp/unz")


def stamp():
    return time.strftime("%Y%m%d_%H%M%S")


def sh(cmd, **kw):
    print("$", cmd if isinstance(cmd, str) else " ".join(map(str, cmd)), flush=True)
    r = subprocess.run(cmd, shell=isinstance(cmd, str), text=True, capture_output=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:], sep="\n")
        raise RuntimeError(f"lệnh lỗi (mã {r.returncode})")
    return r.stdout


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# Tải lên dạng zip: thường Kaggle tự giải nén; nếu input vẫn là .zip thì giải nén ra /tmp/unz.
for z in sorted(INP.rglob("*.zip")):
    zipfile.ZipFile(z).extractall(UNZ / z.stem)
    print("giải nén", z)


def find_input(name):
    c = [p for p in INP.rglob(name)] + ([p for p in UNZ.rglob(name)] if UNZ.exists() else [])
    assert len(c) == 1, f"không tìm thấy đúng một {name} trong {INP}: {c}"
    return c[0]

# %%
# ===== Môi trường máy =====
env = {"python_kaggle": platform.python_version(), "time_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
       "run_label": RUN_LABEL, "cpu_count": os.cpu_count()}
try:
    env["cpu_model"] = sorted({ln.split(":", 1)[1].strip() for ln in open("/proc/cpuinfo") if ln.startswith("model name")})
    env["mem_total_kb"] = next(ln.split()[1] for ln in open("/proc/meminfo") if ln.startswith("MemTotal"))
    env["cpu_flags_avx512f"] = any("avx512f" in ln for ln in open("/proc/cpuinfo") if ln.startswith("flags"))
except Exception as e:
    env["cpu_info_error"] = str(e)
try:
    env["nvidia_smi"] = sh("nvidia-smi --query-gpu=name --format=csv,noheader")
except Exception:
    env["nvidia_smi"] = "không có GPU"
print(json.dumps(env, indent=2, ensure_ascii=False))
assert env["nvidia_smi"] == "không có GPU", "notebook này chạy CPU: tắt GPU (Settings → Accelerator: None)"

# %%
# ===== Code: clone git bundle, checkout đúng commit =====
bundle = find_input("camera-store.bundle")
if REPO.exists():
    shutil.rmtree(REPO)
sh(["git", "clone", "--quiet", str(bundle), str(REPO)])
sh(["git", "-C", str(REPO), "checkout", "--quiet", EXPECT_COMMIT])
head = sh(["git", "-C", str(REPO), "rev-parse", "HEAD"]).strip()
assert head == EXPECT_COMMIT, f"commit {head} khác {EXPECT_COMMIT}"
env["commit"] = head
env["bundle_sha256"] = sha256(bundle)
print("commit", head)

# %%
# ===== Thư viện: venv Python 3.12.10 bằng uv (như v3_runner.py, môi trường "nhom"), CPU =====
t_env = time.time()
os.environ["UV_CACHE_DIR"] = "/tmp/uv_cache"
os.environ["UV_PYTHON_INSTALL_DIR"] = "/tmp/uv_python"
sh([sys.executable, "-m", "pip", "install", "-q", f"uv=={UV_VERSION}"])
UV = [sys.executable, "-m", "uv"]
env["uv"] = sh(UV + ["--version"]).strip()
sh(UV + ["python", "install", PY_VERSION])
TORCH_INDEX = "https://download.pytorch.org/whl/cu126"   # như dòng --extra-index-url trong file lock (cùng bản torch)


def pins_text(text):
    out = {}
    for ln in text.splitlines():
        ln = ln.split("#")[0].strip()
        if "==" in ln and not ln.startswith("-"):
            k, v = ln.split("==", 1)
            out[k.strip().lower().replace("_", "-").replace(".", "-")] = v.strip()
    return out


def pins(path):
    return pins_text(Path(path).read_text(encoding="utf-8"))


def clean_req(path):
    out = Path(f"/tmp/req_{Path(path).name}")
    out.write_text("".join(f"{k}=={v}\n" for k, v in pins(path).items()), encoding="utf-8")
    return str(out)


lock = REPO / "ai" / "requirements-lock.txt"
req = REPO / "kaggle" / "requirements-kaggle.txt"
VENV = Path("/tmp/env_nhom")
sh(UV + ["venv", "--quiet", "--python", PY_VERSION, "--python-preference", "only-managed", str(VENV)])
PY = str(VENV / "bin" / "python")
sh(UV + ["pip", "install", "--quiet", "--python", PY, "--extra-index-url", TORCH_INDEX, "--index-strategy",
         "unsafe-best-match", "-r", clean_req(req), "-c", clean_req(lock)])
freeze = sh(UV + ["pip", "freeze", "--python", PY])
(LOGS / f"pip_freeze_{RUN_LABEL}_{stamp()}.txt").write_text(freeze, encoding="utf-8")
got, want, lk = pins_text(freeze), pins(req), pins(lock)
bad = {k: (v, got.get(k)) for k, v in want.items() if got.get(k) != v}
bad.update({k: (lk[k], v) for k, v in got.items() if k in lk and lk[k] != v})
assert not bad, f"phiên bản lệch (cần, có): {bad}"
chk = json.loads(sh([PY, "-c", "import json, platform, torch, numpy, scipy; print(json.dumps({'python': "
                     "platform.python_version(), 'torch': torch.__version__, 'numpy': numpy.__version__, 'scipy': "
                     "scipy.__version__, 'torch_config': torch.__config__.show()}))"]).strip().splitlines()[-1])
assert chk["python"] == PY_VERSION, chk
chk["not_in_lock"] = sorted(f"{k}=={v}" for k, v in got.items() if k not in lk)
chk["numpy_config"] = sh([PY, "-c", "import numpy; numpy.show_config()"])[-4000:]
env["env_nhom"] = chk
env["env_setup_minutes"] = round((time.time() - t_env) / 60, 1)
print(json.dumps({k: v for k, v in chk.items() if k not in ("torch_config", "numpy_config")}, indent=2))

# %%
# ===== Dữ liệu + nhúng + log tham chiếu: chép vào repo, kiểm sha256 =====
man_p = find_input("manifest_crc.json")
man = json.loads(man_p.read_text(encoding="utf-8"))
CRC_ROOT = man_p.parent
DATA_ROOT = find_input("manifest_sha256.json").parent       # dataset camera-store-v3-data
bad = []
for root, files in ((DATA_ROOT, man["data_files"]), (CRC_ROOT, man["files"])):
    for rel, h in files.items():
        dst = REPO / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / rel, dst)
        if sha256(dst) != h:
            bad.append(rel)
assert not bad, f"sha256 lệch: {bad}"
env["files_checked"] = len(man["data_files"]) + len(man["files"])
env["manifest_crc_sha256"] = sha256(man_p)
assert man["commit"] == EXPECT_COMMIT, f"gói được tạo từ commit {man['commit']}"
# File text trong ai/data/kg/ được git theo dõi: bản trong gói là CRLF (máy nhóm), checkout Linux là LF -> nếu chỉ khác
# CRLF thì assume-unchanged (như v3_runner.py); khác nội dung thật -> dừng.
crlf_only, changed = [], []
for ln in sh(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=no"]).splitlines():
    rel = ln[3:]
    blob = sh(["git", "-C", str(REPO), "rev-parse", f"HEAD:{rel}"]).strip()
    b = (REPO / rel).read_bytes().replace(b"\r\n", b"\n")
    (crlf_only if hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == blob else changed).append(rel)
assert not changed, f"file được git theo dõi khác commit (không chỉ do CRLF): {changed}"
if crlf_only:
    sh(["git", "-C", str(REPO), "update-index", "--assume-unchanged", *crlf_only])
assert not sh(["git", "-C", str(REPO), "status", "--porcelain", "--untracked-files=no"]).strip(), "git chưa sạch"
env["git_files_crlf_only"] = crlf_only
print(f"Đã kiểm {env['files_checked']} file: sha256 khớp; {len(crlf_only)} file chỉ khác CRLF; git sạch")

# %%
# ===== Chạy: mỗi seed một tiến trình, chết (mã âm) thì chạy lại tối đa MAX_RETRY lần; rồi kiểm tất định, gộp =====
run_env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8", TN_NO_CTYPES="1", TN_NO_CHAIN="1")
for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS", "TN_THREADS",
          "TN_NO_THREAD"):
    run_env.pop(k, None)                                  # như lan3: BLAS mặc định, torch 2 luồng (tainguyen)
steps = []


def step(name, argv):
    """Chạy một bước; mã âm (tiến trình chết do tín hiệu) -> chạy lại, tối đa MAX_RETRY lần; mã dương -> dừng."""
    tries = []
    for n in range(MAX_RETRY + 1):
        lp = LOGS / f"{name.replace(' ', '_')}_lan{n}_{stamp()}.log"
        t0 = time.time()
        with open(lp, "w", encoding="utf-8") as f:
            f.write("$ " + " ".join(argv) + "\n")
            f.flush()
            rc = subprocess.run(argv, cwd=REPO, stdout=f, stderr=subprocess.STDOUT, text=True, env=run_env).returncode
        tries.append({"lan": n, "rc": rc, "giay": round(time.time() - t0, 1), "log": lp.name})
        print(f"{name}: lần {n} -> mã {rc} ({tries[-1]['giay']} s)", flush=True)
        if rc >= 0:
            break
    steps.append({"name": name, "rc": rc, "so_lan_chay_lai": len(tries) - 1, "tries": tries})
    return rc


stop = None
for s in SEEDS:
    rc = step(f"CRC seed {s}", [PY, "-B", "ai/survey/v3/crc/run_crc_v3.py", "--emb-dir", EMB_DIR, "--label", "final",
                                "--seed-only", str(s), "--out-dir", OUT_REL])
    if rc != 0:
        stop = f"seed {s} mã {rc}"
        break
rc_td = rc_gop = None
if stop is None:
    rc_td = step("kiem tat dinh", [PY, "-B", "ai/survey/v3/crc/so_tat_dinh_crc.py", "--out-dir", OUT_REL,
                                   "--ref-dir", REF_LAN3, "--bo-khoa", "variability"])
    # gộp chạy cả khi kiểm tất định KHÔNG ĐẠT (để có số); số chỉ dùng sau khi nhóm xem kết quả kiểm (quy tắc 5)
    rc_gop = step("gop 5 seed", [PY, "-B", "ai/survey/v3/crc/gop_crc_v3.py", "--out-dir", OUT_REL, "--seeds",
                                 *map(str, SEEDS)])
env["minutes_total"] = round((time.time() - T_START) / 60, 1)

# %%
# ===== Gom kết quả (luôn chạy) =====
if (REPO / OUT_REL).exists():
    shutil.copytree(REPO / OUT_REL, OUT / "results" / OUT_REL, dirs_exist_ok=True)
verdict = {"dung_o": stop, "kiem_tat_dinh_rc": rc_td, "kiem_tat_dinh": None if rc_td is None else
           ("ĐẠT" if rc_td == 0 else "KHÔNG ĐẠT"), "gop_rc": rc_gop,
           "so_lan_chay_lai": {x["name"]: x["so_lan_chay_lai"] for x in steps}}
summary = {"env": env, "steps": steps, "verdict": verdict,
           "outputs_sha256": {str(p.relative_to(OUT)): sha256(p) for p in sorted(OUT.rglob("*"))
                              if p.is_file() and p.name != "summary.json"}}
(OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(verdict, indent=2, ensure_ascii=False))
for p in sorted((REPO / OUT_REL).glob("tat_dinh_s1_*.log")):
    print(p.read_text(encoding="utf-8"))
