"""
dem_ngam_l.py -- Đếm thân và ống ngàm L (l_mount) trong catalog và trong ma trận M, và mức của thân 23665 (Panasonic
LUMIX S5, thân của người minh họa mặt nạ 115) với mọi ống trong M. Viết 12/12/2026. Chỉ đọc, không đổi dữ liệu.

Dùng RecommenderCore như dịch vụ (cùng Bảng thuộc tính, cùng tập thân / ống trong M, cùng luật).

Chạy (từ thư mục camera-store-nop):
  ai\\.venv\\Scripts\\python.exe ai/service/dem_ngam_l.py --label <nhãn>
Kết quả: results/service/dem_ngam_l_<nhãn>/ (log, summary.json).
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
sys.path.insert(0, str(HERE))
import common_05 as C    # noqa: E402
import eval_05 as E      # noqa: E402
from core import RecommenderCore  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

NGAM = "l_mount"
THAN = 23665


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--label", required=True)
    a = ap.parse_args()
    out = C.RESULTS_DIR / "service" / f"dem_ngam_l_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    log = E.Log(out / f"dem_{E.now_tag()}.log")
    log(f"dem_ngam_l | emb {a.emb_dir} | git {E.git_state()} | script sha256 {E.sha256(__file__)}")
    core = RecommenderCore(C.ROOT / a.emb_dir, device="cpu", log=log)
    at, ctx = core.attrs, core.ctx

    def co_ngam(i):
        return NGAM in (at[i]["mount"] or "").split("|")

    than_cat = [i for i in range(len(at)) if at[i]["item_type"] == "than" and co_ngam(i)]
    ong_cat = [i for i in range(len(at)) if at[i]["item_type"] == "ong" and co_ngam(i)]
    than_m = sorted(i for i in ctx.bodies_in_m if at[i]["mount"] == NGAM)
    ong_m = sorted(i for i in ctx.lenses_in_m if at[i]["mount"] == NGAM)
    ong_ngoai = [i for i in ong_cat if i not in ctx.lenses_in_m]
    res = {"git": E.git_state(), "ngam": NGAM,
           "than_catalog": len(than_cat), "ong_catalog": len(ong_cat),
           "than_trong_M": len(than_m), "ong_trong_M": len(ong_m),
           "ong_ngam_l_ngoai_M": [{"item_id": i, "mount": at[i]["mount"], "uncertain": at[i]["uncertain"],
                                   "title": at[i]["title"][:90]} for i in ong_ngoai],
           "than_trong_M_ds": [{"item_id": i, "title": at[i]["title"][:90]} for i in than_m]}
    log(f"ngàm {NGAM}: thân trong catalog {len(than_cat)}, trong M {len(than_m)}; ống trong catalog {len(ong_cat)}, "
        f"trong M {len(ong_m)} (ngoài M {len(ong_ngoai)})")
    for x in res["than_trong_M_ds"]:
        log(f"  thân trong M: {x['item_id']} {x['title']}")
    for i in ong_m:
        lev, rid, _ = core._level(THAN, i)
        log(f"  ống ngàm L trong M: {i} {at[i]['title'][:90]} | mức với thân {THAN}: {lev} (luật {rid or '-'})")
    res["ong_trong_M_ds"] = [{"item_id": i, "title": at[i]["title"][:90], "muc_voi_23665": core._level(THAN, i)[0]}
                             for i in ong_m]
    for x in res["ong_ngam_l_ngoai_M"]:
        log(f"  ống ngàm L ngoài M: {x['item_id']} mount={x['mount']} không chắc={x['uncertain']} {x['title']}")
    muc = Counter(core._level(THAN, l)[0] for l in ctx.lenses_in_m)
    m1 = sum((THAN, l) in ctx.m1 for l in ctx.lenses_in_m)
    res["than_23665"] = {"title": at[THAN]["title"][:90], "mount": at[THAN]["mount"], "in_M": THAN in ctx.bodies_in_m,
                         "muc_voi_ong_trong_M": dict(muc), "m1": m1, "n_lenses_m1": core.m1_per_body.get(THAN, 0)}
    log(f"thân {THAN} ({at[THAN]['mount']}, trong M: {THAN in ctx.bodies_in_m}) với {len(ctx.lenses_in_m):,} ống trong M: "
        f"mức {dict(muc)}; M = 1: {m1}")
    (out / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"-> {out / 'summary.json'}")
    log.close()


if __name__ == "__main__":
    main()
