"""
chon_nguoi_mat_na.py -- Chọn người minh họa mặt nạ cho chương 3 theo quy tắc cố định. Viết 11/12/2026.

Lý do: với vector Gói mô hình (v3), người 409 không có ống nào bị mặt nạ gỡ khỏi top-10 (n5 thì có Canon EF 24-70mm).
Quy tắc: chế độ all_history (mặc định của demo); người có đúng 1 thân (thân trong cả lịch sử) và thân đó nằm trong M;
top-10 trước mặt nạ có ít nhất 1 ống bị mặt nạ gỡ (mask.n_blocked_in_topk_before_mask >= 1); lấy người có mã nhỏ nhất.
Duyệt người theo mã tăng dần, dừng ở người đầu tiên thỏa. Top-10 trước mặt nạ tính bằng đúng lệnh core.recommend dùng
(E.full_rank với hàm điểm không mặt nạ, cùng tập loại trừ).

Quy tắc 12/12/2026 (--quy-tac 1212, mặc định; quy tắc 11/12 cho người 25, cả 4 ống bị gỡ chỉ cần ngàm chuyển và hạng 1
sau mặt nạ là ống "không chắc" ngàm): thêm hai điều kiện
  (c) trong các ống bị gỡ khỏi top-10 có ít nhất 1 ống ở mức `incompatible` với thân đó (core._level), không tính ống
      chỉ ở mức `requires_adapter`;
  (d) top-10 sau mặt nạ không có ống "không chắc" ngàm (cột uncertain của Bảng thuộc tính, QĐ 4).
--quy-tac 1112 chạy đúng quy tắc cũ.

Chạy: ai\\.venv\\Scripts\\python.exe ai/service/chon_nguoi_mat_na.py --label <nhãn>
Kết quả: results/service/chon_nguoi_mat_na_<nhãn>/ (log, summary.json).
"""

import argparse
import json
import sys
from pathlib import Path

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
sys.path.insert(0, str(HERE))
import common_05 as C    # noqa: E402
import eval_05 as E      # noqa: E402
from core import RecommenderCore  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--label", required=True)
    ap.add_argument("--quy-tac", choices=["1112", "1212"], default="1212")
    a = ap.parse_args()
    out = C.RESULTS_DIR / "service" / f"chon_nguoi_mat_na_{a.label}"
    out.mkdir(parents=True, exist_ok=False)
    log = E.Log(out / f"chon_{E.now_tag()}.log")
    log(f"chon_nguoi_mat_na | quy tắc {a.quy_tac} | emb {a.emb_dir} | git {E.git_state()} | script sha256 {E.sha256(__file__)}")
    core = RecommenderCore(C.ROOT / a.emb_dir, device="cpu", log=log)
    mode = "all_history"
    v = core.views["history"]
    ung_vien = sorted(u for u, bs in v.bodies.items() if len(bs) == 1 and next(iter(bs)) in core.ctx.bodies_in_m)
    log(f"người có đúng 1 thân (cả lịch sử) và thân đó trong M: {len(ung_vien):,}")
    n_xet = 0
    n_loai = {"khong_go": 0, "chi_requires_adapter": 0, "con_ong_khong_chac": 0}

    def khong_chac(i):
        return core.attrs[i]["item_type"] == "ong" and core.attrs[i]["uncertain"] == "True"

    for u in ung_vien:
        n_xet += 1
        r = core.recommend(u, 10, mode)
        if r["mask"]["n_blocked_in_topk_before_mask"] == 0:
            n_loai["khong_go"] += 1
            continue
        b = next(iter(v.bodies[u]))
        muc_go = {x["item_id"]: core._level(b, x["item_id"])[0] for x in r["mask"]["blocked_in_topk_before_mask"]}
        if a.quy_tac == "1212":
            if "incompatible" not in muc_go.values():
                n_loai["chi_requires_adapter"] += 1
                continue
            if any(khong_chac(it["item_id"]) for it in r["items"]):
                n_loai["con_ong_khong_chac"] += 1
                continue
        sp = core._split(u, mode)
        top0 = E.full_rank(lambda uids: core.eU[uids] @ core.eI.T, sp, core.pi, k_max=10, k_list=[10],
                           device=core.device)["top"][0].tolist()
        S = (core.eU[u] @ core.eI.T)
        go = [x["item_id"] for x in r["mask"]["blocked_in_topk_before_mask"]]
        res = {"user_id": u, "quy_tac": a.quy_tac, "n_xet": n_xet, "n_loai": n_loai, "muc_ong_bi_go": muc_go, "than": core.item_brief(b), "than_source": core.source(u, b),
               "n_ong_bi_chan": r["mask"]["n_lenses_blocked"], "ong_bi_go": r["mask"]["blocked_in_topk_before_mask"],
               "top10_truoc_mat_na": [{"rank": k + 1, **core.item_brief(i), "score": float(S[i]),
                                        "bi_go": i in go} for k, i in enumerate(top0)],
               "top10_sau_mat_na": [{"rank": it["rank"], "item_id": it["item_id"], "title": it["title"],
                                     "type": it["type"], "score": it["score"],
                                     "co_cau": it["explanation"] is not None,
                                     "khong_chac": khong_chac(it["item_id"]),
                                     "ong_ngoai_m": it["type"] == "ong" and it["item_id"] not in core.ctx.lenses_in_m,
                                     "cau": it["explanation"] and it["explanation"]["text"]} for it in r["items"]],
               "bodies": core.user_bodies(u, mode)}
        log(f"người {u} (xét {n_xet} người): thân {b} {res['than']['title'][:60]} ({res['than_source']}), chặn "
            f"{res['n_ong_bi_chan']} ống; ống bị gỡ khỏi top-10: {[(i, muc_go[i], core.attrs[i]['title'][:50]) for i in go]}")
        log(f"  bỏ qua trước đó: {n_loai}")
        log("  trước mặt nạ: " + ", ".join(f"{x['rank']}.{x['item_id']}{'(gỡ)' if x['bi_go'] else ''}"
                                            for x in res["top10_truoc_mat_na"]))
        log("  sau mặt nạ  : " + ", ".join(f"{x['rank']}.{x['item_id']}{'(câu)' if x['co_cau'] else ''}"
                                            f"{'(không chắc)' if x['khong_chac'] else ''}"
                                            f"{'(ngoài M)' if x['ong_ngoai_m'] else ''}"
                                            for x in res["top10_sau_mat_na"]))
        break
    else:
        res = {"user_id": None, "quy_tac": a.quy_tac, "n_xet": n_xet, "n_loai": n_loai}
        log("không người nào thỏa quy tắc")
    (out / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"-> {out / 'summary.json'}")
    log.close()


if __name__ == "__main__":
    main()
