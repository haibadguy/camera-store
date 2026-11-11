"""
chot_itemknn_v3.py -- Chọn k của ItemKNN trên val và ghi [itemknn] vào ai/config/v3_final.toml (11/11/2026).

Quy tắc (docs/reviews/v3_eval_plan.md mục 3, 6, 6.2 bước 1 và 6): lưới k ∈ {50, 100, 200}, shrink 0; chỉ số chọn =
NDCG@20 full ranking trên val, trước mặt nạ (ItemKNN tất định: không seed, chạy một lần); bằng nhau tuyệt đối thì lấy
giá trị đứng trước trong lưới (hàm choose của v3_chain.py). Ở biên chỉ GHI LẠI (at_edge): mục 6.2 bước 6 không quy
định điểm thêm cho ItemKNN, nên script này không tự chạy thêm k nào.

Ví dụ: NDCG@20 val k 50 / 100 / 200 = 0,0196 / 0,0199 / 0,0207 -> chọn 200, ở biên trên ("high").

--them 400 --them-label 20261111 (11/11, kế hoạch chấm test mục 10.1a): nhóm quyết định thêm đúng một điểm k = 400 ở
biên trên (như s1b của các mô hình khác: thêm một lần). Đọc thêm results/v3/itemknn_<them-label>/itemknn_k400 ở CLONE,
chọn lại trên {50, 100, 200, 400} bằng cùng hàm choose, VIẾT LẠI khối [itemknn] (thêm repo, grid_dir, them). Vẫn ở
biên thì chỉ ghi lại, không thêm nữa.

Đọc (chỉ đọc) results/v3/itemknn_<nhãn>/itemknn_k<k>/result.json, config_used.json, checkpoint ở repo gốc
E:\\DATN\\camera-store. Ghi: thêm khối [itemknn] vào cuối ai/config/v3_final.toml của clone (DỪNG nếu đã có khối này)
và log results/v3/chot_itemknn_<thời điểm>.log. Commit file toml riêng (làm tay sau khi chạy).
Chạy (từ camera-store-test): E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/chot_itemknn_v3.py --label 20261106
  điểm thêm: ... chot_itemknn_v3.py --label 20261106 --them 400 --them-label 20261111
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
MARK = "# 11/11/2026 — thêm bởi ai/survey/v3/chot_itemknn_v3.py"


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
    ap.add_argument("--them", type=int, choices=[400], default=None, help="điểm thêm ở biên (kế hoạch 10.1a)")
    ap.add_argument("--them-label", default=None, help="nhãn thư mục itemknn_<nhãn> của điểm thêm (ở clone)")
    a = ap.parse_args()
    assert (a.them is None) == (a.them_label is None), "--them đi cùng --them-label"
    stamp = time.strftime("%Y%m%d_%H%M%S")
    logp = ROOT / "results" / "v3" / f"chot_itemknn_{stamp}.log"
    logp.parent.mkdir(parents=True, exist_ok=True)
    assert not logp.exists()
    lf = open(logp, "w", encoding="utf-8")

    def log(s=""):
        print(s, flush=True)
        lf.write(s + "\n")
        lf.flush()

    text = TOML.read_bytes().decode("utf-8")
    old = tomllib.loads(text).get("itemknn")
    if a.them is None:
        assert old is None, "DỪNG: v3_final.toml đã có [itemknn]"
        grid = list(GRID)
    else:
        assert old is not None and "them" not in old and old["at_edge"] == "high" and old["k"] == GRID[-1], \
            "DỪNG: chỉ thêm điểm một lần, khi lần chọn trước ở biên trên"
        assert text.count(MARK) == 1 and "[itemknn]" not in text[:text.index(MARK)], "khối [itemknn] không ở cuối file"
        grid = GRID + [a.them]
    kdir = SRC / "results" / "v3" / f"itemknn_{a.label}"
    log(f"chot_itemknn_v3 | {stamp} | đọc {kdir}" + (f" + clone itemknn_{a.them_label}/itemknn_k{a.them}" if a.them
                                                    else "") + f" | ghi {TOML}")
    scores, rows = {}, {}
    for k in grid:
        repo, lab = (ROOT, a.them_label) if k == a.them else (SRC, a.label)
        d = repo / "results" / "v3" / f"itemknn_{lab}" / f"itemknn_k{k}"
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        c = json.loads((d / "config_used.json").read_text(encoding="utf-8"))
        assert c["config"]["k"] == k and float(c["config"]["shrink"]) == 0.0 and c["model"] == "ItemKNN"
        assert not c["git"]["dirty"] and not r["git_at_finish"]["dirty"], f"git bẩn: {d}"
        nd = r["val"]["full"]["ndcg@20"]
        assert abs(nd - r["best_val_ndcg@20_during_training"]) < 1e-12, (nd, r["best_val_ndcg@20_during_training"])
        if k == a.them:          # cùng cấu hình lần k = 200 trừ k (wrapper đã kiểm; kiểm lại ở đây)
            c2 = json.loads((kdir / f"itemknn_k{GRID[-1]}" / "config_used.json").read_text(encoding="utf-8"))
            assert c["inputs_sha256"] == c2["inputs_sha256"] and (c["recbole"], c["torch"]) == (c2["recbole"], c2["torch"])
            assert all(c["config"].get(x) == c2["config"].get(x) for x in set(c["config"]) | set(c2["config"])
                       if x not in ("checkpoint_dir", "log_root", "k")), "cấu hình khác lần k = 200"
        ck = repo / r["checkpoint"]
        rows[k] = {"dir": f"results/v3/itemknn_{lab}/itemknn_k{k}", "repo": repo.as_posix(), "ndcg20": nd,
                   "recall20": r["val"]["full"]["recall@20"], "checkpoint": r["checkpoint"], "ckpt_sha256": sha256(ck),
                   "git": c["git"]["commit"]}
        scores[k] = nd
        log(f"  k = {k:>3}: NDCG@20 val {nd:.6f} | Recall@20 {rows[k]['recall20']:.6f} | git {c['git']['commit'][:7]} sạch"
            f" | checkpoint {ck.name} sha256 {rows[k]['ckpt_sha256'][:12]}")
    best, edge = choose(grid, scores)
    log(f"Chọn k = {best} (NDCG@20 val lớn nhất; bằng nhau lấy giá trị đứng trước) | ở biên: {edge}")
    if edge and a.them is None:
        log("  Ở biên: kế hoạch mục 6.2 bước 6 không quy định điểm thêm cho ItemKNN -> chỉ ghi lại, không chạy thêm.")
    elif edge:
        log(f"  Vẫn ở biên sau khi thêm k = {a.them}: chỉ ghi lại, không thêm nữa (kế hoạch chấm test 10.1a).")
    b = rows[best]
    gtxt = ", ".join(f'"{k}" = {scores[k]!r}' for k in grid)
    if a.them is None:
        note = ('note = "ở biên thì chỉ ghi lại: mục 6.2 bước 6 không quy định điểm thêm cho ItemKNN"' if edge else
                'note = "không ở biên"')
        extra = []
    else:
        note = (f'note = "lưới {{50, 100, 200}} chọn 200 ở biên trên -> nhóm thêm một điểm k = {a.them} (kế hoạch chấm '
                f'test 10.1a, 11/11); ' + ("vẫn ở biên: chỉ ghi lại, không thêm nữa" if edge else "hết ở biên") + '"')
        gd = ", ".join(f'"{k}" = "{rows[k]["repo"]}/{rows[k]["dir"]}"' for k in grid)
        extra = [f'repo = "{b["repo"]}"', f"grid_dir = {{ {gd} }}", f"them = [{a.them}]"]
    block = ["", MARK + " (quy tắc v3_eval_plan mục 6, 6.2 bước 6): "
             "chọn k theo NDCG@20 val, trước mặt nạ;", "# ItemKNN tất định (không seed). KHÔNG chấm test khi chọn."]
    if a.them is not None:
        block.append(f"# {stamp}: viết lại sau khi thêm k = {a.them} (chot_itemknn_v3.py --them, kế hoạch chấm test "
                     f"10.1a); lần chọn trước: k = {old['k']}, at_edge = {old['at_edge']}.")
    block += ["[itemknn]", f"k = {best}", "shrink = 0.0", f'run_dir = "{b["dir"]}"', f'checkpoint = "{b["checkpoint"]}"',
              f'checkpoint_sha256 = "{b["ckpt_sha256"]}"', f"grid = {{ {gtxt} }}",
              f'at_edge = "{edge or "khong"}"', note] + extra + [""]
    head = text if a.them is None else text[:text.index(MARK)]
    new = head.replace("\r\n", "\n").rstrip("\n") + "\n" + "\n".join(block)
    new = new.replace("\n", "\r\n")
    t2 = tomllib.loads(new)
    assert t2["itemknn"]["k"] == best
    assert {k: v for k, v in t2.items() if k != "itemknn"} == {k: v for k, v in tomllib.loads(text).items()
                                                               if k != "itemknn"}, "khối khác bị đổi"
    TOML.write_bytes(new.encode("utf-8"))
    log(f"-> đã thêm [itemknn] vào {TOML} (commit riêng file này trước khi chấm test ItemKNN)")
    lf.close()


if __name__ == "__main__":
    main()
