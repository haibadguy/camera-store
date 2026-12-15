"""
liet_ke_thiet_ke.py -- Liệt kê thiết kế thật của mã nguồn demo để viết mục "Thiết kế thật" trong bàn giao và vẽ hình
thiết kế (lớp, luồng). Viết 15/12/2026. CHỈ ĐỌC mã nguồn trong git; không chạy dịch vụ.

Đọc:
  - backend/src/main/java/com/camerastore/**.java: mỗi lớp: khai báo (kế thừa, chú thích Spring), thuộc tính (tên,
    kiểu, phạm vi), hàm dựng và phương thức (tham số và kiểu, kiểu trả về, phạm vi, ánh xạ HTTP nếu là controller),
    quan hệ (kế thừa; thuộc tính có kiểu là lớp của dự án; lớp nhận qua hàm dựng);
  - frontend/src/**.ts(x): mỗi màn hình GD… và thành phần chung: thuộc tính truyền vào (props), trạng thái (useState),
    hàm bên trong, thành phần data-tp, hàm service gọi, màn hình mở tiếp; mỗi service: hàm xuất ra (tham số, kiểu trả
    về, điểm cuối gọi); kieu.ts: các kiểu dữ liệu và trường;
  - cây thư mục mã nguồn (git ls-files).
Không hiểu Java / TypeScript đầy đủ: chỉ nhận đúng cách viết đang dùng trong repo (mỗi khai báo của lớp ở mức thụt 1).
Phần nào không nhận được thì ghi vào mục "không nhận" của log để người đọc kiểm tay.

Chạy (từ thư mục gốc repo):
  ai\\.venv\\Scripts\\python.exe tools/thiet_ke/liet_ke_thiet_ke.py --label <nhãn>
Kết quả: results/thiet_ke/liet_ke_<nhãn>/ (thiet_ke.md, thiet_ke.json, log); thư mục đã có thì dừng.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JAVA_DIR = ROOT / "backend/src/main/java/com/camerastore"
FE_DIR = ROOT / "frontend/src"


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.strip()


# ---------------------------------------------------------------------------------------------------------------- Java
def bo_chu_thich(s):
    """Bỏ chú thích // và /* */ nhưng giữ chuỗi "..." và ký tự '...'."""
    out, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c in "\"'":
            j = i + 1
            while j < n and s[j] != c:
                j += 2 if s[j] == "\\" else 1
            out.append(s[i:j + 1])
            i = j + 1
        elif s.startswith("//", i):
            while i < n and s[i] != "\n":
                i += 1
        elif s.startswith("/*", i):
            i = s.index("*/", i) + 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def tach_cap(s, sep=","):
    """Tách theo sep ở mức ngoài cùng (không tách trong <>, (), {}, [])."""
    parts, d, cur = [], 0, []
    for c in s:
        if c in "<({[":
            d += 1
        elif c in ">)}]":
            d -= 1
        if c == sep and d == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    if "".join(cur).strip():
        parts.append("".join(cur))
    return [p.strip() for p in parts]


ANN_RE = re.compile(r"@\w+(?:\.\w+)*(?:\s*\((?:[^()]|\([^()]*\))*\))?")
MOD = {"public", "protected", "private", "static", "final", "abstract", "synchronized", "default"}
PHAM_VI = {"public": "+", "protected": "#", "private": "-"}


def tach_chu_thich_spring(h):
    anns = ANN_RE.findall(h)
    return anns, ANN_RE.sub(" ", h)


def doc_tham_so(p):
    anns, rest = tach_chu_thich_spring(p)
    toks = rest.split()
    toks = [t for t in toks if t != "final"]
    ten, kieu = toks[-1], " ".join(toks[:-1])
    http = None
    for a in anns:
        m = re.match(r"@(RequestParam|PathVariable|RequestBody)(.*)", a)
        if m:
            nguon = {"RequestParam": "query", "PathVariable": "path", "RequestBody": "body"}[m.group(1)]
            q = re.search(r'"([^"]*)"', m.group(2) or "")
            http = f"{nguon} {q.group(1)}" if q else nguon
            if "required = false" in (m.group(2) or ""):
                http += " (không bắt buộc)"
    return {"ten": ten, "kieu": kieu, "http": http}


def doc_lop_java(path, khong_nhan):
    raw = path.read_text(encoding="utf-8")
    jd = re.search(r"/\*\*(.*?)\*/\s*(?:@[^\n]*\n\s*)*public\s+(?:abstract\s+)?(?:class|interface|record)", raw, re.S)
    vai_tro = None
    if jd:
        t = " ".join(x.strip().lstrip("*").strip() for x in jd.group(1).splitlines()).strip()
        vai_tro = re.split(r"(?<=\.)\s", t, maxsplit=1)[0]
    s = bo_chu_thich(raw)
    s = re.sub(r"^\s*(package|import)\s[^;]*;", "", s, flags=re.M)
    i0 = s.index("{")
    hdr_anns, hdr = tach_chu_thich_spring(s[:i0])
    m = re.search(r"(class|interface|record)\s+(\w+)(\((?:[^()]|\([^()]*\))*\))?(?:\s+extends\s+([\w<>, ]+?))?"
                  r"(?:\s+implements\s+([\w<>, ]+))?\s*$", hdr.strip())
    thanh_phan_record = [doc_tham_so(x) for x in tach_cap(m.group(3)[1:-1])] if m.group(3) else []
    lop = {"ten": m.group(2), "loai": m.group(1), "tep": str(path.relative_to(ROOT)).replace("\\", "/"),
           "goi": path.parent.name, "khai_bao": " ".join(hdr.split()),
           "chu_thich": [" ".join(a.split()) for a in hdr_anns],
           "ke_thua": m.group(4).strip() if m.group(4) else None,
           "hien_thuc": [x.strip() for x in m.group(5).split(",")] if m.group(5) else [],
           "vai_tro": vai_tro, "ham_dung": [], "phuong_thuc": [], "lop_long": [],
           # thành phần của record: thuộc tính private final, có phương thức đọc cùng tên (Java tự sinh)
           "thuoc_tinh": [{"ten": t["ten"], "kieu": t["kieu"], "pham_vi": "-", "static": False, "final": True,
                           "gia_tri": None, "chu_thich": ["(thành phần record)"]} for t in thanh_phan_record]}
    # duyệt thân lớp ở mức 1
    depth, buf, i = 1, [], i0 + 1
    decls = []
    while i < len(s):
        c = s[i]
        if c in "\"'":
            j = i + 1
            while s[j] != c:
                j += 2 if s[j] == "\\" else 1
            if depth == 1:
                buf.append(s[i:j + 1])
            i = j + 1
            continue
        if c == "{":
            if depth == 1:
                decls.append(("{", "".join(buf)))
                buf = []
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 1:
                buf = []
            if depth == 0:
                break
        elif c == ";" and depth == 1:
            decls.append((";", "".join(buf)))
            buf = []
        elif depth == 1:
            buf.append(c)
        i += 1
    for ket, h in decls:
        h = " ".join(h.split())
        if not h:
            continue
        anns, rest = tach_chu_thich_spring(h)
        rest = " ".join(rest.split())
        anns = [" ".join(a.split()) for a in anns]
        if re.search(r"\b(class|record|interface|enum)\s+\w+", rest):
            lop["lop_long"].append(rest)
            continue
        # tham số: ngoặc ( đầu tiên ở mức ngoài (không nằm sau dấu =)
        eq = rest.find("=")
        par = rest.find("(")
        if par != -1 and (eq == -1 or par < eq):
            truoc, sau = rest[:par].split(), rest[par + 1:]
            d, k = 1, 0
            while d:
                d += {"(": 1, ")": -1}.get(sau[k], 0)
                k += 1
            ts_text, duoi = sau[:k - 1], sau[k:].strip()
            mods = [t for t in truoc if t in MOD]
            khac = [t for t in truoc if t not in MOD]
            ten = khac[-1]
            kieu_tra = " ".join(khac[:-1]) or None
            pv = next((PHAM_VI[t] for t in mods if t in PHAM_VI), "~")
            # đọc lại danh sách tham số từ khai báo gốc h (còn @RequestParam, @PathVariable, @RequestBody)
            j0 = re.search(r"\b" + re.escape(ten) + r"\s*\(", h).end()
            d, k = 1, j0
            while d:
                d += {"(": 1, ")": -1}.get(h[k], 0)
                k += 1
            ts_goc = h[j0:k - 1]
            tham_so = [doc_tham_so(p) for p in tach_cap(ts_goc)] if ts_goc.strip() else []
            anns = [x for x in anns if not re.match(r"@(RequestParam|PathVariable|RequestBody)\b", x)]
            mt = {"ten": ten, "pham_vi": pv, "static": "static" in mods, "abstract": "abstract" in mods,
                  "tham_so": tham_so, "tra_ve": kieu_tra, "chu_thich": anns,
                  "nem": duoi[len("throws"):].strip() if duoi.startswith("throws") else None}
            for a in anns:
                hm = re.match(r'@(Get|Post|Put|Delete)Mapping\("([^"]*)"\)', a)
                if hm:
                    mt["http"] = f"{hm.group(1).upper()} {hm.group(2)}"
            (lop["ham_dung"] if kieu_tra is None and ten == lop["ten"] else lop["phuong_thuc"]).append(mt)
        else:
            khai = rest.split("=")[0].split()
            if len(khai) < 2:
                khong_nhan.append(f"{lop['tep']}: {h[:120]}")
                continue
            mods = [t for t in khai if t in MOD]
            khac = [t for t in khai if t not in MOD]
            lop["thuoc_tinh"].append({"ten": khac[-1], "kieu": " ".join(khac[:-1]),
                                      "pham_vi": next((PHAM_VI[t] for t in mods if t in PHAM_VI), "~"),
                                      "static": "static" in mods, "final": "final" in mods,
                                      "gia_tri": rest.split("=", 1)[1].strip() if "=" in rest and "static" in mods else None,
                                      "chu_thich": anns})
    return lop


def quan_he(lops):
    ten_lop = {l["ten"] for l in lops}
    for l in lops:
        def lop_trong(kieu):
            return sorted({t for t in re.findall(r"\w+", kieu or "") if t in ten_lop and t != l["ten"]})
        l["quan_he"] = {
            "ke_thua": l["ke_thua"],
            "thuoc_tinh_kieu_lop": {a["ten"]: lop_trong(a["kieu"]) for a in l["thuoc_tinh"] if lop_trong(a["kieu"])},
            "nhan_qua_ham_dung": sorted({c for h in l["ham_dung"] for p in h["tham_so"] for c in lop_trong(p["kieu"])}),
            "dung_trong_phuong_thuc": sorted({c for m in l["phuong_thuc"] if m["pham_vi"] != "-"
                                              for c in lop_trong(" ".join([m["tra_ve"] or ""] +
                                                                          [p["kieu"] for p in m["tham_so"]]))}),
        }


# ---------------------------------------------------------------------------------------------------------- TypeScript
def khop_ngoac(s, i, mo="{", dong="}"):
    d = 0
    for k in range(i, len(s)):
        if s[k] == mo:
            d += 1
        elif s[k] == dong:
            d -= 1
            if d == 0:
                return k
    raise ValueError("không khớp ngoặc")


def doc_kieu_ts(path):
    s = path.read_text(encoding="utf-8")
    kieu = []
    for m in re.finditer(r"export type (\w+) =\s*", s):
        j = m.end()
        if s[j] == "{":
            k = khop_ngoac(s, j)
            than = s[j + 1:k]
            than = re.sub(r"/\*\*.*?\*/|//[^\n]*", "", than, flags=re.S)
            truong = []
            for p in tach_cap(than, ";"):
                p = " ".join(p.split())
                if not p:
                    continue
                for p2 in tach_cap(p, ","):   # trường viết trên một dòng cách nhau dấu ; hoặc ,
                    if ":" in p2:
                        t, kk = p2.split(":", 1)
                        truong.append({"ten": t.strip().rstrip("?"), "kieu": kk.strip(),
                                       "khong_bat_buoc": t.strip().endswith("?")})
            kieu.append({"ten": m.group(1), "truong": truong})
        else:
            k = s.index(";", j)
            kieu.append({"ten": m.group(1), "bi_danh": " ".join(s[j:k].split())})
    return kieu


def doc_service_ts(path):
    s = path.read_text(encoding="utf-8")
    ham = []
    for m in re.finditer(r"export (async )?function (\w+)(<[^>]*>)?\((.*?)\)\s*:\s*([^{]+?)\s*\{", s, re.S):
        k = khop_ngoac(s, m.end() - 1)
        than = s[m.end():k]
        api = [u for _, u in re.findall(r"goiApi<[^>]*>\(\s*([`\"])(.*?)\1", than)]
        meth = re.search(r'method:\s*"(\w+)"', than)
        ham.append({"ten": m.group(2), "tham_so": " ".join(m.group(4).split()), "tra_ve": " ".join(m.group(5).split()),
                    "goi": [f"{meth.group(1) if meth else 'GET'} {u}" for u in api]})
    hang = [{"ten": m.group(1), "gia_tri": " ".join(m.group(2).split())[:120]}
            for m in re.finditer(r"^(?:export )?const (\w+)(?::[^=]+)? = ([^\n]+)", s, re.M)]
    lop = re.findall(r"export class (\w+)(?: extends (\w+))?", s)
    return {"tep": str(path.relative_to(ROOT)).replace("\\", "/"), "ham": ham, "hang": hang,
            "lop": [{"ten": a, "ke_thua": b or None} for a, b in lop]}


def doc_man_hinh(path):
    s = path.read_text(encoding="utf-8")
    s_khong_cmt = re.sub(r"/\*.*?\*/|//[^\n]*", "", s, flags=re.S)
    m = re.search(r"export default function (\w+)\((.*?)\)\s*\{", s_khong_cmt, re.S)
    ten, props_txt = m.group(1), " ".join(m.group(2).split())
    props = None
    pm = re.match(r"\{(.*)\}\s*:\s*(.*)", props_txt)
    if pm:
        kieu_props = pm.group(2).strip()
        if kieu_props.startswith("{"):
            props = [{"ten": t.split(":", 1)[0].strip(), "kieu": t.split(":", 1)[1].strip()}
                     for t in tach_cap(kieu_props[1:-1], ";") if ":" in t]
        else:
            tm = re.search(r"type " + re.escape(kieu_props) + r" = \{(.*?)\};", s_khong_cmt, re.S)
            props = [{"ten": t.split(":", 1)[0].strip(), "kieu": " ".join(t.split(":", 1)[1].split())}
                     for t in tach_cap(tm.group(1), ";") if ":" in t] if tm else props_txt
    k = khop_ngoac(s_khong_cmt, m.end() - 1)
    than = s_khong_cmt[m.end():k]

    def suy_kieu(b, c):
        if b:
            return b
        c = c.strip()
        return "string" if c.startswith(("\"", "'", "`")) else "boolean" if c in ("true", "false") else \
            "number" if re.fullmatch(r"-?\d+(\.\d+)?", c) else "(không ghi kiểu)"
    trang_thai = [{"ten": a, "kieu": suy_kieu(b, c), "dau": " ".join(c.split())}
                  for a, b, c in re.findall(r"const \[(\w+), set\w+\] = useState(?:<(.+?)>)?\((.*?)\);", than)]
    ham_trong = sorted(set(re.findall(r"const (\w+) = (?:useCallback\()?(?:async\s*)?\([^()]*\)\s*(?::[^=]+)?=>", than)
                           + re.findall(r"function (\w+)\(", than)))
    ham_rieng = [x for x in re.findall(r"^function (\w+)\(", s, re.M)]
    imp_sv = {}
    for names, mod in re.findall(r'import \{([^}]*)\} from "\.\./services/(\w+)"', s):
        for n in names.split(","):
            n = n.strip()
            if n and not n.startswith("type "):
                imp_sv[n] = mod
    goi_sv = sorted(f"{imp_sv[n]}.{n}" for n in imp_sv if re.search(r"\b" + n + r"\(", s) and mod != "kieu")
    mo = sorted(set(re.findall(r"(moManHinh|moLaiTuDau)\(<(\w+)", s)))
    tp = list(dict.fromkeys(re.findall(r'data-tp="(\w+)"', s)))
    tieu_de = re.findall(r'tieuDe="([^"]+)"', s) or re.findall(r"tieuDe=\{`([^`]+)`\}", s)
    return {"ten": ten, "tep": str(path.relative_to(ROOT)).replace("\\", "/"), "props": props, "trang_thai": trang_thai,
            "ham_trong": ham_trong, "thanh_phan_phu_cung_tep": ham_rieng, "goi_service": goi_sv,
            "mo_man_hinh": [f"{a}({b})" for a, b in mo], "data_tp": tp, "tieu_de": tieu_de}


# --------------------------------------------------------------------------------------------------------------- ghi md
def ec(x):
    """Thoát dấu | trong ô bảng markdown (kiểu TypeScript như `string | null`)."""
    return (x or "").replace("|", "\\|")


def md_java(l):
    o = [f"#### `{l['ten']}` ({l['tep']})", ""]
    if l["vai_tro"]:
        o.append(f"Vai trò (chú thích đầu lớp): {l['vai_tro']}")
        o.append("")
    o.append(f"Khai báo: `{l['khai_bao']}`" + (f"; chú thích Spring: {', '.join('`'+a+'`' for a in l['chu_thich'])}"
                                                   if l["chu_thich"] else ""))
    o.append("")
    if l["thuoc_tinh"]:
        o += ["| Thuộc tính | Kiểu | Phạm vi |", "|---|---|---|"]
        for a in l["thuoc_tinh"]:
            pv = a["pham_vi"] + (" static" if a["static"] else "") + (" final" if a["final"] else "")
            gt = f" = `{a['gia_tri']}`" if a["gia_tri"] and len(a["gia_tri"]) < 60 else ""
            o.append(f"| `{a['ten']}`{ec(gt)} | `{ec(a['kieu'])}` | {pv} |")
        o.append("")
    ms = l["ham_dung"] + l["phuong_thuc"]
    if ms:
        o += ["| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |", "|---|---|---|---|---|"]
        for mt in ms:
            ts = ", ".join(f"{p['ten']}: `{ec(p['kieu'])}`" + (f" [{p['http']}]" if p["http"] else "")
                           for p in mt["tham_so"])
            tra = f"`{ec(mt['tra_ve'])}`" if mt["tra_ve"] else "(hàm dựng)"
            pv = mt["pham_vi"] + (" static" if mt["static"] else "") + (" abstract" if mt["abstract"] else "")
            o.append(f"| `{mt['ten']}` | {ts or '—'} | {tra} | {pv} | {mt.get('http', '')} |")
        o.append("")
    if l["lop_long"]:
        o.append("Lớp lồng: " + "; ".join(f"`{x}`" for x in l["lop_long"]))
        o.append("")
    q = l["quan_he"]
    qh = []
    if q["ke_thua"]:
        qh.append(f"kế thừa `{q['ke_thua']}`")
    if q["thuoc_tinh_kieu_lop"]:
        qh.append("có thuộc tính kiểu lớp của dự án: " + ", ".join(
            f"`{k}` → {', '.join(v)}" for k, v in q["thuoc_tinh_kieu_lop"].items()))
    if q["nhan_qua_ham_dung"]:
        qh.append("nhận qua hàm dựng (Spring tiêm): " + ", ".join(q["nhan_qua_ham_dung"]))
    if q["dung_trong_phuong_thuc"]:
        qh.append("dùng trong tham số / kiểu trả về: " + ", ".join(q["dung_trong_phuong_thuc"]))
    o.append("Quan hệ: " + ("; ".join(qh) if qh else "không có với lớp khác của dự án"))
    o.append("")
    return o


def md_man_hinh(v):
    o = [f"#### `{v['ten']}` ({v['tep']})", ""]
    if v["tieu_de"]:
        o.append(f"Tiêu đề màn hình: {', '.join('“'+t+'”' for t in v['tieu_de'])}")
    if isinstance(v["props"], list):
        o.append("Thuộc tính truyền vào (props): " + (", ".join(f"`{p['ten']}: {p['kieu']}`" for p in v["props"])
                                                    or "không có"))
    else:
        o.append(f"Thuộc tính truyền vào (props): `{v['props'] or 'không có'}`")
    o.append("Trạng thái (useState): " + (", ".join(f"`{t['ten']}: {t['kieu']}` (đầu `{t['dau']}`)"
                                                    for t in v["trang_thai"]) or "không có"))
    o.append("Hàm bên trong: " + (", ".join(f"`{h}`" for h in v["ham_trong"]) or "không có"))
    if v["thanh_phan_phu_cung_tep"]:
        o.append("Hàm / thành phần phụ cùng tệp: " + ", ".join(f"`{h}`" for h in v["thanh_phan_phu_cung_tep"]))
    o.append("Thành phần (data-tp): " + (", ".join(f"`{t}`" for t in v["data_tp"]) or "không có"))
    o.append("Gọi service: " + (", ".join(f"`{g}`" for g in v["goi_service"]) or "không gọi"))
    o.append("Mở màn hình: " + (", ".join(f"`{g}`" for g in v["mo_man_hinh"]) or "không mở"))
    o.append("")
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    out = ROOT / "results/thiet_ke" / f"liet_ke_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    commit, dirty = git("rev-parse", "HEAD"), bool(git("status", "--porcelain", "--", "backend/src", "frontend/src"))
    sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    log = [f"liet_ke_thiet_ke | {datetime.now():%Y-%m-%d %H:%M:%S} | commit {commit} | backend/src, frontend/src có "
           f"sửa chưa commit: {dirty} | script sha256 {sha}"]
    khong_nhan = []

    java = sorted(JAVA_DIR.rglob("*.java"))
    lops = [doc_lop_java(p, khong_nhan) for p in java]
    quan_he(lops)
    views = [doc_man_hinh(p) for p in sorted((FE_DIR / "view").glob("*.tsx"))]
    chung = [doc_man_hinh(p) for p in sorted((FE_DIR / "chung").glob("*.tsx"))]
    services = [doc_service_ts(p) for p in sorted((FE_DIR / "services").glob("*.ts")) if p.name != "kieu.ts"]
    kieu = doc_kieu_ts(FE_DIR / "services/kieu.ts")
    tep_git = git("ls-files", "backend/src/main", "frontend/src", "frontend/index.html", "frontend/package.json",
                  "backend/pom.xml", "run_demo.ps1").splitlines()

    goi_thu_tu = ["model", "dao", "controller", "common", "config", "camerastore"]
    o = [f"# Thiết kế thật của mã nguồn (sinh tự động)", "",
         f"Sinh bởi `tools/thiet_ke/liet_ke_thiet_ke.py` lần `{a.label}`, commit `{commit[:7]}`"
         f"{' (có sửa chưa commit)' if dirty else ''}. Không sửa tay. Phạm vi: + public, # protected, - private, "
         f"~ trong gói. Getter / setter của lớp model liệt kê đủ vì quyển cần.", ""]
    o += ["## 1. Lớp Java (backend)", ""]
    for g in goi_thu_tu:
        ds = [l for l in lops if l["goi"] == g]
        if ds:
            o += [f"### Gói `{g}` ({len(ds)} lớp)", ""]
            for l in ds:
                o += md_java(l)
    o += ["## 2. Giao diện React (frontend)", "", f"### Màn hình `view/` ({len(views)} lớp GD…)", ""]
    for v in views:
        o += md_man_hinh(v)
    o += [f"### Thành phần chung `chung/` (.tsx)", ""]
    for v in chung:
        o += md_man_hinh(v)
    o += ["### Service phía giao diện `services/`", ""]
    for sv in services:
        o += [f"#### `{sv['tep']}`", ""]
        if sv["lop"]:
            o.append("Lớp: " + ", ".join(f"`{x['ten']}`" + (f" kế thừa `{x['ke_thua']}`" if x["ke_thua"] else "")
                                       for x in sv["lop"]))
            o.append("")
        if sv["ham"]:
            o += ["| Hàm | Tham số | Trả về | Gọi điểm cuối |", "|---|---|---|---|"]
            for h in sv["ham"]:
                o.append(f"| `{h['ten']}` | `{ec(h['tham_so']) or '—'}` | `{ec(h['tra_ve'])}` | "
                         f"{', '.join('`'+x+'`' for x in h['goi']) or '—'} |")
            o.append("")
    o += ["### Kiểu dữ liệu `services/kieu.ts`", ""]
    for k in kieu:
        if "truong" in k:
            o.append(f"- `{k['ten']}`: " + ", ".join(f"`{t['ten']}{'?' if t['khong_bat_buoc'] else ''}: {t['kieu']}`"
                                                     for t in k["truong"]))
        else:
            o.append(f"- `{k['ten']}` = `{k['bi_danh']}`")
    o += ["", "## 3. Cây thư mục mã nguồn (tệp trong git)", "", "```"]
    cay = {}
    for t in tep_git:
        node = cay
        for phan in t.split("/"):
            node = node.setdefault(phan, {})

    def ve(node, tien_to=""):
        ten = sorted(node, key=lambda x: (not node[x], x))
        for i, n in enumerate(ten):
            cuoi = i == len(ten) - 1
            o.append(f"{tien_to}{'└── ' if cuoi else '├── '}{n}{'/' if node[n] else ''}")
            if node[n]:
                ve(node[n], tien_to + ("    " if cuoi else "│   "))
    ve(cay)
    o += ["```", ""]

    (out / "thiet_ke.md").write_text("\n".join(o) + "\n", encoding="utf-8")
    (out / "thiet_ke.json").write_text(json.dumps({"commit": commit, "dirty": dirty, "java": lops, "views": views,
                                                   "chung": chung, "services": services, "kieu": kieu,
                                                   "tep_git": tep_git}, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    dem = {g: sum(l["goi"] == g for l in lops) for g in goi_thu_tu}
    log.append(f"lớp Java: {len(lops)} {dem}; thuộc tính {sum(len(l['thuoc_tinh']) for l in lops)}, phương thức "
               f"{sum(len(l['phuong_thuc']) for l in lops)}, hàm dựng {sum(len(l['ham_dung']) for l in lops)}")
    log.append(f"màn hình GD: {len(views)} {[v['ten'] for v in views]}; thành phần chung .tsx {len(chung)}; service "
               f"{len(services)} tệp, {sum(len(s['ham']) for s in services)} hàm xuất; kiểu trong kieu.ts {len(kieu)}")
    log.append(f"tệp trong cây: {len(tep_git)}")
    log.append(f"không nhận ({len(khong_nhan)}): {khong_nhan}")
    (out / f"liet_ke_{datetime.now():%Y%m%d_%H%M%S}.log").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))
    print(f"-> {out}")
    sys.exit(0 if not khong_nhan else 1)


if __name__ == "__main__":
    main()
