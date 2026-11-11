"""
chay_itemknn_them_v3.py -- Chạy thêm MỘT điểm lưới ItemKNN (k = 400) ở clone, đúng như chuỗi v3 chạy k = 50/100/200
(11/11/2026, kế hoạch E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md mục 10.1a). CHẠY BẰNG VENV RECBOLE.

Vì sao cần wrapper: run_recbole.py đọc dữ liệu ở <repo>/ai/data/recbole, mà dữ liệu RecBole chỉ có ở repo gốc
(không đưa vào git). Wrapper nạp run_recbole.py của clone (code giống hệt repo gốc 12750e5), chỉ đổi biến DATA về
E:\\DATN\\camera-store\\ai\\data\\recbole -> data_path trong config_used.json giống hệt ba lần chạy trước; mọi thứ
khác (lệnh, cấu hình, quy tắc dừng, bộ chấm val) là của run_recbole.py.

Lệnh tương đương chuỗi v3 (v3_chain.py mục 5):
  run_recbole.py --model ItemKNN --seed 1 --epochs 1 --group-eval --set k=400 --set shrink=0.0 --run-dir <thư mục>
Kiểm trước khi chạy: git clone sạch, script đã commit; sha256 6 file dữ liệu = config_used.json của lần k = 200;
RecBole / torch cùng phiên bản lần k = 200. Đã có result.json -> bỏ qua (EXIT 0). Crash giữa chừng -> gọi lại đúng
lệnh này, run_recbole chạy tiếp từ last_state.pth. Chỉ chấm val (--group-eval), không chấm test.

Repo gốc chỉ ĐỌC. Ghi: results/v3/itemknn_<nhãn>/itemknn_k<k>/ trong clone.
Chạy (từ camera-store-test, nên chạy bằng chay\\b8a_itemknn_k400.bat):
  E:\\DATN\\venvs\\recbole\\Scripts\\python.exe -B ai/survey/v3/chay_itemknn_them_v3.py --k 400 --label 20261111
"""
import argparse
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
SRC = Path(r"E:\DATN\camera-store")
DATA_SRC = SRC / "ai" / "data" / "recbole"
REF = SRC / "results" / "v3" / "itemknn_20261106" / "itemknn_k200"     # lần chạy chuỗi v3 để đối chiếu
K_THEM = (400,)                                                        # chỉ điểm đã ghi ở kế hoạch 10.1a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, required=True, choices=K_THEM)
    ap.add_argument("--label", required=True)
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code")
    ap.add_argument("--chi-kiem", action="store_true", help="chỉ kiểm dữ liệu / phiên bản / lệnh, không chạy")
    a = ap.parse_args()
    rel = f"results/v3/itemknn_{a.label}/itemknn_k{a.k}"
    rd = ROOT / rel
    if (rd / "result.json").exists():
        print(f"ItemKNN k = {a.k}: đã có {rd / 'result.json'} -> bỏ qua", flush=True)
        sys.exit(0)

    def git(*x):
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True)
    dirty = bool(git("status", "--porcelain", "--untracked-files=no").stdout.strip())
    tracked = git("ls-files", "--error-unmatch", str(Path(__file__).resolve())).returncode == 0
    if (dirty or not tracked) and not (a.allow_dirty or a.chi_kiem):
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit (dirty {dirty}, tracked {tracked}).")
        sys.exit(2)

    spec = importlib.util.spec_from_file_location("run_recbole", ROOT / "ai" / "recbole" / "run_recbole.py")
    RR = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(RR)
    ref = json.loads((REF / "config_used.json").read_text(encoding="utf-8"))
    inputs = {p.name: RR.sha256(p) for p in sorted((DATA_SRC / RR.DATASET).glob(f"{RR.DATASET}.*"))}
    assert inputs == ref["inputs_sha256"], "DỪNG: dữ liệu RecBole khác lần k = 200"
    import recbole
    import torch
    assert (recbole.__version__, torch.__version__) == (ref["recbole"], ref["torch"]), \
        (recbole.__version__, torch.__version__, ref["recbole"], ref["torch"])
    assert Path(ref["config"]["data_path"]).resolve() == (DATA_SRC / RR.DATASET).resolve(), ref["config"]["data_path"]
    RR.DATA = DATA_SRC
    sys.argv = [str(Path(RR.__file__).resolve()), "--model", "ItemKNN", "--seed", "1", "--epochs", "1", "--group-eval",
                "--set", f"k={a.k}", "--set", "shrink=0.0", "--run-dir", rel]
    print(f"chay_itemknn_them_v3 | k = {a.k} | dữ liệu {DATA_SRC} ({len(inputs)} file, sha256 = lần k = 200) | "
          f"RecBole {recbole.__version__} torch {torch.__version__} | git clone {git('rev-parse', 'HEAD').stdout.strip()}"
          f" | lệnh: {' '.join(sys.argv[1:])}", flush=True)
    if a.chi_kiem:
        print("CHỈ KIỂM: ĐẠT, không chạy", flush=True)
        sys.exit(0)
    RR.main()
    r = json.loads((rd / "result.json").read_text(encoding="utf-8"))
    c = json.loads((rd / "config_used.json").read_text(encoding="utf-8"))
    diff = sorted(k for k in set(c["config"]) | set(ref["config"])
                  if k not in ("checkpoint_dir", "log_root", "k") and json.dumps(c["config"].get(k), default=str)
                  != json.dumps(ref["config"].get(k), default=str))
    assert not diff, f"cấu hình khác lần k = 200 ngoài k: {[(k, c['config'].get(k), ref['config'].get(k)) for k in diff]}"
    print(f"ItemKNN k = {a.k}: NDCG@20 val {r['val']['full']['ndcg@20']:.6f} | cấu hình RecBole = lần k = 200 trừ k "
          f"({len(c['config'])} khóa) | xong", flush=True)


if __name__ == "__main__":
    main()
