"""
kiem_mang_cakg_v3.py -- Kiểm mảng test / val CaKG-Rec v2 A (b5, results/v3/test_cakg_20261108) còn nguyên (12/11/2026).

Vì sao: các thư mục thử `test_*_thu_tonghop*` từng là junction trỏ vào thư mục này; gỡ junction xong phải kiểm mảng gốc
không mất. Cách kiểm: mỗi cakg_s<s>/result.json và val_s<s>/result.json ghi sha256 của từng mảng .npy lúc chấm
(arrays_sha256, arrays_sha256_extra của từng nhánh) -> tính lại sha256 file trên đĩa, so từng file. Đồng thời ghi
bảng sha256 mọi file trong thư mục (manifest) để so trước / sau.

Ví dụ: cakg_s1/result.json["mat_na_qd49"]["arrays_sha256"]["test_mat_na_qd49_rank_full.npy"] = "ab12…" -> sha256 file
cakg_s1/test_mat_na_qd49_rank_full.npy phải đúng "ab12…".

Chỉ đọc. Ghi: results/v3/kiem_mang_cakg_<nhãn>_<thời điểm>.log và .json (manifest).
Chạy: E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/kiem_mang_cakg_v3.py --nhan truoc_go
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[3]
D = ROOT / "results" / "v3" / "test_cakg_20261108"
KEYS = ("arrays_sha256", "arrays_sha256_extra")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhan", required=True)
    ap.add_argument("--so-voi", default=None, help="manifest .json của lần trước để so")
    a = ap.parse_args()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out = ROOT / "results" / "v3" / f"kiem_mang_cakg_{a.nhan}_{stamp}"
    lf = open(f"{out}.log", "w", encoding="utf-8")

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    log(f"kiem_mang_cakg_v3 | {a.nhan} | {stamp} | {D}")
    n_ok = n_bad = 0
    for sub in [f"cakg_s{s}" for s in range(1, 6)] + [f"val_s{s}" for s in range(1, 6)]:
        d = D / sub
        assert d.is_dir() and not d.is_symlink(), d
        res = json.loads((d / "result.json").read_text(encoding="utf-8"))
        bad, cnt = [], 0
        for br, r in res.items():
            if not isinstance(r, dict):
                continue
            for k in KEYS:
                for fn, h in r.get(k, {}).items():
                    cnt += 1
                    if not (d / fn).exists() or sha256(d / fn) != h:
                        bad.append(fn)
        n_ok += cnt - len(bad)
        n_bad += len(bad)
        log(f"  {sub}: {cnt} mảng có sha256 ghi lúc chấm, khớp {cnt - len(bad)}" + (f", SAI {bad}" if bad else ""))
    man = {str(p.relative_to(D)).replace("\\", "/"): sha256(p) for p in sorted(D.rglob("*")) if p.is_file()}
    Path(f"{out}.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    log(f"Manifest: {len(man)} file -> {out}.json")
    if a.so_voi:
        old = json.loads(Path(a.so_voi).read_text(encoding="utf-8"))
        diff = sorted(k for k in set(old) | set(man) if old.get(k) != man.get(k))
        log(f"So với {a.so_voi}: {len(diff)} file khác" + (f": {diff[:20]}" if diff else " (trùng hoàn toàn)"))
        n_bad += len(diff)
    log(f"KẾT LUẬN: {'ĐẠT' if n_bad == 0 else 'KHÔNG ĐẠT'} ({n_ok} mảng khớp sha256 lúc chấm, {n_bad} sai)")
    lf.close()
    sys.exit(0 if n_bad == 0 else 3)


if __name__ == "__main__":
    main()
