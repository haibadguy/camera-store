# -*- coding: utf-8 -*-
"""C1 (16/12/2026): lấy vài dòng THẬT của D1 (tập đánh giá) và D2 (tập thông tin sản phẩm) để làm ảnh đầu vào
cho Hình 2.1. Xuất hai file Excel cho nhóm mở ra và tự chụp:
  hinh/ve_tay/record_D1.xlsx, hinh/ve_tay/record_D2.xlsx

CHỈ ĐỌC dữ liệu thô (ai/data/raw), không sửa gì. Mã người dùng gốc của Amazon KHÔNG được ghi ra file hay log:
script tra ngược M1_user_map.json (giá trị 409) để có mã gốc trong bộ nhớ, rồi chỉ ghi "(đã che)".

Quy tắc chọn dòng:
  D1: mọi dòng đánh giá trong file thô của người có chỉ số 409 (ví dụ xuyên suốt chương 2). Nếu có hơn 5 dòng thì
      giữ các dòng thuộc miền máy ảnh (parent_asin có trong M1_item_map.json), xếp theo thời gian.
  D2: bản ghi thông tin sản phẩm của 5 sản phẩm: D3100 (iid 9022, thân người 409 đã đánh giá), hai ống được gợi ý
      cho 409 (iid 13212, 15485), và hai sản phẩm train khác của 409 (iid 155, 1138).
Cột giữ lại (theo yêu cầu sửa Hình 2.1):
  D1: rating, title, text (cắt 90 ký tự), parent_asin, user_id (đã che), timestamp đổi ra ngày (UTC), verified_purchase
  D2: parent_asin, title, main_category, categories, store, details (4 mục đầu, mỗi mục cắt 40 ký tự)

Đọc theo khối 64 MB đã giải nén (RAM trống chỉ ~5 GB), tìm chuỗi byte rồi mới parse JSON dòng chứa nó.

Chạy:
  E:/DATN/camera-store/ai/.venv/Scripts/python.exe -X utf8 -I -B c1_record_d1_d2.py <log mới>
"""
import datetime as dt
import gzip
import hashlib
import json
import pathlib
import re
import sys
import time
import zipfile
from xml.sax.saxutils import escape

RAW = pathlib.Path("E:/DATN/camera-store/ai/data/raw")
D1 = RAW / "Electronics.jsonl.gz"
D2 = RAW / "meta_Electronics.jsonl.gz"
OUT_NB = pathlib.Path("E:/DATN/kaggle_pkg/pipeline_v4/kmain_out_v11/out")
OUT_DIR = pathlib.Path(sys.argv[1]).parent
X1 = OUT_DIR / "record_D1.xlsx"
X2 = OUT_DIR / "record_D2.xlsx"
UIDX = 409
ITEMS_D2 = [9022, 13212, 15485, 155, 1138]
CHUNK = 64 * 1024 * 1024
TEXT_CUT = 90

log_path = pathlib.Path(sys.argv[1])
for p in (log_path, X1, X2):
    if p.exists():
        sys.exit(f"{p} đã có, không ghi đè; đặt tên mới hoặc dời file cũ")
lines = []


def out(s=""):
    lines.append(s)
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def cut(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n].rstrip() + "…"


def scan(path, needles):
    """Trả về các dòng (bytes) có chứa một trong các chuỗi byte needles."""
    found = []
    pat = re.compile(b"|".join(re.escape(x) for x in needles))
    tail = b""
    n_bytes = 0
    n_lines = 0
    t0 = time.time()
    with gzip.open(path, "rb") as f:
        while True:
            blk = f.read(CHUNK)
            if not blk:
                break
            n_bytes += len(blk)
            buf = tail + blk
            cut_at = buf.rfind(b"\n")
            if cut_at < 0:
                tail = buf
                continue
            body, tail = buf[:cut_at + 1], buf[cut_at + 1:]
            n_lines += body.count(b"\n")
            for m in pat.finditer(body):
                a = body.rfind(b"\n", 0, m.start()) + 1
                b = body.find(b"\n", m.end())
                found.append(body[a:b])
    if tail.strip():
        n_lines += 1
        if pat.search(tail):
            found.append(tail)
    return found, n_bytes, n_lines, time.time() - t0


# ---- bảng tra chỉ số ----
umap = json.loads((OUT_NB / "M1_user_map.json").read_text(encoding="utf-8"))
raw_uid = [k for k, v in umap.items() if v == UIDX]
assert len(raw_uid) == 1, raw_uid
raw_uid = raw_uid[0]
imap = json.loads((OUT_NB / "M1_item_map.json").read_text(encoding="utf-8"))
inv_i = {v: k for k, v in imap.items()}
out(f"C1 record D1, D2 | chạy {dt.datetime.now():%d/%m/%Y %H:%M}")
out(f"M1_user_map.json: {len(umap):,} người; chỉ số {UIDX} có đúng 1 mã gốc (không ghi ra log)")
out(f"M1_item_map.json: {len(imap):,} sản phẩm")
for i in ITEMS_D2:
    out(f"  iid {i:>6} -> parent_asin {inv_i[i]}")
out()

# ---- D1 ----
out(f"D1 = {D1} ({D1.stat().st_size:,} B)")
rows1, nb, nl, sec = scan(D1, [raw_uid.encode()])
out(f"  đã đọc {nb:,} B giải nén, {nl:,} dòng, {sec:.0f} s; dòng chứa mã người 409: {len(rows1)}")
recs = []
for r in rows1:
    o = json.loads(r)
    if o["user_id"] != raw_uid:
        continue
    recs.append(o)
recs.sort(key=lambda o: o["timestamp"])
out(f"  dòng có user_id đúng bằng mã người 409: {len(recs)}")
for o in recs:
    d = dt.datetime.fromtimestamp(o["timestamp"] / 1000, tz=dt.timezone.utc)
    pa = o["parent_asin"]
    out(f"    {d:%d/%m/%Y} | rating {o['rating']} | parent_asin {pa} | iid {imap.get(pa, '-')} | "
        f"verified {o['verified_purchase']} | title: {cut(o['title'], 60)}")
keep = recs
if len(recs) > 5:
    keep = [o for o in recs if o["parent_asin"] in imap]
    out(f"  hơn 5 dòng -> giữ {len(keep)} dòng thuộc miền máy ảnh")
H1 = ["rating", "title", "text", "parent_asin", "user_id", "timestamp (ngày)", "verified_purchase"]
T1 = []
for o in keep:
    d = dt.datetime.fromtimestamp(o["timestamp"] / 1000, tz=dt.timezone.utc)
    T1.append([o["rating"], cut(o["title"], 60), cut(o["text"], TEXT_CUT), o["parent_asin"],
               "(đã che) – người 409", f"{d:%d/%m/%Y}", "TRUE" if o["verified_purchase"] else "FALSE"])
out()

# ---- D2 ----
out(f"D2 = {D2} ({D2.stat().st_size:,} B)")
want = {inv_i[i]: i for i in ITEMS_D2}
rows2, nb, nl, sec = scan(D2, [f'"parent_asin": "{a}"'.encode() for a in want])
out(f"  đã đọc {nb:,} B giải nén, {nl:,} dòng, {sec:.0f} s; dòng khớp: {len(rows2)}")
meta = {}
for r in rows2:
    o = json.loads(r)
    if o["parent_asin"] in want:
        meta[o["parent_asin"]] = o
H2 = ["parent_asin", "title", "main_category", "categories", "store", "details (rút gọn)"]
T2 = []
for a, i in want.items():
    o = meta[a]
    det = o.get("details") or {}
    ks = list(det)[:4]
    det_s = "; ".join(f"{k}: {cut(det[k], 40)}" for k in ks) + (" …" if len(det) > 4 else "")
    cats = " > ".join(o.get("categories") or []) or "(trống)"
    T2.append([a, cut(o["title"], 80), o.get("main_category") or "(trống)", cut(cats, 80), o.get("store") or "(trống)",
               det_s])
    out(f"  iid {i:>6} | {a} | main_category {o.get('main_category')} | store {o.get('store')} | "
        f"{len(det)} mục details | title: {cut(o['title'], 70)}")
    out(f"           categories: {cats}")
    out(f"           details: {det_s}")
out()


# ---- ghi xlsx tối giản (zipfile + OOXML, venv không có openpyxl) ----
def col(n):
    s = ""
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def clean(s):
    return "".join(ch for ch in str(s) if ch in "\t\n" or ord(ch) >= 32)


def write_xlsx(path, sheet, header, rows, widths):
    def cell(ref, v, style):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return f'<c r="{ref}" s="{style}"><v>{v}</v></c>'
        return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(clean(v))}</t></is></c>'

    sd = []
    for ri, row in enumerate([header] + rows):
        cs = "".join(cell(f"{col(ci)}{ri + 1}", v, 1 if ri == 0 else 2) for ci, v in enumerate(row))
        sd.append(f'<row r="{ri + 1}">{cs}</row>')
    cols = "".join(f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths))
    ws = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          f'<cols>{cols}</cols><sheetData>{"".join(sd)}</sheetData></worksheet>')
    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
              '<fonts count="2"><font><sz val="11"/><name val="Arial"/></font>'
              '<font><b/><sz val="11"/><name val="Arial"/></font></fonts>'
              '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
              '<fill><patternFill patternType="solid"><fgColor rgb="FFE7E6E6"/><bgColor indexed="64"/></patternFill></fill></fills>'
              '<borders count="2"><border/><border><left style="thin"/><right style="thin"/><top style="thin"/>'
              '<bottom style="thin"/><diagonal/></border></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
              '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">'
              '<alignment vertical="top" wrapText="1"/></xf>'
              '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1">'
              '<alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>')
    files = {
        "[Content_Types].xml": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                                '<Default Extension="xml" ContentType="application/xml"/>'
                                '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                                '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                                '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                                '</Types>'),
        "_rels/.rels": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                        '</Relationships>'),
        "xl/workbook.xml": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                            f'<sheets><sheet name="{escape(sheet)}" sheetId="1" r:id="rId1"/></sheets></workbook>'),
        "xl/_rels/workbook.xml.rels": ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                       '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                                       '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
                                       '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                                       '</Relationships>'),
        "xl/worksheets/sheet1.xml": ws,
        "xl/styles.xml": styles,
    }
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items():
            z.writestr(k, v.encode("utf-8"))
    # kiểm lại: mọi phần XML parse được, số dòng đúng
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(path) as z:
        for k in z.namelist():
            ET.fromstring(z.read(k))
        nrow = len(ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(
            ".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row"))
    return nrow


n1 = write_xlsx(X1, "D1 tap danh gia", H1, T1, [8, 30, 48, 14, 20, 14, 12])
n2 = write_xlsx(X2, "D2 thong tin san pham", H2, T2, [14, 40, 16, 40, 14, 60])
out(f"Đã ghi {X1}: {n1} dòng (kể cả dòng tiêu đề), sha256 {sha(X1)}")
out(f"Đã ghi {X2}: {n2} dòng (kể cả dòng tiêu đề), sha256 {sha(X2)}")
out("Kiểm: mã gốc người 409 không có trong log và hai file xlsx: "
    + str(all(raw_uid.encode() not in zipfile.ZipFile(x).read("xl/worksheets/sheet1.xml") for x in (X1, X2))
          and raw_uid not in "\n".join(lines)))
