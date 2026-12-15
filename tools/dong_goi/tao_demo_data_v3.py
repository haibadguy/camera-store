"""
tao_demo_data_v3.py -- Đóng gói demo_data_v3.zip: mọi file dữ liệu demo cần mà không có trong git. Viết 15/12/2026.

So với demo_data_v2.zip (05/11/2026, 6 file): vector đổi sang Gói mô hình v3 seed 1 (results/service/emb_v3_s1_goi, từ
11/12/2026) và thêm 6 file CSV của CSDL H2 (results/csdl/du_lieu_csdl_v1, Spring nạp vào CSDL ở lần chạy đầu). Tổng 12
file, kèm sha256.txt trong zip.

sha256 mong đợi KHÔNG ghi tay: lấy từ các file có trong git
  - 5 file ai/data/processed/: mục "nguon" của results/csdl/du_lieu_csdl_v1/csdl_manifest.json (sha256 lúc tạo CSV);
  - embeddings.npz: embeddings_sha256 trong results/service/emb_v3_s1_goi/meta.json;
  - 6 CSV: mục "bang" của csdl_manifest.json (sha256 và số byte).
File nào lệch thì dừng, không tạo zip. Sau khi ghi, đọc lại từng file trong zip và so sha256 lần nữa.

Chạy (từ thư mục gốc repo):
  ai\\.venv\\Scripts\\python.exe tools/dong_goi/tao_demo_data_v3.py --out E:/DATN/demo_data_v3.zip --label <nhãn>
Kết quả: zip và <zip>_sha256.txt bên cạnh (không ghi đè), log và manifest.json trong results/demo/demo_data_v3_<nhãn>/.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMB_DIR = "results/service/emb_v3_s1_goi"
CSDL_DIR = "results/csdl/du_lieu_csdl_v1"
PROCESSED = ["ai/data/processed/item_map.json", "ai/data/processed/user_map.json", "ai/data/processed/train.txt",
             "ai/data/processed/val.txt", "ai/data/processed/test.txt"]

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def sha256_tep(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for khoi in iter(lambda: f.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    tep_sha = out.with_name(out.stem + "_sha256.txt")
    run_dir = ROOT / "results" / "demo" / f"demo_data_v3_{a.label}"
    run_dir.mkdir(parents=True, exist_ok=False)
    tep_log = run_dir / f"tao_demo_data_v3_{time.strftime('%Y%m%d_%H%M%S')}.log"

    def log(s=""):
        print(s)
        with open(tep_log, "a", encoding="utf-8") as f:
            f.write(s + "\n")

    if out.exists() or tep_sha.exists():
        sys.exit(f"DỪNG: {out} hoặc {tep_sha} đã có (không ghi đè)")
    log(f"tao_demo_data_v3 | {time.strftime('%Y-%m-%d %H:%M:%S')} | commit {git('rev-parse', 'HEAD')} | cây "
        f"{'sạch' if not git('status', '--porcelain', '--untracked-files=no') else 'CÓ SỬA CHƯA COMMIT'} | script "
        f"sha256 {sha256_tep(__file__)} | -> {out}")

    man = json.loads((ROOT / CSDL_DIR / "csdl_manifest.json").read_text(encoding="utf-8"))
    meta = json.loads((ROOT / EMB_DIR / "meta.json").read_text(encoding="utf-8"))
    mong = {p: (man["nguon"][p], None, "csdl_manifest.json mục nguon") for p in PROCESSED}
    mong[f"{EMB_DIR}/embeddings.npz"] = (meta["embeddings_sha256"], None, "meta.json embeddings_sha256")
    for ten, b in man["bang"].items():
        mong[f"{CSDL_DIR}/{b['file']}"] = (b["sha256"], b["bytes"], f"csdl_manifest.json bảng {ten} ({b['so_dong']} dòng)")

    log(f"bước 1: kiểm {len(mong)} file")
    tep = []
    for p, (sha, so_byte, nguon) in mong.items():
        f = ROOT / p
        if not f.exists():
            sys.exit(f"DỪNG: thiếu {p}")
        that, n = sha256_tep(f), f.stat().st_size
        if that != sha or (so_byte is not None and n != so_byte):
            sys.exit(f"DỪNG: {p} sha256 {that} ({n} B), cần {sha} ({so_byte} B) theo {nguon}")
        tep.append({"file": p, "bytes": n, "sha256": that, "nguon_sha256_mong_doi": nguon})
        log(f"  đúng {p} ({n:,} B, sha256 {that[:12]}…, theo {nguon})")

    log("bước 2: ghi zip")
    sha_txt = "".join(f"{t['sha256']}  {t['file']}\n" for t in tep)
    with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for t in tep:
            z.write(ROOT / t["file"], t["file"])
        z.writestr("sha256.txt", sha_txt)

    log("bước 3: đọc lại zip")
    with zipfile.ZipFile(out) as z:
        ten = z.namelist()
        assert ten == [t["file"] for t in tep] + ["sha256.txt"], ten
        assert z.testzip() is None
        for t in tep:
            h = hashlib.sha256()
            with z.open(t["file"]) as f:
                for khoi in iter(lambda: f.read(1 << 20), b""):
                    h.update(khoi)
            assert h.hexdigest() == t["sha256"], t["file"]
        assert z.read("sha256.txt").decode("utf-8") == sha_txt
    sha_zip = sha256_tep(out)
    with open(tep_sha, "x", encoding="utf-8", newline="\n") as f:
        f.write(f"{sha_zip}  {out.name}\n" + sha_txt)
    tong = sum(t["bytes"] for t in tep)
    log(f"  {len(tep)} file + sha256.txt, đọc lại trùng sha256 từng file; tổng {tong:,} B ({tong / 2**20:.1f} MiB) khi "
        f"giải nén, zip {out.stat().st_size:,} B ({out.stat().st_size / 2**20:.1f} MiB), sha256 zip {sha_zip}")
    log(f"  ghi {tep_sha}")
    (run_dir / "manifest.json").write_text(json.dumps({"zip": out.name, "zip_bytes": out.stat().st_size,
                                                       "zip_sha256": sha_zip, "files": tep}, indent=2,
                                                      ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
