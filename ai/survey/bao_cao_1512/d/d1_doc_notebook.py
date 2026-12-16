# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): đọc notebook camera-store-pipeline và log Kaggle, chỉ đọc.

Việc:
  1. Liệt kê ô của ba bản: repo v11 (.ipynb, không output), Kaggle version 10 và
     version 12 (.ipynb có output do Nam tải về _tai_lieu/notebook/).
  2. Ghi stdout từng ô ra file văn bản để tra số (ô đánh số từ 1).
  3. Đổi log Kaggle (kmain_out_v10, kmain_out_v11) thành văn bản stdout.
  4. So mã nguồn ô: Kaggle version 12 với repo v11; Kaggle version 10 với repo v10.py.
  5. So output: Kaggle version 12 với log kmain_out_v11; version 10 với kmain_out_v10.

Chạy: ai\.venv\Scripts\python.exe -X utf8 d1_doc_notebook.py <thư mục log ra> <nhãn>
"""
import hashlib
import json
import re
import sys
from pathlib import Path

NB_DIR = Path(r"E:\DATN\baocao\do_an\_tai_lieu\notebook")
REPO = Path(__file__).resolve().parents[4] / "kaggle" / "pipeline_v4"
KPKG = Path(r"E:\DATN\kaggle_pkg\pipeline_v4")

out_dir = Path(sys.argv[1])
nhan = sys.argv[2]
out_dir.mkdir(parents=True, exist_ok=True)
LOG = open(out_dir / f"d1_doc_notebook_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def src(c):
    s = c.get("source", "")
    return "".join(s) if isinstance(s, list) else s


def out_text(c):
    parts = []
    for o in c.get("outputs", []):
        if o.get("output_type") == "stream":
            t = o.get("text", "")
            parts.append("".join(t) if isinstance(t, list) else t)
        elif o.get("output_type") in ("execute_result", "display_data"):
            d = o.get("data", {})
            t = d.get("text/plain", "")
            parts.append("".join(t) if isinstance(t, list) else t)
        elif o.get("output_type") == "error":
            parts.append("LỖI: " + o.get("ename", "") + " " + o.get("evalue", ""))
    return "".join(parts)


def tieu_de(c):
    for line in src(c).splitlines():
        line = line.strip()
        if line.startswith("#"):
            return line.lstrip("#").strip()[:110]
    return src(c).strip().splitlines()[0][:110] if src(c).strip() else ""


def log_stdout(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return "".join(d["data"] for d in data if d.get("stream_name") == "stdout")


def norm(t):
    # bỏ số giây, phút, thời điểm để so nội dung
    t = re.sub(r"\d+[.,]\d+\s*(s|giây|phút|ms)\b", "<T>", t)
    t = re.sub(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[^\s\"]*", "<NGAY>", t)
    return t


nbs = {}
for ten, path in [
    ("repo_v11", REPO / "camera_store_pipeline_v11.ipynb"),
    ("kaggle_v10", NB_DIR / "camera-store-pipeline version 10.ipynb"),
    ("kaggle_v12", NB_DIR / "camera-store-pipeline version 12.ipynb"),
]:
    nb = json.loads(path.read_text(encoding="utf-8"))
    nbs[ten] = nb
    p(f"== {ten}: {path}")
    p(f"   sha256 {sha(path)}; {len(nb['cells'])} ô, "
      f"{sum(c['cell_type'] == 'code' for c in nb['cells'])} ô code")
    pm = nb.get("metadata", {}).get("papermill", {})
    if pm:
        p(f"   papermill start {pm.get('start_time')} end {pm.get('end_time')} duration {pm.get('duration')}")

# 1-2. Danh sách ô và stdout từng ô
for ten, nb in nbs.items():
    p(f"\n==== Danh sách ô: {ten}")
    dump = open(out_dir / f"d1_o_{ten}_{nhan}.txt", "w", encoding="utf-8")
    for i, c in enumerate(nb["cells"], 1):
        t = out_text(c) if c["cell_type"] == "code" else ""
        p(f"ô {i:3d} {c['cell_type']:8s} dòng_out={t.count(chr(10)):4d} | {tieu_de(c)}")
        dump.write(f"\n######## Ô {i} [{c['cell_type']}] {tieu_de(c)}\n")
        if c["cell_type"] == "markdown":
            dump.write(src(c) + "\n")
        else:
            dump.write("---- out ----\n" + t + "\n")
    dump.close()

# 3. Log Kaggle -> văn bản
logs = {}
for v in ("v10", "v11"):
    lp = KPKG / f"kmain_out_{v}" / "camera-store-pipeline.log"
    t = log_stdout(lp)
    logs[v] = t
    (out_dir / f"d1_log_stdout_kmain_out_{v}_{nhan}.txt").write_text(t, encoding="utf-8")
    p(f"\nlog {lp}: sha256 {sha(lp)}; stdout {t.count(chr(10))} dòng")

# 4. So mã nguồn
def ds_src(nb):
    return [(c["cell_type"], src(c).strip()) for c in nb["cells"]]

a, b = ds_src(nbs["repo_v11"]), ds_src(nbs["kaggle_v12"])
p(f"\nSo mã ô repo_v11 với kaggle_v12: {len(a)} / {len(b)} ô")
khac = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
p(f"   ô khác: {khac[:40]} (tổng {len(khac)})")
for i in khac[:5]:
    x, y = a[i - 1][1], b[i - 1][1]
    for j, (lx, ly) in enumerate(zip(x.splitlines(), y.splitlines())):
        if lx != ly:
            p(f"   ô {i} dòng {j + 1}:\n     repo : {lx[:150]}\n     kaggle: {ly[:150]}")
            break

# repo v10.py: so theo nội dung ô code ghép lại
v10py = (REPO / "camera_store_pipeline_v10.py").read_text(encoding="utf-8")
miss = 0
for i, c in enumerate(nbs["kaggle_v10"]["cells"], 1):
    s = src(c).strip()
    if c["cell_type"] == "code" and s and s[:200] not in v10py:
        miss += 1
        if miss <= 3:
            p(f"   kaggle_v10 ô {i}: 200 ký tự đầu không có trong repo v10.py")
p(f"So kaggle_v10 với repo camera_store_pipeline_v10.py: {miss} ô code không tìm thấy đoạn đầu")

# 5. So output notebook với log
def nb_stdout(nb):
    return "".join(out_text(c) for c in nb["cells"] if c["cell_type"] == "code")

for nbten, lv in (("kaggle_v10", "v10"), ("kaggle_v12", "v11")):
    x = norm(nb_stdout(nbs[nbten])).splitlines()
    y = norm(logs[lv]).splitlines()
    p(f"\nSo stdout {nbten} ({len(x)} dòng) với log kmain_out_{lv} ({len(y)} dòng)")
    sx, sy = set(x), set(y)
    p(f"   dòng chỉ có ở notebook: {len(sx - sy)}; chỉ có ở log: {len(sy - sx)}")
    for l in list(sx - sy)[:8]:
        p(f"     nb : {l[:160]}")
    for l in list(sy - sx)[:8]:
        p(f"     log: {l[:160]}")

LOG.close()
