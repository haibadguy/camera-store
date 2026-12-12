"""
do_tre_goi_1212.py -- Đo lại độ trễ tầng mô hình (chương 2, mục 2.7.7 và câu "< 1,5 ms" ở 2.8) với mô hình trong Gói
mô hình V9. Viết 12/12/2026.

Số đang dùng ở chương 2 (0,62 / 0,80 / 0,93 ms GPU; 0,40 / 0,79 / 1,16 ms CPU; tính sẵn 94,0 ms; đỉnh VRAM 305 MiB) đo
ngày 16/10 bằng hàm latency() của ai/pipeline/09_explain_lightgcn.py trên LightGCN n5 seed 1 (lần chạy test).
Script này gọi ĐÚNG hàm đó (import, không sửa) với cùng đối số như lần n5:
  latency(m, train, ev.bodies, ev.item_type, ev.ctx, pctx, order, log), ev = EvalContext("test", train),
  1.000 người (seed 20261014), 50 yêu cầu khởi động, GPU rồi CPU, p50 / p95 / p99 / max.
Chỉ đổi mô hình: best.pt của lần chạy trong Gói mô hình (meta.json: run_dir, best_pt_sha256 6b76b795…), kiểm sha256.
Thêm một bước so: vector lan truyền lại (GPU) so với embeddings.npz của gói (lan truyền CPU), ghi |Δ| lớn nhất.

Chạy (từ thư mục camera-store-nop):
  ai\\.venv\\Scripts\\python.exe ai/survey/v3/do_tre_goi_1212.py --run-root E:/DATN/camera-store --label <nhãn>
Kết quả: results/v3/do_tre_goi_<nhãn>/ (log, summary.json).
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

import numpy as np
import psutil
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
import cakg_model as CK  # noqa: E402
import common_05 as C    # noqa: E402
import eval_05 as E      # noqa: E402
import eval_cakg as EC   # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

X09 = importlib.import_module("09_explain_lightgcn")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--run-root", default=str(C.ROOT),
                    help="thư mục repo chứa results/v3/... của lần chạy trong gói (best.pt ngoài git)")
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    emb_dir = C.ROOT / a.emb_dir
    meta = json.loads((emb_dir / "meta.json").read_text(encoding="utf-8"))
    out = C.RESULTS_DIR / "v3" / f"do_tre_goi_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    log = E.Log(out / f"do_tre_{E.now_tag()}.log")
    log(f"do_tre_goi_1212 | git {E.git_state()} | script sha256 {E.sha256(__file__)} | 09_explain_lightgcn.py sha256 "
        f"{E.sha256(X09.__file__)}")
    log(f"gói: {a.emb_dir} | run_dir {meta['run_dir']} | best.pt {meta['best_pt_sha256'][:12]}… | embeddings "
        f"{meta['embeddings_sha256'][:12]}…")
    vm = psutil.virtual_memory()
    log(f"RAM trống lúc bắt đầu: {vm.available / 2 ** 30:.2f} GB / {vm.total / 2 ** 30:.2f} GB")
    assert E.sha256(emb_dir / "embeddings.npz") == meta["embeddings_sha256"], "embeddings.npz khác meta.json"
    train = C.load_train()
    ev = E.EvalContext("test", train)
    pctx = EC.PathContext(train, ev.item_type)
    H = CK.build_h()
    order = list(H.node_names["usecase"])
    m, cfg, sha = EC.load_lightgcn(Path(a.run_root) / meta["run_dir"], train, expect_sha=meta["best_pt_sha256"])
    log(f"nạp best.pt: sha256 khớp meta.json | cfg dim {cfg['dim']}, n_layers {cfg['n_layers']}")
    with torch.no_grad():
        eU, eI = X09.propagate(m, m.adj)
    z = np.load(emb_dir / "embeddings.npz")
    dU = float(np.abs(eU.cpu().numpy() - z["eU"]).max())
    dI = float(np.abs(eI.cpu().numpy() - z["eI"]).max())
    log(f"vector lan truyền lại (GPU) so với embeddings.npz của gói (CPU): max |Δ| eU {dU:.3e}, eI {dI:.3e}")
    del eU, eI
    torch.cuda.empty_cache()
    log("\nĐộ trễ (cùng hàm latency() của 09_explain_lightgcn.py):")
    lat = X09.latency(m, train, ev.bodies, ev.item_type, ev.ctx, pctx, order, log)   # như lần n5, không bọc thêm
    vm = psutil.virtual_memory()
    log(f"RAM trống lúc kết thúc: {vm.available / 2 ** 30:.2f} GB")
    res = {"git": E.git_state(), "emb_dir": a.emb_dir, "meta_run_dir": meta["run_dir"], "best_pt_sha256": sha,
           "embeddings_sha256": meta["embeddings_sha256"], "max_abs_diff_vs_goi": {"eU": dU, "eI": dI},
           "latency": lat, "ram_available_gb_end": vm.available / 2 ** 30}
    (out / "summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"-> {out / 'summary.json'}")
    log.close()


if __name__ == "__main__":
    main()
