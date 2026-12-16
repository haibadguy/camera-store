# -*- coding: utf-8 -*-
"""C9 (16/12/2026): đọc kết quả lần kiểm dịch vụ ở chế độ all_history (cả lịch sử) để viết chương 2 (M11) và dẫn sang 3.6.
CHỈ ĐỌC, không ghi gì vào repo.

Nguồn: E:/DATN/camera-store-nop/results/service/check_history_goi_v3_20261212_lan1/summary.json
  (do ai/service/check_service.py --stage history sinh ngày 12/12/2026, commit f36f097, Gói mô hình LightGCN đối chứng seed 1).

Ví dụ đọc kết quả: n_fact_errors = 0 nghĩa là trong mọi câu giải thích dịch vụ dựng cho 67.661 thành viên (chế độ
all_history), không câu nào nhắc một cạnh không có trong đồ thị, kể cả cạnh "đã đánh giá thân b*" kiểm trên cả lịch sử.

Chạy:
  E:/DATN/camera-store/ai/.venv/Scripts/python.exe -X utf8 -I -B c9_doc_kiem_history.py <log mới>
"""
import hashlib
import json
import pathlib
import sys

SUMMARY = pathlib.Path(__file__).resolve().parents[4] / "results/service/check_history_goi_v3_20261212_lan1/summary.json"
KEYS = ["n_users", "n_expl_hist", "n_fact_errors", "n_users_with_bodies_train", "n_users_with_bodies_history",
        "users_mask_more", "users_mask_less", "users_top10_changed", "n_expl_bstar_val_test"]

log_path = pathlib.Path(sys.argv[1])
if log_path.exists():
    sys.exit(f"log {log_path} đã có, không ghi đè; đặt tên mới")
lines = []


def out(s=""):
    print(s)
    lines.append(s)


raw = SUMMARY.read_bytes()
s = json.loads(raw.decode("utf-8"))
out(f"Nguồn: {SUMMARY}")
out(f"  sha256 {hashlib.sha256(raw).hexdigest()}, {len(raw):,} byte")
out(f"  stage = {s['stage']}; commit = {s['git']['commit']}; dirty = {s['git']['dirty']}")
out(f"  Gói mô hình: {s['emb_meta']['model']}, seed {s['emb_meta']['seed']}, best.pt {s['emb_meta']['best_pt_sha256'][:16]}…")
out()
h = s["history"]
out("Các số (khối 'history' của summary.json):")
for k in KEYS:
    out(f"  {k:30s} = {h[k]:,}".replace(",", "."))
out()
out("Các phép kiểm phải bằng 0 (cùng khối):")
for k in ["n_fact_errors", "n_phrase_wrong", "n_bstar_not_owned", "n_viol_qd49_hist", "n_items_in_history"]:
    out(f"  {k:30s} = {h[k]}")
out()
def vn(x):
    return f"{x:,}".replace(",", ".")


out(f"Câu giải thích ở chế độ all_history: {vn(h['n_expl_hist'])} câu; lỗi sự kiện {h['n_fact_errors']} "
    f"(trên {vn(h['n_users'])} thành viên)")
out(f"Câu có thân b* lấy từ val / test: {vn(h['n_expl_bstar_val_test'])}")
out()

# Mã dịch vụ có đổi từ commit của lần kiểm (f36f097) tới HEAD không: liệt kê file đổi trong ai/service, ai/pipeline,
# và so sha256 của core.py, app.py hiện tại với sha256 mà log của lần kiểm đã ghi.
import subprocess  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[4]
LOG_KIEM = SUMMARY.parent / "check_20261212_212517.log"


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8").stdout.strip()


out(f"Repo {REPO}: nhánh {git('branch', '--show-current')}, HEAD {git('rev-parse', '--short', 'HEAD')}")
out("git log --oneline f36f097..HEAD -- ai/service:")
for ln in git("log", "--oneline", "f36f097..HEAD", "--", "ai/service").splitlines():
    out("  " + ln)
changed = git("diff", "--name-only", "f36f097", "HEAD", "--", "ai/service", "ai/pipeline").splitlines()
out(f"File đổi từ f36f097 tới HEAD trong ai/service, ai/pipeline: {len(changed)}")
for f in changed:
    out("  " + f)
RUNTIME = ["ai/service/core.py", "ai/service/app.py", "ai/service/run_service.py", "ai/service/kiem_goi.py",
           "ai/service/check_service.py"]
out("File chạy dịch vụ (và script kiểm) có trong danh sách đổi không: "
    + ", ".join(f"{f} {'CÓ' if f in changed else 'không'}" for f in RUNTIME))
txt = LOG_KIEM.read_text(encoding="utf-8")
for f, key in [("ai/service/core.py", "core.py sha256 "), ("ai/service/app.py", "app.py sha256 ")]:
    ghi = txt.split(key, 1)[1].split()[0]
    nay = hashlib.sha256((REPO / f).read_bytes()).hexdigest()
    out(f"  {f}: sha256 ghi trong log kiểm {ghi[:16]}…, hiện tại {nay[:16]}… -> {'TRÙNG' if ghi == nay else 'KHÁC'}")
log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
