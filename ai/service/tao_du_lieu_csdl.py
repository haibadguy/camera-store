"""
tao_du_lieu_csdl.py -- Dữ liệu cho CSDL H2 của Spring Boot: 6 bảng tblThanhVien, tblSanPham, tblMucDichChup,
tblPhuHopMucDich, tblDanhGia, tblTuongThich (thiết kế CSDL, quyết định điều phối 15/12 mục 4.5). Viết 15/12/2026.

CHỈ ĐỌC dữ liệu đã có, đúng các file mà Recommendation Service (core.py) đọc và đúng cách đọc của nó, rồi xuất CSV:
  - trước hết gọi kiem_goi.kiem(): các file dữ liệu repo phải trùng nội dung bản trong Gói mô hình (như lúc dịch vụ khởi động);
  - bảng mã người dùng / sản phẩm, train / val / test: common_05 (như core.py);
  - thuộc tính sản phẩm, tiêu cự, khẩu độ, nhãn mục đích: eval_cakg.PathContext (như core.item_info);
  - mức tương thích và luật của một ô: 03_mount_compat.Rules trên ai/config/mount_rules.toml (như core._level), đối chiếu
    với compat_pairs.csv, compatibility_matrix.npz, unknown_mask.npz và các cạnh M = 1 của đồ thị (CvrContext).

Ô của ma trận M không có trong compat_pairs.csv: 03_mount_compat.py ghi vào compat_pairs.csv MỌI cặp (thân 1 ngàm, ống 1
ngàm) có mức khác "incompatible" (dòng `if lev != "incompatible": w.writerow(...)`), nên ô vắng mặt có mức "incompatible".
Luật của ô đó không được lưu ở đâu, nên script tính lại bằng Rules.level (rule_id rỗng = không luật nào khớp, mức mặc định)
và dừng nếu Rules.level cho ô vắng mặt một mức khác "incompatible".

Bảng đánh giá cần số sao và thời điểm, không có trong train/val/test.txt. Nguồn: camera_interactions_k5.csv (đầu ra
01_filter_camera_domain.py, mỗi cặp người–sản phẩm một dòng). Chỉ dùng khi (1) qua user_map.json, item_map.json tập cặp trùng
đúng train ∪ val ∪ test và (2) chia lại theo đúng mã của 02_split_time_aware.py ra đúng ba file. Không trùng thì dừng.

Ví dụ: người dùng 409 có 5 sản phẩm trong camera_interactions_k5.csv; sắp theo timestamp như 02, ba cái đầu là train
(155, 1138, 9022), cái kế cuối là val (6726), cái cuối là test (21410) -> 5 dòng tblDanhGia (idThanhVien = 409, id 3606..3610),
mỗi dòng giữ số sao và thời điểm gốc. (Sửa 15/12/2026: bản đầu ghi nhầm "6 sản phẩm, bốn cái đầu là train"; chỉ sửa chú
thích này, cách tính không đổi.)

Chạy (từ thư mục gốc repo):
  ai\\.venv\\Scripts\\python.exe ai/service/tao_du_lieu_csdl.py --mat-khau-bam "<chuỗi BCrypt>" ^
      --out-dir results/csdl/du_lieu_csdl_v1 --log results/csdl/tao_du_lieu_csdl_20261215_lan1.txt
Không ghi đè: --out-dir hoặc --log đã có thì dừng.
"""

import argparse
import csv
import datetime as dt
import hashlib
import importlib
import json
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import load_npz

SERVICE = Path(__file__).resolve().parent
sys.path.insert(0, str(SERVICE.parent / "pipeline"))
sys.path.insert(0, str(SERVICE))
import common_05 as C    # noqa: E402
import eval_cakg as EC   # noqa: E402
import kiem_goi as KG    # noqa: E402

M03 = importlib.import_module("03_mount_compat")

ROOT = C.ROOT
KGD = C.DATA_DIR / "kg"
PROC = C.DATA_DIR / "processed"
RULES_TOML = ROOT / "ai" / "config" / "mount_rules.toml"
INTER_CSV = PROC / "camera_interactions_k5.csv"
NGUON_GOC_INTER = r"E:\DATN\camera-store\ai\data\processed\camera_interactions_k5.csv"   # chỉ để ghi log: nơi chép sang

# Số đã báo trong quyển (E:\DATN\baocao\do_an\chuong_2.md: mục 2.2.1 dòng 676, Bảng 2.3 dòng 95-100, dòng 85).
# Chỉ dùng để ĐỐI CHIẾU với số script đếm được; mọi số ghi vào CSV đều đếm từ dữ liệu.
QUYEN = {
    "so_nguoi_dung": 67661, "so_san_pham": 27940, "so_tuong_tac": 595515, "so_o_M": 554721,
    "so_than_M": 537, "so_ong_M": 1033,
    "muc": {"compatible_with": 70472, "crops_sensor": 2248, "requires_adapter": 16301, "incompatible": 459854,
            "unknown": 5846},
    "loai": {"phu_kien": 24301, "khac": 1757, "ong": 1339, "than": 543},
}
# Số kỳ vọng trong quyết định điều phối 15/12 mục 4.5, ghi là [Suy luận]; không có trong quyển.
DIEU_PHOI = {"so_canh_phu_hop_muc_dich": 1080}

BCRYPT = re.compile(r"^\$2[aby]\$\d\d\$[./A-Za-z0-9]{53}$")

LINES = []


def log(msg=""):
    print(msg, flush=True)
    LINES.append(str(msg))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def dung(msg):
    log(f"DỪNG: {msg}")
    raise SystemExit(1)


def ghi_csv(path, cols, rows):
    """None -> ô rỗng không ngoặc (H2 đọc là NULL); chuỗi rỗng "" -> "" có ngoặc (H2 đọc là chuỗi rỗng)."""
    n = 0
    with open(path, "x", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_NOTNULL, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow(r)
            n += 1
    return n


def so(x):
    """Số thực ghi ra CSV bằng repr (vd 5.6, 55.0): H2 DOUBLE đọc lại đúng giá trị Python đã có."""
    return None if x is None else repr(float(x))


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--mat-khau-bam", required=True, help="chuỗi BCrypt của mật khẩu demo chung (băm một lần)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    a = ap.parse_args()
    out, logp = ROOT / a.out_dir, ROOT / a.log
    if out.exists() or logp.exists():
        sys.exit(f"DỪNG: {out} hoặc {logp} đã có (không ghi đè).")
    if not BCRYPT.match(a.mat_khau_bam):
        sys.exit("DỪNG: --mat-khau-bam không phải chuỗi BCrypt")
    t0 = time.time()
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        bran = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True).stdout.strip()
        try:
            run(a, out, commit, bran)
        except SystemExit:
            raise
        except Exception as e:     # lỗi bất ngờ: vẫn ghi log
            log(f"LỖI: {type(e).__name__}: {e}")
            raise
        log(f"\nxong sau {time.time() - t0:.1f}s")
    finally:
        logp.parent.mkdir(parents=True, exist_ok=True)
        with open(logp, "x", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(LINES) + "\n")
        print(f"-> log {logp}")


def run(a, out, commit, bran):
    log("=" * 70)
    log("TẠO DỮ LIỆU CSDL H2 (6 bảng) TỪ DỮ LIỆU CỦA RECOMMENDATION SERVICE")
    log("=" * 70)
    log(f"ngày chạy {dt.datetime.now().isoformat(timespec='seconds')} | nhánh {bran} | commit {commit}")
    log(f"pandas {pd.__version__}, numpy {np.__version__}, python {sys.version.split()[0]}")

    # -- 0. dữ liệu repo trùng Gói mô hình (như dịch vụ lúc khởi động) -------------------------------------------
    log("\n[0] kiểm dữ liệu repo trùng Gói mô hình (kiem_goi.kiem, như RecommenderCore)")
    KG.kiem(ROOT / a.emb_dir, log)

    nguon = [PROC / "user_map.json", PROC / "item_map.json", PROC / "train.txt", PROC / "val.txt", PROC / "test.txt",
             INTER_CSV, KGD / "item_attributes.csv", KGD / "kg_edges_suitable_for.csv",
             KGD / "kg_edges_has_spec_focal_range.csv", KGD / "kg_edges_has_spec_aperture_class.csv",
             KGD / "kg_edges_has_spec_mount.csv", KGD / "kg_edges_compatible_with.csv", KGD / "kg_edges_crops_sensor.csv",
             KGD / "compat_pairs.csv", KGD / "body_index.json", KGD / "lens_index.json", KGD / "unknown_mask.npz",
             KGD / "compatibility_matrix.npz", KGD / "mount_compat_stats.json", KGD / "kg_node_index.json", RULES_TOML]
    log("\n[1] sha256 từng file nguồn (byte)")
    sha_nguon = {}
    for p in nguon:
        sha_nguon[str(p.relative_to(ROOT)).replace("\\", "/")] = s = sha256(p)
        log(f"  {s}  {p.stat().st_size:>11,} B  {p.relative_to(ROOT)}")
    log(f"  camera_interactions_k5.csv chép từ {NGUON_GOC_INTER} (chỉ đọc bên đó); sha256 bản gốc: "
        f"{sha256(NGUON_GOC_INTER) if Path(NGUON_GOC_INTER).exists() else 'KHÔNG THẤY'}")

    user_map = json.load(open(PROC / "user_map.json", encoding="utf-8"))
    item_map = json.load(open(PROC / "item_map.json", encoding="utf-8"))
    NU, NI = C.N_USERS, C.N_ITEMS
    assert NU == len(user_map) and NI == len(item_map)
    assert sorted(user_map.values()) == list(range(NU)) and sorted(item_map.values()) == list(range(NI))
    train_lines = {int(l.split()[0]): [int(x) for x in l.split()[1:]]
                   for l in open(PROC / "train.txt", encoding="utf-8") if l.strip()}
    val, test = C.load_pos("val"), C.load_pos("test")
    train = C.load_train()
    assert set(train_lines) == set(train) == set(val) == set(test) == set(range(NU))

    # -- 2. tập tương tác: kiểm camera_interactions_k5.csv ----------------------------------------------------
    log("\n[2] camera_interactions_k5.csv: kiểm (1) tập cặp trùng train ∪ val ∪ test, (2) chia lại đúng 02_split")
    df = pd.read_csv(INTER_CSV)
    log(f"  {len(df):,} dòng, cột {list(df.columns)}")
    if list(df.columns) != ["user_id", "parent_asin", "rating", "timestamp"]:
        dung("cột không như 01_filter_camera_domain.py ghi")
    # (2a) bảng mã: đúng cách của 02 (sorted unique)
    uu = sorted(df["user_id"].unique())
    ii = sorted(df["parent_asin"].unique())
    u2i = {u: k for k, u in enumerate(uu)}
    i2i = {x: k for k, x in enumerate(ii)}
    if u2i != user_map or i2i != item_map:
        dung("bảng mã dựng lại từ camera_interactions_k5.csv khác user_map.json / item_map.json")
    log(f"  bảng mã dựng lại (sorted unique như 02) trùng user_map.json ({len(u2i):,}) và item_map.json ({len(i2i):,})")
    df["uid"] = df["user_id"].map(u2i)
    df["iid"] = df["parent_asin"].map(i2i)
    # (1) tập cặp
    pairs_csv = set(zip(df["uid"].tolist(), df["iid"].tolist()))
    pairs_split = {(u, i) for u, s in train.items() for i in s} | {(u, i) for u, i in val.items()} \
        | {(u, i) for u, i in test.items()}
    n_train = sum(len(s) for s in train.values())
    log(f"  cặp trong CSV: {len(pairs_csv):,} (dòng {len(df):,}, trùng cặp {len(df) - len(pairs_csv):,}) | "
        f"train ∪ val ∪ test: {len(pairs_split):,} (train {n_train:,} + val {len(val):,} + test {len(test):,})")
    if len(pairs_csv) != len(df):
        dung("camera_interactions_k5.csv có cặp người–sản phẩm lặp")
    if pairs_csv != pairs_split:
        dung(f"tập cặp khác train ∪ val ∪ test: chỉ CSV {len(pairs_csv - pairs_split):,}, "
             f"chỉ split {len(pairs_split - pairs_csv):,}")
    log("  (1) ĐẠT: tập cặp trùng đúng train ∪ val ∪ test")
    # (2b) chia lại bằng đúng mã của 02_split_time_aware.py
    hist = {}
    for uid, group in df.groupby("uid"):
        hist[uid] = group.sort_values(by="timestamp")["iid"].tolist()
    sai = [u for u in range(NU) if hist[u][:-2] != train_lines[u] or hist[u][-2] != val[u] or hist[u][-1] != test[u]]
    if sai:
        dung(f"chia lại theo 02 khác train/val/test ở {len(sai):,} người (vd {sai[:5]})")
    log(f"  (2) ĐẠT: chia lại theo 02 (groupby uid, sort_values timestamp, [:-2] / [-2] / [-1]) ra đúng train.txt "
        f"(cả thứ tự trong dòng), val.txt, test.txt ở {NU:,}/{NU:,} người")
    rv = sorted(df["rating"].unique().tolist())
    log(f"  số sao có trong dữ liệu: {rv}")
    if not all(float(r).is_integer() and 1 <= r <= 5 for r in rv):
        dung("số sao không phải số nguyên 1..5")

    # -- 3. tblThanhVien ------------------------------------------------------------------------------------
    out.mkdir(parents=True)
    log(f"\n[3] xuất CSV vào {out.relative_to(ROOT)}")
    n = {}
    n["tblThanhVien"] = ghi_csv(out / "tblThanhVien.csv", ["id", "tenDangNhap", "matKhau"],
                                ([u, f"tv{u}", a.mat_khau_bam] for u in range(NU)))

    # -- 4. tblSanPham, tblMucDichChup, tblPhuHopMucDich ------------------------------------------------------
    item_type = C.load_item_type()
    p = EC.PathContext(train, item_type)
    attrs = p.attrs
    assert sorted(attrs) == list(range(NI))
    loai_cnt = Counter(attrs[i]["item_type"] for i in range(NI))

    def rg(v):     # như core._range
        if v is None:
            return None, None
        lo = float(v[0])
        return lo, (float(v[1]) if v[1] else lo)

    rows, focal_type, ap_type = [], Counter(), Counter()
    rong = Counter()
    for i in range(NI):
        r = attrs[i]
        if item_map.get(r["parent_asin"]) != i:
            dung(f"item_attributes iid {i} khác item_map")
        f1, f2 = rg(p.focal.get(i))
        a1, a2 = rg(p.aperture.get(i))
        if f1 is not None:
            focal_type[r["item_type"]] += 1
        if a1 is not None:
            ap_type[r["item_type"]] += 1
        for k in ("title", "categories", "parent_asin"):
            rong[k] += r[k] == ""
        rows.append([i, r["parent_asin"], r["title"], r["item_type"], r["mount"] or None, r["khung"] or None,
                     str(r["may_phim"] == "True").lower(), str(r["uncertain"] == "True").lower(),
                     r["mount_source"] or None, r["categories"], so(f1), so(f2), so(a1), so(a2)])
    log(f"  tblSanPham: loại {dict(loai_cnt)} | có tiêu cự theo loại {dict(focal_type)} | có khẩu độ theo loại "
        f"{dict(ap_type)} | chuỗi rỗng: {dict(rong)}")
    n["tblSanPham"] = ghi_csv(out / "tblSanPham.csv",
                              ["id", "asin", "ten", "loai", "ngam", "khoCamBien", "laMayPhim", "ngamKhongChac",
                               "nguonNgam", "danhMuc", "tieuCuNhoNhat", "tieuCuLonNhat", "khauDoTaiTieuCuNhoNhat",
                               "khauDoTaiTieuCuLonNhat"], rows)

    order = json.load(open(KGD / "kg_node_index.json", encoding="utf-8"))["usecase"]
    assert list(order) == list(EC.USECASE_VI), (order, list(EC.USECASE_VI))
    md = {c: k for k, c in enumerate(order)}
    n["tblMucDichChup"] = ghi_csv(out / "tblMucDichChup.csv", ["id", "ma", "ten"],
                                  ([k, c, EC.USECASE_VI[c]] for k, c in enumerate(order)))
    suit_rows, suit_type, k = [], Counter(), 0
    with open(KGD / "kg_edges_suitable_for.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):          # đúng thứ tự file, như PathContext.suit
            k += 1
            suit_rows.append([k, int(r["iid"]), md[r["usecase"]]])
            suit_type[attrs[int(r["iid"])]["item_type"]] += 1
    lai = {}
    for _, i, c in suit_rows:
        lai.setdefault(i, []).append(order[c])
    assert lai == dict(p.suit), "thứ tự nhãn dựng lại khác PathContext.suit"
    log(f"  tblPhuHopMucDich: {len(suit_rows):,} cạnh suitable_for, loại sản phẩm {dict(suit_type)}, "
        f"{len(lai):,} sản phẩm có nhãn")
    n["tblPhuHopMucDich"] = ghi_csv(out / "tblPhuHopMucDich.csv", ["id", "idOngKinh", "idMucDichChup"], suit_rows)

    # -- 5. tblDanhGia: theo người, trong người theo thứ tự chia của 02 (train theo thời gian, rồi val, test) ----
    rt = {(u, i): (int(r), int(t)) for u, i, r, t in zip(df["uid"].tolist(), df["iid"].tolist(),
                                                           df["rating"].tolist(), df["timestamp"].tolist())}

    def ts(ms):
        return dt.datetime.fromtimestamp(ms / 1000, tz=dt.timezone.utc).isoformat(sep=" ", timespec="milliseconds")

    def dg_rows():
        k = 0
        for u in range(NU):
            for i in hist[u]:
                k += 1
                r, t = rt[(u, i)]
                yield [k, u, i, r, ts(t)]
    n["tblDanhGia"] = ghi_csv(out / "tblDanhGia.csv", ["id", "idThanhVien", "idSanPham", "soSao", "thoiDiem"],
                              dg_rows())
    sao = Counter(int(x) for x in df["rating"].tolist())
    log(f"  tblDanhGia: số sao {dict(sorted(sao.items()))} | thời điểm {ts(int(df['timestamp'].min()))} .. "
        f"{ts(int(df['timestamp'].max()))} (UTC)")

    # -- 6. tblTuongThich: đủ 537 x 1.033 ô của M -----------------------------------------------------------
    log("\n[4] ma trận tương thích M: mọi ô (thân, ống) với mức và luật")
    b_idx = json.load(open(KGD / "body_index.json", encoding="utf-8"))
    l_idx = json.load(open(KGD / "lens_index.json", encoding="utf-8"))
    bodies = [item_map[s] for s, _ in sorted(b_idx.items(), key=lambda kv: kv[1])]
    lenses = [item_map[s] for s, _ in sorted(l_idx.items(), key=lambda kv: kv[1])]
    assert sorted(b_idx.values()) == list(range(len(bodies))) and sorted(l_idx.values()) == list(range(len(lenses)))
    rules = M03.Rules(RULES_TOML)

    def level(b, l):           # như core._level
        ab, al = attrs[b], attrs[l]
        return rules.level(ab["mount"], ab["khung"] or "khong_ro", al["mount"], al["khung"] or "khong_ro",
                           ab["may_phim"] == "True")

    cp, cp_unc = {}, 0
    with open(KGD / "compat_pairs.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["lens_uncertain"] == "1":
                cp_unc += 1
                continue
            cp[(int(r["body_iid"]), int(r["lens_iid"]))] = (r["level"], r["rule_id"], r["crop_unknown"] == "1")
    bset, lset = set(bodies), set(lenses)
    ngoai = [k for k in cp if k[0] not in bset or k[1] not in lset]
    if ngoai:
        dung(f"{len(ngoai)} dòng compat_pairs.csv (ống chắc chắn) nằm ngoài thân/ống của M")
    ctx = C.load_cvr_context()
    Mz = load_npz(KGD / "compatibility_matrix.npz").tocoo()
    m1_npz = {(bodies[r], lenses[c]) for r, c in zip(Mz.row.tolist(), Mz.col.tolist())}
    if ctx.bodies_in_m != bset or ctx.lenses_in_m != lset:
        dung("thân / ống của M khác CvrContext")

    tt_rows, muc_cnt, luat_cnt, k = [], Counter(), Counter(), 0
    m1, unk, vang = set(), set(), 0
    for b in bodies:
        for l in lenses:
            lev, rid, cu = level(b, l)
            if (b, l) in cp:
                if cp[(b, l)] != (lev, rid, cu):
                    dung(f"ô ({b}, {l}): compat_pairs.csv {cp[(b, l)]} khác Rules.level {(lev, rid, cu)}")
            else:
                vang += 1
                if lev != "incompatible":
                    dung(f"ô ({b}, {l}) không có trong compat_pairs.csv nhưng Rules.level cho mức {lev}")
            k += 1
            tt_rows.append([k, b, l, lev, rid or None])
            muc_cnt[lev] += 1
            luat_cnt[rid or "(không luật nào khớp: mức mặc định)"] += 1
            if lev in M03.DIRECT:
                m1.add((b, l))
            elif lev == "unknown":
                unk.add((b, l))
    log(f"  thân {len(bodies):,} x ống {len(lenses):,} = {len(tt_rows):,} ô | có trong compat_pairs.csv (ống chắc "
        f"chắn) {len(cp):,}, vắng mặt (incompatible, luật tính lại) {vang:,} | dòng ống 'không chắc' bỏ qua {cp_unc:,}")
    log(f"  mức: {dict(muc_cnt.most_common())}")
    log(f"  luật: {dict(luat_cnt.most_common())}")
    chk = [("M = 1 trùng compatibility_matrix.npz", m1 == m1_npz),
           ("M = 1 trùng cạnh compatible_with + crops_sensor (CvrContext.m1)", m1 == ctx.m1),
           ("unknown trùng unknown_mask.npz (CvrContext.unknown)", unk == ctx.unknown)]
    for t, ok in chk:
        log(f"  {'ĐẠT' if ok else 'LỆCH'}: {t} ({len(m1):,} / {len(unk):,})")
        if not ok:
            dung(t)
    n["tblTuongThich"] = ghi_csv(out / "tblTuongThich.csv", ["id", "idThanMay", "idOngKinh", "muc", "maLuat"], tt_rows)

    # -- 7. đối chiếu với số đã báo trong quyển -----------------------------------------------------------
    log("\n[5] số dòng từng bảng và đối chiếu với số đã báo trong quyển")
    for t, v in n.items():
        log(f"  {t:<17} {v:>9,} dòng")
    doi = [("người dùng = tblThanhVien", n["tblThanhVien"], QUYEN["so_nguoi_dung"]),
           ("sản phẩm = tblSanPham", n["tblSanPham"], QUYEN["so_san_pham"]),
           ("tương tác = tblDanhGia", n["tblDanhGia"], QUYEN["so_tuong_tac"]),
           ("ô của M = tblTuongThich", n["tblTuongThich"], QUYEN["so_o_M"]),
           ("thân trong M", len(bodies), QUYEN["so_than_M"]), ("ống trong M", len(lenses), QUYEN["so_ong_M"])]
    doi += [(f"mức {m}", muc_cnt[m], v) for m, v in QUYEN["muc"].items()]
    doi += [(f"loại {t}", loai_cnt[t], v) for t, v in QUYEN["loai"].items()]
    lech = 0
    for t, got, exp in doi:
        ok = got == exp
        lech += not ok
        log(f"  {'ĐẠT' if ok else 'LỆCH'}: {t}: script {got:,} | quyển {exp:,}")
    ok = n["tblPhuHopMucDich"] == DIEU_PHOI["so_canh_phu_hop_muc_dich"]
    log(f"  {'ĐẠT' if ok else 'LỆCH'}: cạnh phù hợp mục đích: script {n['tblPhuHopMucDich']:,} | quyết định điều phối "
        f"(suy luận, không có trong quyển) {DIEU_PHOI['so_canh_phu_hop_muc_dich']:,}")
    lech += not ok

    # -- 8. bảng kê sha256 đầu ra -----------------------------------------------------------------------
    log("\n[6] sha256 file đầu ra")
    ke = {"tao_luc": dt.datetime.now().isoformat(timespec="seconds"), "commit": commit, "nhanh": bran,
          "script": "ai/service/tao_du_lieu_csdl.py", "mat_khau_bam": a.mat_khau_bam,
          "nguon": sha_nguon, "bang": {}}
    for t in n:
        fp = out / f"{t}.csv"
        ke["bang"][t] = {"file": fp.name, "so_dong": n[t], "bytes": fp.stat().st_size, "sha256": sha256(fp)}
        log(f"  {ke['bang'][t]['sha256']}  {fp.stat().st_size:>11,} B  {fp.name}")
    with open(out / "csdl_manifest.json", "x", encoding="utf-8", newline="\n") as f:
        json.dump(ke, f, indent=1, ensure_ascii=False)
    log(f"  -> {(out / 'csdl_manifest.json').relative_to(ROOT)}")
    log(f"\nKẾT QUẢ: {'ĐẠT' if not lech else f'LỆCH {lech} mục'}")
    if lech:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
