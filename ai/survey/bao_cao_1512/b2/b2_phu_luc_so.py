# b2_phu_luc_so.py (phiên B2, 16/12/2026): in các số dùng ở Phụ lục A (cài đặt và triển khai), đọc từ repo nộp
# E:\DATN\camera-store-nop (nhánh nam/csdl-1512). Chỉ đọc, không ghi gì vào repo.
# Chạy: E:\DATN\camera-store\ai\.venv\Scripts\python.exe -I -X utf8 b2_phu_luc_so.py > ..\log\b2_phu_luc_so_<ngày>_lanN.log
import json
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
R = REPO / "results"
NHANH = "nam/csdl-1512"


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout.strip()


print("b2_phu_luc_so | HEAD", git("rev-parse", NHANH))

print("\n== 1. Gói dữ liệu demo (results/demo/demo_data_v3_20261215_lan1/manifest.json)")
m = json.loads((R / "demo/demo_data_v3_20261215_lan1/manifest.json").read_text(encoding="utf-8"))
tong = sum(f["bytes"] for f in m["files"])
print(f"  {m['zip']}: {m['zip_bytes']:,} B = {m['zip_bytes'] / 2**20:.1f} MiB | sha256 {m['zip_sha256']}")
print(f"  {len(m['files'])} file, tổng {tong:,} B = {tong / 2**20:.1f} MiB khi giải nén (chưa tính sha256.txt)")
for f in m["files"]:
    print(f"    {f['file']:52s} {f['bytes']:>12,} B")

print("\n== 2. Thử như máy mới (results/demo/may_khac_20261215_lan1)")
t = (R / "demo/may_khac_20261215_lan1/README.txt").read_text(encoding="utf-8")
for k in [r"commit \w+", r"sẵn sàng sau [\d,]+ s", r"FastAPI\s+sẵn sàng [\d,]+ s", r"Spring [\d,]+ s",
          r"Flyway V1 \+ V2 [\d,]+ s", r"Vite [\d,]+ s", r"camera_store\.mv\.db [\d.]+ byte", r"npm ci \([\d,]+ s\)",
          r"package \([\d,]+ s\)"]:
    mm = re.search(k, t, re.S)
    print("  ", mm.group(0).replace("\n", " ") if mm else f"(không thấy: {k})")
s = json.loads((R / "demo/may_khac_20261215_lan1/check_run_demo_mayclone3_20261215_lan1/summary.json").read_text(encoding="utf-8"))
print("  summary.json khóa:", list(s.keys())[:15])
for k in ("checks", "ket_qua", "ok"):
    if k in s:
        print(f"  {k}:", json.dumps(s[k], ensure_ascii=False)[:600])
d = git("diff", "--stat", "4f03788", NHANH, "--", "run_demo.ps1", "backend/src/main", "frontend/src", "ai/service/core.py",
        "ai/service/app.py", "ai/service/run_service.py")
print("  mã từ commit thử máy khác 4f03788 tới HEAD (run_demo.ps1, backend/src/main, frontend/src, dịch vụ):",
      "không đổi" if not d else d.splitlines()[-1])

print("\n== 3. run_demo.ps1: tham số và phần kiểm")
ps = (REPO / "run_demo.ps1").read_text(encoding="utf-8-sig")
print("  ", re.findall(r"\[(?:int|string)\]\$(\w+) = (\S+)", ps))
print("   kiểm Python:", bool(re.search(r'PyVer -ne "3.12"', ps)), "| kiểm JDK >= 21:", bool(re.search(r"JavaMajor -lt 21", ps)))
print("   số file dữ liệu kiểm sha256 (chú thích):", re.search(r"cả (\d+) file nằm trong demo_data_v3.zip", ps).group(1))

print("\n== 4. Tài khoản demo (results/csdl/du_lieu_csdl_v1/csdl_manifest.json, README.md)")
cm = json.loads((R / "csdl/du_lieu_csdl_v1/csdl_manifest.json").read_text(encoding="utf-8"))
print("  số thành viên:", cm["bang"]["tblThanhVien"]["so_dong"], "| băm mật khẩu chung:", cm["mat_khau_bam"][:7] + "…")
rd = (REPO / "README.md").read_text(encoding="utf-8")
print("  README:", re.search(r"mọi thành viên `tv0` … `tv67660` dùng chung mật\s+khẩu demo này", rd) is not None,
      "|", re.search(r"nhập `tv409`, mật khẩu `camera2026`", rd) is not None)
print("  README người thử thêm:", re.search(r"Người thử thêm: [^\n]*\n[^\n]*", rd).group(0))
print("  remote GitHub trong README:", re.findall(r"https://github\.com/\S+", rd))

# ---------- 5. Thêm ở lần chạy 2: bộ nhớ của Recommendation Service ----------
print("\n== 5. Bộ nhớ Recommendation Service (results/service/check_http_goi_v3_20261212_lan1/summary.json)")
h = json.loads((R / "service/check_http_goi_v3_20261212_lan1/summary.json").read_text(encoding="utf-8"))
lh = h["latency_http"]
print(f"  RSS sau khi đo: {lh['server_rss_mib']:.1f} MiB | {lh['n_requests']} + {lh['warmup']} yêu cầu | commit {h['git']['commit'][:7]}")
print("  run_demo.ps1 SpringHeap mặc định:", re.search(r'\[string\]\$SpringHeap = "(\w+)"', ps).group(1))
