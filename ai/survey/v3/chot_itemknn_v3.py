"""
chot_itemknn_v3.py -- Chọn k của ItemKNN trên val và ghi [itemknn] vào ai/config/v3_final.toml (11/11/2026).

Quy tắc (docs/reviews/v3_eval_plan.md mục 3, 6, 6.2 bước 1 và 6): lưới k ∈ {50, 100, 200}, shrink 0; chỉ số chọn =
NDCG@20 full ranking trên val, trước mặt nạ (ItemKNN tất định: không seed, chạy một lần); bằng nhau tuyệt đối thì lấy
giá trị đứng trước trong lưới (hàm choose của v3_chain.py). Ở biên chỉ GHI LẠI (at_edge): mục 6.2 bước 6 không quy
định điểm thêm cho ItemKNN, nên script này không tự chạy thêm k nào.

Ví dụ: NDCG@20 val k 50 / 100 / 200 = 0,0196 / 0,0199 / 0,0207 -> chọn 200, ở biên trên ("high").

Đọc (chỉ đọc) results/v3/itemknn_<nhãn>/itemknn_k<k>/result.json, config_used.json, checkpoint ở repo gốc
E:\\DATN\\camera-store. Ghi: thêm khối [itemknn] vào cuối ai/config/v3_final.toml của clone (DỪNG nếu đã có khối này)
và log results/v3/chot_itemknn_<thời điểm>.log. Commit file toml riêng (làm tay sau khi chạy).
Chạy (từ camera-store-test): E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/chot_itemknn_v3.py --label 20261106
"""
import argparse
import hashlib
import json
import sys
import time
import tomllib
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[3]
SRC = Path(r"E:\DATN\camera-store")
TOML = ROOT / "ai" / "config" / "v3_final.toml"
GRID = [50, 100, 200]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def choose(values, scores):
    """Giống v3_chain.choose: lớn nhất; bằng nhau lấy giá trị đứng trước; trả (best, 'low'|'high'|None)."""
    best = max(values, key=lambda v: (scores[v], -values.index(v)))
    edge = "low" if best == values[0] else ("high" if best == values[-1] else None)
    return best, edge


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    logp = ROOT / "results" / "v3" / f"chot_itemknn_{stamp}.log"
    logp.parent.mkdir(parents=True, exist_ok=True)
    assert not logp.exists()
    lf = open(logp, "w", encoding="utf-8")

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    text = TOML.read_text(encoding="utf-8")
    assert "itemknn" not in tomllib.loads(text), "DỪNG: v3_final.toml đã có [itemknn]"
    kdir = SRC / "results" / "v3" / f"itemknn_{a.label}"
    log(f"chot_itemknn_v3 | {stamp} | đọc {kdir} | ghi {TOML}")
    scores, rows = {}, {}
    for k in GRID:
        d = kdir / f"itemknn_k{k}"
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        c = json.loads((d / "config_used.json").read_text(encoding="utf-8"))
        assert c["config"]["k"] == k and float(c["config"]["shrink"]) == 0.0 and c["model"] == "ItemKNN"
        assert not c["git"]["dirty"] and not r["git_at_finish"]["dirty"], f"git bẩn: {d}"
        nd = r["val"]["full"]["ndcg@20"]
        assert abs(nd - r["best_val_ndcg@20_during_training"]) < 1e-12, (nd, r["best_val_ndcg@20_during_training"])
        ck = SRC / r["checkpoint"]
        rows[k] = {"dir": f"results/v3/itemknn_{a.label}/itemknn_k{k}", "ndcg20": nd,
                   "recall20": r["val"]["full"]["recall@20"], "checkpoint": r["checkpoint"], "ckpt_sha256": sha256(ck),
                   "git": c["git"]["commit"]}
        scores[k] = nd
        log(f"  k = {k:>3}: NDCG@20 val {nd:.6f} | Recall@20 {rows[k]['recall20']:.6f} | git {c['git']['commit'][:7]} sạch"
            f" | checkpoint {ck.name} sha256 {rows[k]['ckpt_sha256'][:12]}")
    best, edge = choose(GRID, scores)
    log(f"Chọn k = {best} (NDCG@20 val lớn nhất; bằng nhau lấy giá trị đứng trước) | ở biên: {edge}")
    if edge:
        log("  Ở biên: kế hoạch mục 6.2 bước 6 không quy định điểm thêm cho ItemKNN -> chỉ ghi lại, không chạy thêm.")
    b = rows[best]
    grid = ", ".join(f'"{k}" = {scores[k]!r}' for k in GRID)
    block = ["", "# 11/11/2026 — thêm bởi ai/survey/v3/chot_itemknn_v3.py (quy tắc v3_eval_plan mục 6, 6.2 bước 6): "
             "chọn k theo NDCG@20 val, trước mặt nạ;", "# ItemKNN tất định (không seed). KHÔNG chấm test khi chọn.",
             "[itemknn]", f"k = {best}", "shrink = 0.0", f'run_dir = "{b["dir"]}"', f'checkpoint = "{b["checkpoint"]}"',
             f'checkpoint_sha256 = "{b["ckpt_sha256"]}"', f"grid = {{ {grid} }}",
             f'at_edge = "{edge or "khong"}"',
             'note = "ở biên thì chỉ ghi lại: mục 6.2 bước 6 không quy định điểm thêm cho ItemKNN"' if edge else
             'note = "không ở biên"', ""]
    new = text.rstrip("\n") + "\n" + "\n".join(block)
    assert tomllib.loads(new)["itemknn"]["k"] == best
    TOML.write_text(new, encoding="utf-8", newline="\n")
    log(f"-> đã thêm [itemknn] vào {TOML} (commit riêng file này trước khi chấm test ItemKNN)")
    lf.close()


if __name__ == "__main__":
    main()
