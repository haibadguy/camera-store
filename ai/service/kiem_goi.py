"""
kiem_goi.py -- Kiểm dữ liệu dịch vụ đọc trùng Gói mô hình (E8). Viết 11/12/2026.

Dịch vụ nạp vector (embeddings.npz, meta.json) từ Gói mô hình, còn mọi file dữ liệu khác (Tập tương tác, bảng mã, Ma trận
tương thích, Đồ thị tri thức, Bảng thuộc tính, luật) vẫn đọc ở ai/data/..., ai/config/... như trước (không viết lại cách
đọc). File này kiểm các file đó có CÙNG NỘI DUNG với bản trong gói; lệch thì dừng.

"Cùng nội dung" (gói ghi file chữ xuống dòng LF, repo trên Windows là CRLF):
  - .txt, .csv, .toml: so byte sau khi đổi CRLF -> LF;
  - .json: đọc JSON rồi so (vd kg_node_index.json repo 4.346.374 B, gói 4.206.590 B: chỉ khác xuống dòng);
  - .npz: so tên mảng, kiểu, kích thước, giá trị (zip trong npz có ngày giờ nên byte khác dù mảng trùng).
Mỗi file tính một "sha256 nội dung" theo đúng quy tắc trên; so sha256 nội dung của file repo với của file trong gói.

Hai bước:
  1. Lập bảng (một lần, khi có cả thư mục gói):
       ai\\.venv\\Scripts\\python.exe ai/service/kiem_goi.py --goi-dir <out/goi_mo_hinh> --emb-dir results/service/emb_v3_s1_goi
     kiểm sha256 từng file của gói trùng manifest.json, rồi ghi <emb-dir>/goi_noi_dung.json (sha256 byte theo manifest và
     sha256 nội dung của từng file trong RUNTIME). Không ghi đè bảng đã có.
  2. Lúc khởi động (core.RecommenderCore gọi kiem(emb_dir)): đọc goi_noi_dung.json, tính sha256 nội dung của từng file
     repo trong RUNTIME, so; embeddings.npz phải trùng byte manifest; meta.json trùng nội dung. Lệch -> GoiLech (dừng).
Danh sách RUNTIME = 20 file dữ liệu dịch vụ đọc mà gói có bản tương ứng (đo bằng list_runtime_files.py, lần
runtime_files_20261105_lan1: 23 file, trừ embeddings.npz, meta.json kiểm riêng và sony_lens_codes.toml không có trong gói).
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
BANG = "goi_noi_dung.json"

RUNTIME = {f"ai/data/processed/{n}": n for n in ("train.txt", "val.txt", "test.txt", "item_map.json", "user_map.json")}
RUNTIME.update({f"ai/data/kg/{n}": n for n in (
    "body_index.json", "compat_pairs.csv", "item_attributes.csv", "kg_edges_compatible_with.csv",
    "kg_edges_crops_sensor.csv", "kg_edges_has_spec_aperture_class.csv", "kg_edges_has_spec_focal_range.csv",
    "kg_edges_has_spec_mount.csv", "kg_edges_has_spec_sensor_format.csv", "kg_edges_requires_adapter.csv",
    "kg_edges_suitable_for.csv", "kg_node_index.json", "lens_index.json", "unknown_mask.npz")})
RUNTIME["ai/config/mount_rules.toml"] = "mount_rules.toml"
KHONG_CO_TRONG_GOI = ["ai/config/sony_lens_codes.toml"]      # dịch vụ đọc (03_mount_compat.Rules), gói không có


class GoiLech(Exception):
    pass


def sha_byte(b):
    return hashlib.sha256(b).hexdigest()


def sha_noi_dung(p):
    """(sha256 nội dung, cách so) của một file theo quy tắc ở đầu file."""
    p = Path(p)
    if p.suffix == ".npz":
        h = hashlib.sha256()
        with np.load(p, allow_pickle=False) as z:
            for k in sorted(z.files):
                a = np.ascontiguousarray(z[k])
                h.update(f"{k}|{a.dtype.str}|{a.shape}|".encode())
                h.update(a.tobytes())
        return h.hexdigest(), "npz"
    b = p.read_bytes()
    if p.suffix == ".json":
        j = json.loads(b.decode("utf-8"))
        return sha_byte(json.dumps(j, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")), "json"
    if p.suffix in (".txt", ".csv", ".toml"):
        return sha_byte(b.replace(b"\r\n", b"\n")), "lf"
    raise ValueError(f"không biết cách so nội dung: {p}")


def lap_bang(goi_dir, emb_dir, log=print):
    goi_dir, emb_dir = Path(goi_dir), Path(emb_dir)
    man = json.loads((goi_dir / "manifest.json").read_text(encoding="utf-8"))
    files = man["files"]
    sai = [n for n, e in files.items() if sha_byte((goi_dir / n).read_bytes()) != e["sha256"]
           or (goi_dir / n).stat().st_size != e["bytes"]]
    if sai:
        raise GoiLech(f"gói: {len(sai)} file sai sha256 / kích thước so với manifest.json: {sai}")
    log(f"gói {goi_dir}: {len(files)} file đúng sha256 manifest.json (commit {man['commit']})")
    bang = {"goi_dir": str(goi_dir), "manifest_sha256": sha_byte((goi_dir / "manifest.json").read_bytes()),
            "commit": man["commit"], "files": {}}
    for repo, ten in RUNTIME.items():
        sn, cach = sha_noi_dung(goi_dir / ten)
        bang["files"][repo] = {"ten_trong_goi": ten, "thanh_phan": files[ten]["thanh_phan"],
                               "sha256_byte_goi": files[ten]["sha256"], "cach_so": cach, "sha256_noi_dung": sn}
    for ten in ("embeddings.npz", "meta.json"):
        a, b = (emb_dir / ten).read_bytes(), (goi_dir / ten).read_bytes()
        if ten == "meta.json":
            a = a.replace(b"\r\n", b"\n")
        if a != b:
            raise GoiLech(f"{emb_dir / ten} khác {goi_dir / ten}")
    out = emb_dir / BANG
    with open(out, "x", encoding="utf-8", newline="\n") as f:
        json.dump(bang, f, indent=1, ensure_ascii=False)
    log(f"-> {out}: {len(bang['files'])} file")
    return out


def kiem(emb_dir, log=print):
    """Kiểm lúc khởi động. Trả về dict đếm; lệch -> GoiLech. Thư mục vector không có goi_noi_dung.json (vector cũ, không
    lấy từ gói) -> bỏ qua, ghi một dòng."""
    emb_dir = Path(emb_dir)
    if not (emb_dir / BANG).exists():
        log(f"  kiểm gói: {emb_dir.name} không có {BANG} (vector không lấy từ Gói mô hình) -> bỏ qua")
        return None
    bang = json.loads((emb_dir / BANG).read_text(encoding="utf-8"))
    man = json.loads((emb_dir / "manifest.json").read_text(encoding="utf-8"))
    if man["commit"] != bang["commit"]:
        raise GoiLech(f"manifest.json (commit {man['commit']}) khác {BANG} (commit {bang['commit']})")
    loi, dem = [], {"byte": 0, "lf": 0, "json": 0, "npz": 0}
    if sha_byte((emb_dir / "embeddings.npz").read_bytes()) != man["files"]["embeddings.npz"]["sha256"]:
        loi.append("embeddings.npz khác sha256 trong manifest.json")
    if sha_byte((emb_dir / "meta.json").read_bytes().replace(b"\r\n", b"\n")) != man["files"]["meta.json"]["sha256"]:
        loi.append("meta.json khác sha256 trong manifest.json")
    for repo, e in bang["files"].items():
        if man["files"][e["ten_trong_goi"]]["sha256"] != e["sha256_byte_goi"]:
            loi.append(f"{BANG} và manifest.json ghi khác sha256 cho {e['ten_trong_goi']}")
            continue
        p = ROOT / repo
        if not p.exists():
            loi.append(f"thiếu {repo}")
            continue
        b = p.read_bytes()
        if sha_byte(b) == e["sha256_byte_goi"]:
            dem["byte"] += 1
            continue
        if p.suffix != ".npz" and sha_byte(b.replace(b"\r\n", b"\n")) == e["sha256_byte_goi"]:
            dem["lf"] += 1                     # chỉ khác xuống dòng: đổi CRLF -> LF thì trùng từng byte bản trong gói
            continue
        sn, cach = sha_noi_dung(p)
        if sn != e["sha256_noi_dung"]:
            loi.append(f"{repo} khác nội dung {e['ten_trong_goi']} trong gói (so theo {cach})")
            continue
        dem[cach] += 1
    if loi:
        raise GoiLech("dữ liệu repo lệch Gói mô hình:\n    " + "\n    ".join(loi))
    log(f"  kiểm gói (commit {bang['commit'][:7]}): embeddings.npz, meta.json trùng manifest; {len(bang['files'])} file "
        f"dữ liệu trùng nội dung bản trong gói (trùng byte {dem['byte']}, chỉ khác xuống dòng {dem['lf']}, trùng nội "
        f"dung JSON {dem['json']}, trùng mảng npz {dem['npz']}); không có trong gói: {', '.join(KHONG_CO_TRONG_GOI)}")
    return dem


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--goi-dir", help="thư mục Gói mô hình (out/goi_mo_hinh); có thì lập bảng")
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    a = ap.parse_args()
    emb = ROOT / a.emb_dir
    if a.goi_dir:
        lap_bang(a.goi_dir, emb)
    kiem(emb)


if __name__ == "__main__":
    main()
