"""
build_crc_package.py — đóng gói CRC v3 (5 seed, CPU) để chạy trên Kaggle (kế hoạch chấm test 8.5, 08/11/2026).
Chỉ tạo thư mục trên máy; tải lên làm riêng bằng kaggle CLI (lệnh in ở PACKAGE.md).

Đầu ra: <out>/<tag>/
  camera-store-v3-crc/  camera-store.bundle (git bundle đến HEAD), COMMIT.txt, nhúng LightGCN v3
                        (results/v3/test_lightgcn_20261107_lan1/emb_s1..5.npz + .json), log / kết quả tham chiếu để kiểm
                        tất định (lan1, lan2, lan3 seed 1–2), manifest_crc.json (sha256 từng file của gói này và sha256
                        cần có của các file ai/data lấy từ dataset camera-store-v3-data đã có), dataset-metadata.json
  kernel/               crc_runner.ipynb (sinh từ kaggle/crc_runner.py, đã điền commit), kernel-metadata.json (CPU)
  PACKAGE.md

Dữ liệu ai/data KHÔNG tải lên lại: dùng dataset camera-store-v3-data (build_kaggle_package.py). sha256 cần có = file ở
máy nhóm (riêng user_map.json: bản ẩn mã "u0", "u1", ... như build_kaggle_package.py; code chỉ dùng len()).

Chạy (từ thư mục camera-store-test, cây git phải sạch):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe kaggle/build_crc_package.py --out E:\\DATN\\kaggle_pkg --tag crc_20261108 --owner <tài khoản>
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kaggle"))
from build_kaggle_package import DATA_FILES, py_to_ipynb, sha256  # noqa: E402

CRC = "results/v3/crc"
EMB = "results/v3/test_lightgcn_20261107_lan1"
FILES = ([f"{EMB}/emb_s{s}.{x}" for s in range(1, 6) for x in ("npz", "json")]
         + [f"{CRC}/run_crc_v3_final_20261108_014609/run.log",                     # lan1 (dừng sau lần triển khai)
            f"{CRC}/run_crc_v3_final_20261108_015743/run.log",                     # lan2 (đủ seed 1)
            f"{CRC}/run_crc_v3_final_20261108_015743/summary_s1.json",
            f"{CRC}/run_crc_v3_final_lan3/summary_s1.json", f"{CRC}/run_crc_v3_final_lan3/summary_s2.json",
            f"{CRC}/run_crc_v3_final_lan3/run_s1_20261108_025701.log",            # lan3: log seed 1, 2 chạy xong
            f"{CRC}/run_crc_v3_final_lan3/run_s2_20261108_025848.log"])


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--owner", required=True, help="tài khoản Kaggle (chỉ ghi vào gói, không ghi vào repo)")
    a = ap.parse_args()
    assert not git("status", "--porcelain", "--untracked-files=no"), "cây git chưa sạch -> commit trước"
    commit = git("rev-parse", "HEAD")
    out = Path(a.out) / a.tag
    assert not out.exists(), f"đã có {out}, không ghi đè (đổi --tag)"
    crc_d, kern_d = out / "camera-store-v3-crc", out / "kernel"
    crc_d.mkdir(parents=True)
    kern_d.mkdir(parents=True)

    git("bundle", "create", str(crc_d / "camera-store.bundle"), "HEAD")
    (crc_d / "COMMIT.txt").write_text(commit + "\n", encoding="utf-8")
    files = {}
    for rel in FILES:
        dst = crc_d / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, dst)
        files[rel] = sha256(dst)
    data = {}
    for rel in DATA_FILES:
        if "/recbole/" in rel:
            continue
        if rel.endswith("user_map.json"):          # cùng cách ẩn mã như build_kaggle_package.py
            um = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            vals = sorted(um.values())
            assert vals == list(range(len(um)))
            data[rel] = hashlib.sha256(json.dumps({f"u{v}": v for v in vals}).encode("utf-8")).hexdigest()
        else:
            data[rel] = sha256(ROOT / rel)
    man = {"commit": commit, "files": files, "data_files": data, "data_dataset": f"{a.owner}/camera-store-v3-data"}
    (crc_d / "manifest_crc.json").write_text(json.dumps(man, indent=2), encoding="utf-8")
    (crc_d / "dataset-metadata.json").write_text(json.dumps(
        {"title": "camera-store-v3-crc", "id": f"{a.owner}/camera-store-v3-crc", "licenses": [{"name": "other"}]},
        indent=2), encoding="utf-8")

    nb = py_to_ipynb(ROOT / "kaggle" / "crc_runner.py", commit)
    assert "__COMMIT__" not in json.dumps(nb, ensure_ascii=False)
    (kern_d / "crc_runner.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    (kern_d / "kernel-metadata.json").write_text(json.dumps(
        {"id": f"{a.owner}/camera-store-v3-crc-cpu", "title": "camera-store-v3-crc-cpu", "code_file": "crc_runner.ipynb",
         "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": False,
         "enable_tpu": False, "enable_internet": True,
         "dataset_sources": [f"{a.owner}/camera-store-v3-crc", f"{a.owner}/camera-store-v3-data"],
         "competition_sources": [], "kernel_sources": []}, indent=2), encoding="utf-8")

    size = sum(p.stat().st_size for p in crc_d.rglob("*") if p.is_file()) / 2 ** 20
    md = [f"# Gói Kaggle CRC {a.tag}", "", f"- commit `{commit}`", f"- camera-store-v3-crc: {size:.1f} MiB, "
          f"{len(files)} file kết quả + bundle (sha256 `{sha256(crc_d / 'camera-store.bundle')}`)",
          f"- dữ liệu ai/data: {len(data)} file lấy từ `{man['data_dataset']}`, kiểm sha256 trong notebook",
          f"- sha256 manifest_crc.json `{sha256(crc_d / 'manifest_crc.json')}`", "", "## Lệnh tải lên", "", "```",
          f"kaggle datasets create -p \"{crc_d}\" --dir-mode zip", f"kaggle kernels push -p \"{kern_d}\"", "```", "",
          "Không thêm `--public`: dataset riêng tư; kernel `is_private: true`, CPU (`enable_gpu: false`)."]
    (out / "PACKAGE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
