"""
xem_o_m.py -- Giải thích mức của một ô (thân, ống) trong ma trận M: in trường ngàm / khung của hai sản phẩm trong Bảng
thuộc tính (ai/data/kg/item_attributes.csv, đầu ra M2), dòng của cặp trong compat_pairs.csv (đầu ra M3), và lần lượt
các luật của ai/config/mount_rules.toml (thứ tự áp của M3): luật nào khớp đầu tiên. Viết 12/12/2026. Chỉ đọc.

Chạy (từ thư mục camera-store-nop):
  ai\\.venv\\Scripts\\python.exe ai/service/xem_o_m.py --body 23665 --lens 21085 --label <nhãn>
Kết quả: results/service/xem_o_m_<nhãn>/ (log, summary.json).
"""

import argparse
import csv
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
import common_05 as C    # noqa: E402
import eval_05 as E      # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

M03 = importlib.import_module("03_mount_compat")
RULES_TOML = C.ROOT / "ai" / "config" / "mount_rules.toml"
COT = ("iid", "parent_asin", "item_type", "mount", "khung", "may_phim", "mount_source", "evidence", "uncertain",
       "uncertain_reason", "cm_raw", "title")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--body", type=int, required=True)
    ap.add_argument("--lens", type=int, required=True)
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    out = C.RESULTS_DIR / "service" / f"xem_o_m_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    log = E.Log(out / f"xem_{E.now_tag()}.log")
    log(f"xem_o_m | thân {a.body}, ống {a.lens} | git {E.git_state()} | script sha256 {E.sha256(__file__)}")
    attr_f = C.DATA_DIR / "kg" / "item_attributes.csv"
    pairs_f = C.DATA_DIR / "kg" / "compat_pairs.csv"
    log(f"Bảng thuộc tính: {attr_f.relative_to(C.ROOT)} sha256 {E.sha256(attr_f)[:12]}… | luật: "
        f"{RULES_TOML.relative_to(C.ROOT)} sha256 {E.sha256(RULES_TOML)[:12]}…")
    rows = {}
    with open(attr_f, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["iid"]) in (a.body, a.lens):
                rows[int(r["iid"])] = {k: r[k] for k in COT}
    for i in (a.body, a.lens):
        log(f"  {i}: " + " | ".join(f"{k}={rows[i][k]!r}" for k in COT if k != "title") + f" | title={rows[i]['title'][:90]!r}")
    pair = None
    with open(pairs_f, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if int(r["body_iid"]) == a.body and int(r["lens_iid"]) == a.lens:
                pair = r
                break
    log(f"compat_pairs.csv (đầu ra M3): {pair}")
    rules = M03.Rules(RULES_TOML)
    b, l = rows[a.body], rows[a.lens]
    lev = rules.level(b["mount"], b["khung"] or "khong_ro", l["mount"], l["khung"] or "khong_ro", b["may_phim"] == "True")
    log(f"Rules.level (bộ áp luật M3, cũng là bộ dịch vụ dùng): {lev}")
    import tomllib
    raw = tomllib.loads(RULES_TOML.read_text(encoding="utf-8"))["rule"]
    log(f"các luật có lens_mount '=' (cùng ngàm), theo thứ tự trong file ({len(raw)} luật):")
    for k, x in enumerate(raw, 1):
        if x["lens_mount"] == "=":
            log(f"  {k:2d}. {x['id']}: body_mount={x['body_mount']} body_khung={x['body_khung']} "
                f"lens_khung={x['lens_khung']} -> {x['level']}")
    res = {"git": E.git_state(), "rows": rows, "compat_pairs": pair, "rules_level": list(lev)}
    (out / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"-> {out / 'summary.json'}")
    log.close()


if __name__ == "__main__":
    main()
