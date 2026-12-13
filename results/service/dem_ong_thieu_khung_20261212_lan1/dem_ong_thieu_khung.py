"""
dem_ong_thieu_khung.py -- Chỉ đọc. Trong các ống thuộc ma trận M: đếm ống có khung = khong_ro trong Bảng thuộc tính
(ai/data/kg/item_attributes.csv, đầu ra M2) mà tiêu đề có chữ chỉ khung (full-frame, FF, FX, DX, APS-C), tách theo ngàm;
đếm số ô M đang `unknown` của các ống đó (theo compat_pairs.csv, đầu ra M3), tách theo luật. Viết 12/12/2026.
Chạy từ E:\\DATN\\camera-store-nop: ai\\.venv\\Scripts\\python.exe <script> --out <thư mục mới>
"""
import argparse, csv, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "ai" / "pipeline")); sys.path.insert(0, str(ROOT / "ai" / "service"))
import eval_05 as E                     # noqa: E402
from core import RecommenderCore        # noqa: E402
sys.stdout.reconfigure(encoding="utf-8")
MAU = {"full_frame": r"full[\s-]?frame", "FF": r"\bFF\b", "FX": r"\bFX\b", "DX": r"\bDX\b", "APS-C": r"\baps[\s-]?c\b"}
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=False)
log = E.Log(out / f"dem_{E.now_tag()}.log")
log(f"dem_ong_thieu_khung | git {E.git_state()} | script sha256 {E.sha256(__file__)}")
core = RecommenderCore(ROOT / "results/service/emb_v3_s1_goi", device="cpu", log=log)
at, ctx = core.attrs, core.ctx
L = sorted(ctx.lenses_in_m)
khung = Counter((at[l]["khung"] or "khong_ro") for l in L)
log(f"ống trong M: {len(L):,}; khung trong Bảng thuộc tính: {dict(khung)}")
kr = [l for l in L if (at[l]["khung"] or "khong_ro") == "khong_ro"]
thieu = {}
for l in kr:
    hit = [k for k, p in MAU.items() if re.search(p, at[l]["title"], re.I)]
    if hit:
        thieu[l] = hit
theo_ngam = Counter(at[l]["mount"] for l in thieu)
theo_mau = Counter(k for h in thieu.values() for k in h)
log(f"ống khung khong_ro: {len(kr):,}; trong đó tiêu đề có chữ chỉ khung: {len(thieu):,}")
log(f"  theo ngàm: {dict(theo_ngam.most_common())}")
log(f"  theo chữ (một ống có thể nhiều chữ): {dict(theo_mau)}")
o_unk = defaultdict(Counter); o_unk_all = Counter(); n_unk_total = 0
with open(ROOT / "ai/data/kg/compat_pairs.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["level"] != "unknown" or r["lens_uncertain"] != "0":
            continue
        b, l = int(r["body_iid"]), int(r["lens_iid"])
        if b not in ctx.bodies_in_m or l not in ctx.lenses_in_m:
            continue
        n_unk_total += 1
        if l in thieu:
            o_unk[at[l]["mount"]][r["rule_id"]] += 1; o_unk_all[r["rule_id"]] += 1
log(f"ô M = unknown (thân và ống trong M): {n_unk_total:,}; trong đó của các ống thiếu khung trên: "
    f"{sum(o_unk_all.values()):,} (theo luật {dict(o_unk_all)})")
for m, c in sorted(o_unk.items(), key=lambda x: -sum(x[1].values())):
    log(f"  {m}: {sum(c.values()):,} ô, {theo_ngam[m]} ống")
for l in sorted(thieu, key=lambda x: (at[x]["mount"], x)):
    log(f"  ống {l} [{at[l]['mount']}] {thieu[l]} {at[l]['title'][:90]}")
res = {"git": E.git_state(), "n_lenses_in_M": len(L), "khung": dict(khung), "n_khong_ro": len(kr), "n_thieu": len(thieu),
       "theo_ngam": dict(theo_ngam), "theo_chu": dict(theo_mau), "n_unknown_cells_total": n_unk_total,
       "unknown_cells_cua_ong_thieu": {m: dict(c) for m, c in o_unk.items()},
       "ong": [{"item_id": l, "mount": at[l]["mount"], "chu": thieu[l], "title": at[l]["title"][:120]} for l in thieu]}
(out / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
log(f"-> {out / 'summary.json'}"); log.close()
