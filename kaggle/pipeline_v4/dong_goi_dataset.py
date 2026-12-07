"""Đóng gói dataset Kaggle `camera-store-pipeline-data` cho notebook camera-store-pipeline (pipeline v4).

Chạy từ thư mục gốc worktree (E:\\DATN\\camera-store-kp), sau khi đã commit:
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe kaggle/pipeline_v4/dong_goi_dataset.py

Thư mục ra (phẳng, không thư mục con để Kaggle không phải giải nén): E:\\DATN\\kaggle_pkg\\pipeline_v4\\camera-store-pipeline-data
  camera-store.bundle, COMMIT.txt           mã nguồn (git bundle của nhánh hiện tại, cây sạch)
  ckpt_<mô hình>_s1_{best.pt,config.json,result.json}   checkpoint seed 1 đã chọn trên val (đợt chính)
  v3_*                                      bảng / tóm tắt kết quả v3 có sẵn (đọc ở E1–E7), giữ nguyên byte
  ref_sha256_v3.json, ref_child_asins_k5.json, ref_filtering_stats.json   để kiểm đầu ra M1–M4 trùng bản v3
  NGUON.json                                đường dẫn gốc + sha256 của mọi file
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = Path(r"E:\DATN\camera-store")            # repo chính: dữ liệu v3, checkpoint đợt chính (chỉ đọc)
TEST = Path(r"E:\DATN\camera-store-test")      # nhánh nam/v3-test-crc: kết quả chấm test (chỉ đọc)
PT = Path(r"E:\DATN\phan_tich")
OUT = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\camera-store-pipeline-data")

FILES = {  # tên trong dataset -> file gốc
    "ckpt_lightgcn_s1_best.pt": SRC / "results/v3/s1_20261106/lightgcn_l2-1e-03_s1/best.pt",
    "ckpt_lightgcn_s1_config.json": SRC / "results/v3/s1_20261106/lightgcn_l2-1e-03_s1/config.json",
    "ckpt_lightgcn_s1_result.json": SRC / "results/v3/s1_20261106/lightgcn_l2-1e-03_s1/result.json",
    "ckpt_cakg_s1_best.pt": SRC / "results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1/best.pt",
    "ckpt_cakg_s1_config.json": SRC / "results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1/config.json",
    "ckpt_cakg_s1_result.json": SRC / "results/v3/s1_20261106/cakg_v2A_lam1-1e-01_s1/result.json",
    "v3_c_val_test_5seed.csv": PT / "v3_bang_hinh/c_val_test_5seed_20261112_035507.csv",
    "v3_b_do_luoi_seed1.csv": PT / "v3_bang_hinh/b_do_luoi_seed1_20261112_035507.csv",
    "v3_a_duong_cong_val.csv": PT / "v3_bang_hinh/a_duong_cong_val.csv",
    "v3_b1_test_lightgcn_summary.json": TEST / "results/v3/test_lightgcn_20261107_lan1/summary_test_20261108_002153.json",
    "v3_b1_test_lightgcn_s1_result.json": TEST / "results/v3/test_lightgcn_20261107_lan1/lightgcn_s1/result.json",
    "v3_b6_test_cakg_summary.json": TEST / "results/v3/test_cakg_20261108/summary_test_20261108_040322.json",
    "v3_b6_test_cakg_s1_result.json": TEST / "results/v3/test_cakg_20261108/cakg_s1/result.json",
    "v3_tt_tong_hop_mohinh.json": TEST / "results/v3/tong_hop_mohinh_20261111/summary_test_20261112_035434.json",
    "v3_tb_tong_hop_baseline.json": TEST / "results/v3/tong_hop_baseline_20261112/summary_test_20261112_221233.json",
    "v3_pop_test_n5.json": SRC / "results/n5/test_final_20261009/summary_test_20261009_125536.json",
    "v3_c9_cakg_tong_hop.json": TEST / "results/v3/explain_test_20261112/tong_hop_c9_20261112_045929.json",
    "v3_c9_cakg_s1_summary.json": TEST / "results/v3/explain_test_20261112/cakg_s1/summary.json",
    "v3_c9lg_tong_hop.json": TEST / "results/v3/explain_lg_test_20261112/tong_hop_c9lg_20261112_230953.json",
    "v3_c9lg_s1_summary.json": TEST / "results/v3/explain_lg_test_20261112/lightgcn_s1/summary.json",
    "v3_crc_summary_gop.json": PT / ("crc/v3_kaggle/kernel_v2/out/crc_v3_kaggle2/results/results/v3/crc/"
                                     "run_crc_v3_final_kaggle2/summary_gop_20261107_205310.json"),
    "ref_child_asins_k5.json": SRC / "ai/data/interim/child_asins_k5.json",
    "ref_filtering_stats.json": SRC / "ai/data/processed/filtering_stats.json",
    "ref_compatibility_matrix.npz": SRC / "ai/data/kg/compatibility_matrix.npz",   # so từng ô ở M3
    "ref_unknown_mask.npz": SRC / "ai/data/kg/unknown_mask.npz",
    "ref_kg_hetero.pt": SRC / "ai/data/kg/kg_hetero.pt",                           # so từng tensor ở M4
}
REF_SHA = ["processed/train.txt", "processed/val.txt", "processed/test.txt", "processed/user_map.json",
           "processed/item_map.json", "processed/val_negatives.json", "processed/test_negatives.json",
           "processed/camera_interactions_k5.csv", "interim/child_asins_k5.json", "kg/item_attributes.csv",
           "kg/compat_pairs.csv", "kg/body_index.json", "kg/lens_index.json", "kg/mount_compat_stats.json",
           "kg/compatibility_matrix.npz", "kg/unknown_mask.npz", "kg/kg_node_index.json", "kg/kg_stats.json",
           "kg/kg_hetero.pt"] + [f"kg/kg_edges_{r}.csv" for r in (
            "interacted_with", "compatible_with", "crops_sensor", "requires_adapter", "has_spec_mount",
            "has_spec_sensor_format", "has_spec_focal_range", "has_spec_aperture_class", "suitable_for")]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a, cwd=REPO):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def main():
    if git("status", "--porcelain", "--untracked-files=no"):
        sys.exit("DỪNG: worktree còn thay đổi chưa commit")
    commit = git("rev-parse", "HEAD")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    git("bundle", "create", str(OUT / "camera-store.bundle"), "HEAD", git("rev-parse", "--abbrev-ref", "HEAD"))
    (OUT / "COMMIT.txt").write_text(commit + "\n", encoding="utf-8")
    nguon = {"commit": commit, "files": {}}
    for ten, p in FILES.items():
        shutil.copyfile(p, OUT / ten)
        nguon["files"][ten] = {"from": str(p), "sha256": sha256(OUT / ten)}
    # File văn bản v3 ghi trên Windows có xuống dòng CRLF; trên Kaggle (Linux) là LF -> so sha256 sau khi đổi CRLF -> LF
    ref = {k: {"sha256": sha256(SRC / "ai/data" / k),
               "sha256_lf": hashlib.sha256((SRC / "ai/data" / k).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
           for k in REF_SHA}
    (OUT / "ref_sha256_v3.json").write_text(json.dumps(ref, indent=1), encoding="utf-8")
    nguon["files"]["camera-store.bundle"] = {"from": f"git bundle {commit}", "sha256": sha256(OUT / "camera-store.bundle")}
    (OUT / "NGUON.json").write_text(json.dumps(nguon, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT / "dataset-metadata.json").write_text(json.dumps(
        {"title": "camera-store-pipeline-data", "id": "namtran143/camera-store-pipeline-data",
         "licenses": [{"name": "other"}]}, indent=1), encoding="utf-8")
    tong = sum(p.stat().st_size for p in OUT.iterdir())
    print(f"{OUT}: {len(list(OUT.iterdir()))} file, {tong / 2**20:.1f} MiB, commit {commit}")


if __name__ == "__main__":
    main()
