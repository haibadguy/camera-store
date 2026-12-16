# b2_cay_thu_muc.py (phiên B2, 16/12/2026): in cây thư mục mã nguồn của ứng dụng cho mục 3.4 chương 3.
# Đọc danh sách tệp trong git của repo nộp (git ls-tree, nhánh nam/csdl-1512), không đọc thư mục làm việc,
# không ghi gì vào repo. Chỉ giữ các tệp mã nguồn của ứng dụng; tệp dữ liệu mẫu cho test (backend/src/test/resources)
# và các script kiểm của ai/service không in, chỉ đếm.
# Chạy: E:\DATN\camera-store\ai\.venv\Scripts\python.exe -I -X utf8 b2_cay_thu_muc.py > ..\log\b2_cay_thu_muc_<ngày>_lanN.log
import subprocess

REPO = str(__import__("pathlib").Path(__file__).resolve().parents[4])
NHANH = "nam/csdl-1512"
DICH_VU = {"app.py", "core.py", "run_service.py", "kiem_goi.py"}  # mã chạy của Recommendation Service


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, encoding="utf-8",
                          check=True).stdout


tep = git("ls-tree", "-r", "--name-only", NHANH).splitlines()
giu, bo = [], {}
for t in tep:
    if t.startswith("backend/src/main/") or t == "backend/pom.xml":
        giu.append(t)
    elif t.startswith("backend/src/test/java/"):
        giu.append(t)
    elif t.startswith("backend/src/test/resources/"):
        bo["backend/src/test/resources/"] = bo.get("backend/src/test/resources/", 0) + 1
    elif t.startswith("frontend/src/") or t in ("frontend/index.html", "frontend/package.json"):
        giu.append(t)
    elif t.startswith("ai/service/") and t.count("/") == 2:
        if t.split("/")[-1] in DICH_VU:
            giu.append(t)
        else:
            bo["ai/service/ (script kiểm, đo, xuất dữ liệu)"] = bo.get("ai/service/ (script kiểm, đo, xuất dữ liệu)", 0) + 1
    elif t == "run_demo.ps1":
        giu.append(t)

# dựng cây: thư mục trước tệp, theo thứ tự chữ cái (như bàn giao phiên A mục 8.3)
cay = {}
for t in giu:
    nut = cay
    for phan in t.split("/")[:-1]:
        nut = nut.setdefault(phan + "/", {})
    nut[t.split("/")[-1]] = None


def in_cay(nut, tien_to=""):
    khoa = sorted(nut, key=lambda k: (nut[k] is None, k.lower()))
    for i, k in enumerate(khoa):
        cuoi = i == len(khoa) - 1
        print(tien_to + ("└── " if cuoi else "├── ") + k)
        if nut[k] is not None:
            in_cay(nut[k], tien_to + ("    " if cuoi else "│   "))


print(f"# cây tệp trong git, repo {REPO}, nhánh {NHANH}, commit {git('rev-parse', NHANH).strip()}")
print(f"# in {len(giu)} tệp; không in: " + "; ".join(f"{k} {v} tệp" for k, v in bo.items()))
print("camera-store/")
in_cay(cay)
