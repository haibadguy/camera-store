# b2_lay_so.py (phiên B2, 16/12/2026): in mọi số mà mục 3.3–3.6 của chương 3 dùng, đọc thẳng từ file kết quả
# của repo nộp E:\DATN\camera-store-nop (nhánh nam/csdl-1512). Chỉ đọc: không ghi gì vào repo.
# Chạy: E:\DATN\camera-store\ai\.venv\Scripts\python.exe -I -X utf8 b2_lay_so.py > ..\log\b2_lay_so_<ngày>_lanN.log
import hashlib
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


def doc(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def so(x):
    """Số kiểu Việt: dấu chấm ngăn nghìn."""
    return f"{x:,}".replace(",", ".")


print("b2_lay_so | repo", REPO, "| nhánh", NHANH, "| HEAD", git("rev-parse", NHANH),
      "| nhánh đang mở", git("branch", "--show-current"))
print("script sha256", sha(__file__))

# ---------- 0. mã nguồn lúc đo = mã nguồn cuối nhánh ----------
print("\n== 0. Mã nguồn lúc chạy mỗi phép kiểm so với HEAD (git diff --stat, rỗng = không đổi)")
VUNG = ["backend/src/main", "backend/src/test", "frontend/src", "ai/service/core.py", "ai/service/app.py",
        "run_demo.ps1"]
for ten, c in [("hộp đen HD1–HD9", "69907c2"), ("mvn test (kiểm thử đơn vị)", "c3198a5"),
               ("check_backend csdl", "8938fed"), ("check_demo csdl (độ trễ)", "47c27e4"),
               ("ảnh quyển chup_anh_quyen lan2", "886f115")]:
    for v in VUNG:
        d = git("diff", "--stat", c, NHANH, "--", v)
        print(f"  {ten:28s} {c} -> HEAD | {v:22s} | {'không đổi' if not d else d.splitlines()[-1].strip()}")

# core.py, app.py của Recommendation Service: sha256 hiện tại so với sha256 ghi trong log kiểm 12/12
print("\n== 1. Recommendation Service: core.py, app.py hiện tại so với lúc kiểm 12/12")
for f in ["ai/service/core.py", "ai/service/app.py"]:
    noi_dung = git("show", f"{NHANH}:{f}").encode("utf-8")
    print(f"  {f}: sha256 file trên đĩa {sha(REPO / f)}")
for log in ["service/check_http_goi_v3_20261212_lan1_stdout.txt", "service/check_history_goi_v3_20261212_lan1_stdout.txt",
            "service/check_dung_b_goi_v9_20261212_lan1_stdout.txt"]:
    t = (R / log).read_text(encoding="utf-8", errors="replace")
    print(f"  {log}: core.py {re.search(r'core.py sha256 (\w+)', t).group(1)}"
          + (f", app.py {m.group(1)}" if (m := re.search(r'app.py sha256 (\w+)', t)) else ""))
print("  git log cuối của core.py, app.py:", git("log", "-1", "--format=%h %cd %s", NHANH, "--", "ai/service/core.py",
                                                  "ai/service/app.py"))
print("  điểm cuối trong app.py:", re.findall(r'@app\.get\("([^"]+)"\)', (REPO / "ai/service/app.py").read_text(encoding="utf-8")))

# ---------- 2. CSDL ----------
print("\n== 2. CSDL: số dòng 6 bảng (csdl_manifest.json)")
m = doc(R / "csdl/du_lieu_csdl_v1/csdl_manifest.json")
for b, v in m["bang"].items():
    print(f"  {b:18s} {so(v['so_dong']):>9s} dòng | {v['file']}")
print("  tạo lúc", m["tao_luc"], "commit", m["commit"][:7], "script", m["script"])

# ---------- 3. Kiểm thử đơn vị ----------
print("\n== 3. Kiểm thử đơn vị: mvn test (results/csdl/mvn_test_20261215_c3198a5_lan2.log)")
t = (R / "csdl/mvn_test_20261215_c3198a5_lan2.log").read_text(encoding="utf-8", errors="replace")
lop = re.findall(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+), Time elapsed: ([\d.]+) s -- in "
                 r"com\.camerastore\.(\w+)\.(\w+)", t)
dao = 0
for n, f, e, s, tg, goi, ten in lop:
    print(f"  {goi}.{ten:32s} {n:>3s} ca | lỗi khẳng định {f} | lỗi chạy {e} | bỏ qua {s} | {tg} s")
    if goi == "dao":
        dao += int(n)
tong = re.findall(r"^\[INFO\] Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)\s*$", t, re.M)
print("  tổng:", tong[-1], "| ca của gói dao:", dao, "|", re.search(r"BUILD \w+", t).group(0),
      "|", re.search(r"Finished at: (\S+)", t).group(1))
kh = (REPO / "docs/kiem_thu/ke_hoach_kiem_thu_don_vi.md").read_text(encoding="utf-8")
dong = [l for l in kh.splitlines() if re.match(r"^\| \d+ \|", l)]
chuan = sum("_testChuan" in l for l in dong)
ngoai = sum("_testNgoaile" in l for l in dong)
dat = sum(l.rstrip().endswith("| Đạt |") for l in dong)
print(f"  bảng kế hoạch: {len(dong)} ca, chuẩn {chuan}, ngoại lệ {ngoai}, Đạt {dat}")
dem = {}
for l in dong:
    c = [x.strip() for x in l.strip("|").split("|")]
    dem.setdefault((c[2], c[3]), 0)
    dem[(c[2], c[3])] += 1
for (d, p), n in dem.items():
    print(f"    {d:15s} {p:70s} {n} ca")

# ---------- 4. Hộp đen ----------
print("\n== 4. Kiểm thử hộp đen (results/kiem_thu/hop_den_20261215_lan2/ket_qua.json)")
hd = doc(R / "kiem_thu/hop_den_20261215_lan2/ket_qua.json")
print("  ", hd["ca"], "| số dòng 6 bảng không đổi:", hd["so_dong_khong_doi"], "| đạt:", hd["dat"])
for i in range(1, 10):
    f = (REPO / f"docs/kiem_thu/hop_den/HD{i}.md").read_text(encoding="utf-8")
    tieu_de = f.splitlines()[0]
    buoc = len(re.findall(r"^\| \d+ \| ", f.split("## Kịch bản và kết quả")[1].split("###")[0], re.M))
    yc = re.search(r"Yêu cầu trình duyệt gửi tới Spring Boot: (.*)", f).group(1)
    print(f"  {tieu_de} | {buoc} bước | {yc}")

# ---------- 5. Tính đúng ----------
print("\n== 5. Tính đúng")
h = doc(R / "service/check_http_goi_v3_20261212_lan1/summary.json")
for k in ["parity_A", "parity_B"]:
    p = h[k]
    print(f"  check_http {k}: top-10 trùng {p['n_top_match']}/{p['n_users']} người | câu đã lưu {p['n_expl_saved']}, "
          f"API {p['n_expl_api']}, trùng {p['n_expl_match']}, lệch {p['n_expl_mismatch']} | chưa qua kiểm {p['n_unverified']}"
          f" | lệch e_b*ᵀe_l lớn nhất {p['max_abs_bscore_diff']:.3g}")
print(f"  check_http hợp đồng: {h['contract']['n_ok']}/{h['contract']['n_cases']}")
lh = h["latency_http"]
print(f"  check_http all_history {lh['n_requests']} + {lh['warmup']} yêu cầu: sản phẩm trong lịch sử {lh['n_items_in_history']},"
      f" câu sai cụm {lh['n_phrase_wrong']}, câu chưa qua kiểm {lh['n_unverified']}, số câu {lh['n_sentences']}")
b = doc(R / "service/check_dung_b_goi_v9_20261212_lan1/summary.json")["b"]
st = b["so_top_luu"]
print(f"  check_dung b (gọi thẳng lõi, train_val, 67.661 người): top-10 trùng {so(st['n_top10_trung'])}, top-20 trùng "
      f"{so(st['n_top20_trung'])}, lệch top-20 {st['users_lech_top20']}; hạng sản phẩm test trùng {so(st['n_hang_trung'])}")
for r in b["bang"]:
    print(f"    {r['chi_so']:7s} dịch vụ {r['dich_vu']:.6f} | notebook E1_E2 {r['notebook_E1_E2']:.6f} | trùng 6 chữ số {r['trung_6_chu_so']}")
print(f"  CVR@10: {b['cvr_n']['cvr_n_violations@10']} vi phạm / {so(b['cvr_n']['cvr_n_lenses@10'])} ống, "
      f"{so(b['cvr_n']['cvr_n_users@10'])} người")
a = doc(R / "service/check_dung_a_goi_v9_20261212_lan1/summary.json")
print("  check_dung a: khóa", list(a.keys())[:12])
for k, v in a.items():
    if k == "a":
        print("   ", json.dumps(v, ensure_ascii=False)[:600])
cb = doc(R / "backend/check_backend_csdl_20261215_lan1/summary.json")
print(f"  check_backend csdl (commit {cb['git']['commit'][:7]}): {sum(x['same_as_mock'] for x in cb['mock'])}/{cb['n_mock']}"
      f" phản hồi trùng mẫu đã lưu, bodies trùng FastAPI {sum(1 for x in cb['mock'] if x.get('bodies_same_as_fastapi'))};"
      f" {sum(x['same'] for x in cb['same_as_fastapi'])}/{len(cb['same_as_fastapi'])} trùng gọi thẳng FastAPI; {cb['checks']}")
for d, f in [("a", "doi_chieu/a_san_pham_20261215_lan2/ket_qua.json"), ("b", "doi_chieu/b_danh_gia_20261215_lan1/ket_qua.json"),
             ("c", "doi_chieu/c_than_may_20261215_lan1/ket_qua.json")]:
    k = doc(R / f)
    gon = {x: k[x] for x in k if x not in ("health", "git", "so_dong")}
    print(f"  đối chiếu ({d}):", json.dumps(gon, ensure_ascii=False)[:700])

# ---------- 6. Chế độ all_history so với chỉ thân train (mục 10 quyết định điều phối) ----------
print("\n== 6. all_history so với thân trong R_train (results/service/check_history_goi_v3_20261212_lan1/summary.json)")
hs = doc(R / "service/check_history_goi_v3_20261212_lan1/summary.json")
print("  commit", hs["git"]["commit"][:7], "| gói", hs["emb_meta"]["run_dir"], "seed", hs["emb_meta"]["seed"])
hi = hs["history"]
for k, v in hi.items():
    if k != "examples":
        print(f"  {k:28s} {so(v) if isinstance(v, int) else v}")
print("  kiểm: 12.472 − 10.406 =", so(hi["n_users_with_bodies_history"] - hi["n_users_with_bodies_train"]),
      "(users_has_bodies_new", so(hi["users_has_bodies_new"]), ")")
print("  kiểm: 23.163 − 20.924 =", so(hi["n_expl_hist"] - hi["n_expl_train"]))

# ---------- 7. Độ trễ ----------
print("\n== 7. Độ trễ")
cd = doc(R / "demo/check_demo_csdl_20261215_lan1/summary.json")
print("  check_demo csdl commit", cd["git"]["commit"][:7])
for k, v in cd["latency_ms"].items():
    print(f"  {k:15s}", json.dumps(v, ensure_ascii=False))
print("  e2e up:", json.dumps(cd.get("e2e_up", {}).get("checks", cd.get("e2e_up")), ensure_ascii=False)[:500])
print("  kết quả:", json.dumps(cd.get("checks", {}), ensure_ascii=False)[:600])
print(f"  check_backend 200 yêu cầu xen kẽ: {cb['latency_ms']}")
print(f"  check_http (12/12, gọi thẳng FastAPI): khách {json.dumps(lh['client_ms'])} | máy chủ {json.dumps(lh['server_ms'])}")

# ---------- 8. Ảnh màn hình dùng ở 3.4 ----------
print("\n== 8. Ảnh màn hình docs/anh_quyen_1612 (kích thước, sha256)")
ANH = ["GDTrangChu", "GDDangNhap", "GDChinhThanhVien", "GDGoiY_phan_dau", "GDChiTietSanPham", "GDLichSuDanhGia",
       "GDTimKiemSanPham", "GDChonThanMay", "GDChonOngKinh", "GDKetQuaTuongThich", "GDGoiY_dich_vu_tat"]
for a_ in ANH:
    p = REPO / "docs/anh_quyen_1612" / f"{a_}.png"
    b_ = p.read_bytes()
    w, hh = int.from_bytes(b_[16:20], "big"), int.from_bytes(b_[20:24], "big")
    print(f"  {a_:22s} {w}x{hh} | sha256 {sha(p)}")

# ---------- 9. Thêm ở lần chạy 2: thời gian nạp dịch vụ, phiên bản, phân loại phản hồi check_backend ----------
print("\n== 9. Thời gian dịch vụ sẵn sàng và thời gian nạp RecommenderCore (đọc từ log)")
for log in ["service/check_http_goi_v3_20261212_lan1_stdout.txt", "demo/check_demo_csdl_20261215_lan1/check_demo_20261215_232443.log",
            "backend/check_backend_csdl_20261215_lan1/check_backend_20261215_230029.log",
            "service/check_dung_a_goi_v9_20261212_lan1_stdout.txt", "service/check_dung_b_goi_v9_20261212_lan1_stdout.txt",
            "service/check_history_goi_v3_20261212_lan1_stdout.txt"]:
    t = (R / log).read_text(encoding="utf-8", errors="replace")
    a_ = re.search(r"dịch vụ sẵn sàng sau ([\d.]+)s", t)
    b_ = re.search(r"'startup_s': ([\d.]+)", t)
    c_ = re.search(r"\| nạp ([\d.]+)s", t)
    print(f"  {log}: sẵn sàng {a_.group(1) if a_ else '-'} s | startup_s {b_.group(1) if b_ else '-'} | nạp {c_.group(1) if c_ else '-'} s")
for log in ["service/check_dung_b_goi_v9_20261212_lan1_stdout.txt"]:
    t = (R / log).read_text(encoding="utf-8", errors="replace")
    print("  check_dung b, chênh điểm lớn nhất của 6 người lệch top-20:",
          max(float(x) for x in re.findall(r"chênh lớn nhất ([\d.e+-]+)", t)),
          "| hạng lệch:", re.findall(r"hạng lệch (\[[\d, ]+\])", t))
    print("  ", re.search(r"kiểm luật tương thích: .*", t).group(0))
    print("  ", re.search(r"kiểm gói \(commit \w+\): .*", t).group(0))
print("  java/node lúc chạy check_demo:", re.findall(r"(java version \"[\d.]+\"|node v[\d.]+)",
      (R / "demo/check_demo_csdl_20261215_lan1/check_demo_20261215_232443.log").read_text(encoding="utf-8", errors="replace")))

print("\n== 10. Phiên bản thư viện")
pom = (REPO / "backend/pom.xml").read_text(encoding="utf-8")
print("  pom.xml: spring-boot-starter-parent", re.search(r"spring-boot-starter-parent</artifactId>\s*<version>([^<]+)", pom).group(1),
      "| java.version", re.search(r"<java.version>([^<]+)", pom).group(1),
      "| spring-security-crypto", re.search(r"spring-security-crypto</artifactId><version>([^<]+)", pom).group(1))
m2 = Path.home() / ".m2/repository"
for g in ["com/h2database/h2", "org/flywaydb/flyway-core"]:
    print(f"  ~/.m2 {g}: {[p.name for p in (m2 / g).iterdir() if p.is_dir()]}")
lock = (REPO / "ai/requirements-lock.txt").read_text(encoding="utf-8")
print("  requirements-lock:", re.findall(r"^(?:fastapi|uvicorn|torch)==\S+", lock, re.M))
pk = json.loads((REPO / "frontend/package.json").read_text(encoding="utf-8"))
print("  package.json:", pk["dependencies"], {k: v for k, v in pk["devDependencies"].items() if k in ("typescript", "vite")})
print("  frontend/src/services/api.ts:", re.search(r"THOI_GIAN_CHO_MS = [\d_]+", (REPO / "frontend/src/services/api.ts").read_text(encoding="utf-8")).group(0))
yml = (REPO / "backend/src/main/resources/application.yml").read_text(encoding="utf-8")
print("  application.yml:", re.findall(r"(connect-timeout: \S+|read-timeout: \S+)", yml))

print("\n== 11. check_backend csdl: phân loại 27 phản hồi so với mẫu đã lưu")
from collections import Counter
print("  ", dict(Counter(x["url"].split("/")[2] for x in cb["mock"])),
      "| 8 phản hồi so FastAPI:", [(x["url"], x.get("params"), x["status_spring"]) for x in cb["same_as_fastapi"]])
