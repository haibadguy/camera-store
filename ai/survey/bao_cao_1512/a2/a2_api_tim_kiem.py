# -*- coding: utf-8 -*-
"""A2 (16/12/2026): gọi API tìm kiếm thật của Spring Boot (CSDL H2) 4 lần và so với mô phỏng SanPhamDAO.timKiem
trên tblSanPham.csv mà chương 3 dùng (b1/b1_lay_so.py mục [5], b1/b1_tim_khong_ra.py).

Ví dụ: "nikon 35mm 1.8g", loại ong: mô phỏng ra 6 ống (2560, 2981, 12283, 13212, 13322, 13438); API phải trả đúng 6 id đó,
cùng thứ tự. "d3100" không lọc loại: mô phỏng ra 304 sản phẩm, API trả 100 dòng đầu (SO_KET_QUA_TOI_DA), phải trùng 100 id
đầu của mô phỏng.

Mong đợi (từ log cũ): d3101/than 0; nikon 36mm/ong 0; d3100/mọi loại 304, hiện 100; nikon 35mm 1.8g/ong 6 id trên.
Chỉ đọc CSV và gọi GET; không ghi gì ngoài log.
Chạy (Spring đang nghe 127.0.0.1:8080):
  ai\\.venv\\Scripts\\python.exe -I -X utf8 ai\\survey\\bao_cao_1512\\a2\\a2_api_tim_kiem.py <log mới> [url gốc]
"""
import csv
import hashlib
import json
import pathlib
import sys
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[4]
CSV = REPO / "results/csdl/du_lieu_csdl_v1/tblSanPham.csv"
SHA = "4f986a76af140d6d9086e6a9b8a65dd6398b3f9f7c3ed9d559109d69b8c00548"  # csdl_manifest.json
log = pathlib.Path(sys.argv[1])
GOC = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8080"
if log.exists():
    sys.exit("log đã có, không ghi đè")
out = open(log, "w", encoding="utf-8")


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.write(s + "\n")


h = hashlib.sha256(CSV.read_bytes()).hexdigest()
p("tblSanPham.csv sha256", h, "khớp manifest =", h == SHA)
sp = []
with open(CSV, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        sp.append((int(r["id"]), r["ten"], r["loai"]))


def tim(tu_khoa, loai):  # chép từ b1_lay_so.py mục [5]
    tu = [t for t in tu_khoa.strip().lower().split() if t]
    kq = [s for s in sp if all(t in s[1].lower() for t in tu) and (not loai or s[2] == loai)]
    kq.sort(key=lambda s: s[0])
    return kq[:100], len(kq)


def goi_api(tu_khoa, loai):
    q = {"keyword": tu_khoa}
    if loai:
        q["type"] = loai
    url = GOC + "/api/products?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=30) as r:
        return url, r.status, json.loads(r.read().decode("utf-8"))


MONG_DOI = {("d3101", "than"): (0, None), ("nikon 36mm", "ong"): (0, None), ("d3100", ""): (304, None),
            ("nikon 35mm 1.8g", "ong"): (6, [2560, 2981, 12283, 13212, 13322, 13438])}
dat_tat_ca = True
for (tk, lo), (tong_mong_doi, id_mong_doi) in MONG_DOI.items():
    kq, tong = tim(tk, lo)
    id_mp = [s[0] for s in kq]
    url, st, js = goi_api(tk, lo)
    id_api = [x["id"] for x in js]
    loai_api = sorted({x.get("loai") for x in js})
    p(f"\nGET {url} -> HTTP {st}, {len(js)} dòng, loại trong kết quả {loai_api}")
    p(f"  mô phỏng: {tong} sản phẩm, hiện {len(id_mp)}")
    p(f"  id API ({len(id_api)}): {id_api}")
    trung = id_api == id_mp
    dung_log = tong == tong_mong_doi and (id_mong_doi is None or id_mp == id_mong_doi)
    p(f"  API trùng mô phỏng (số dòng, id, thứ tự): {trung}; mô phỏng khớp số trong log cũ: {dung_log}")
    if (tk, lo) == ("d3100", ""):
        p(f"  100 id đầu của mô phỏng: {id_mp}")
    dat_tat_ca = dat_tat_ca and trung and dung_log and st == 200
p(f"\nKẾT LUẬN: {'đạt cả 4 truy vấn' if dat_tat_ca else 'CÓ LỆCH'}")
out.close()
