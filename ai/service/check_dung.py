"""
check_dung.py -- Bảng "tính đúng" của dịch vụ (chương 3) so với output notebook tổng (Kaggle) dựng cùng Gói mô hình.
Viết 11/12/2026. Không qua HTTP: gọi thẳng RecommenderCore (cùng hàm app.py gọi), chế độ train_val (như notebook và như
lúc chấm test: bỏ sản phẩm train + val; thân cho mặt nạ và giải thích lấy trong train; câu "bạn đã mua").

(a) --phan a: 4 người notebook chọn ở M9 (409; người ≥ 2 thân cùng ngàm; người có thân ngoài M; người không thân):
    top-10 đúng thứ tự và điểm so với out/M9_top10_4_nguoi.csv (dòng LightGCN); câu, b*, ρ, c* so với
    out/M11_cau_giai_thich_4_nguoi.csv (ống không có dòng trong csv thì dịch vụ phải trả null); người 409 so thêm từng
    trường với out/M11_dau_ra_dich_vu_409.json.
    Lưu ý: M9_top10 là top-10 TRƯỚC mặt nạ, dịch vụ trả top-10 SAU mặt nạ. Hai danh sách so được khi không ống nào trong
    top-10 trước mặt nạ bị chặn (mask.n_blocked_in_topk_before_mask = 0); script kiểm điều đó, khác thì ghi "không so được".
    Ghi kèm phản hồi chế độ mặc định all_history của 409, 47, 178, 1476, 0, 86 (số cho chương 3, không so).
(b) --phan b: cả 67.661 người, recommend(u, k=20, "train_val"). Hạng sản phẩm test = vị trí của nó trong top-20 dịch vụ
    trả về (không có trong top-20 thì ghi 21: mọi chỉ số @10, @20 của người đó bằng 0, như hạng thật > 20).
    Recall@10/20, NDCG@10/20: eval_05.per_user_metrics; CVR@10: eval_05.cvr_from_top (thân trong train). So với dòng
    LightGCN / mat_na_qd49 của out/E1_E2_so_chuong_2.csv (cột "notebook", làm tròn 6 chữ số).
    --ref-test-dir (tùy chọn, vd results/v3/test_lightgcn_20261107_lan1): so thêm với result.json (số đủ chữ số) và so
    top-20 từng người với test_mat_na_qd49_top20_full.npy, hạng (cắt ở 21) với test_mat_na_qd49_rank_full.npy (sha256
    kiểm với result.json). Người lệch: như diag_mismatch.py, in điểm các sản phẩm đổi chỗ theo vector dịch vụ (CPU, một
    hàng), theo vector lúc chấm test (emb_s<seed>.npz, CPU một hàng, và GPU lô 1.024 người nếu có GPU), và π.

Chạy (từ thư mục camera-store):
  ai\\.venv\\Scripts\\python.exe ai/service/check_dung.py --nb-out <kmain_out_v9/out> --label <nhãn> --phan a
  ai\\.venv\\Scripts\\python.exe ai/service/check_dung.py --nb-out <...> --label <nhãn> --phan b --ref-test-dir <...>
Kết quả: results/service/check_dung_<phần>_<nhãn>/ (thư mục mới): log, summary.json.
"""

import argparse
import csv
import importlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
sys.path.insert(0, str(HERE))
import common_05 as C    # noqa: E402
import eval_05 as E      # noqa: E402
from core import RecommenderCore  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

LAT = importlib.import_module("08b_latency")
BR = "mat_na_qd49"
USERS_CH3 = [409, 47, 178, 1476, 0, 86]          # hồ sơ chương 3 dùng (mục 3.4.3, 3.5, 3.6.1)
TOL = 1e-6


def _none(x):
    return None if x in ("", None) or (isinstance(x, float) and math.isnan(x)) else x


# -- (a) ----------------------------------------------------------------------------

def phan_a(core, nb, out_dir, log):
    m9 = [r for r in csv.DictReader(open(nb / "M9_top10_4_nguoi.csv", encoding="utf-8")) if r["mo_hinh"] == "LightGCN"]
    m11 = list(csv.DictReader(open(nb / "M11_cau_giai_thich_4_nguoi.csv", encoding="utf-8")))
    dv409 = json.loads((nb / "M11_dau_ra_dich_vu_409.json").read_text(encoding="utf-8"))
    users = sorted({int(r["uid"]) for r in m9}, key=lambda u: (u != 409, u))
    log(f"(a) người của notebook (M9): {users}; M11 có {len(m11)} câu")
    res, n_loi = {"users": {}}, 0
    for u in users:
        r = core.recommend(u, 10, "train_val")
        nb_top = sorted((int(x["hang"]), int(x["iid"]), float(x["diem"])) for x in m9 if int(x["uid"]) == u)
        dv_top = [it["item_id"] for it in r["items"]]
        nb_ids = [i for _, i, _ in nb_top]
        so_duoc = r["mask"]["n_blocked_in_topk_before_mask"] == 0
        top_ok = dv_top == nb_ids
        d_diem = max(abs(it["score"] - d) for it, (_, _, d) in zip(r["items"], nb_top))
        cau_nb = {int(x["lens"]): x for x in m11 if int(x["uid"]) == u}
        n_cau, n_cau_ok, lech = 0, 0, []
        for it in r["items"]:
            a, s = it["explanation"], cau_nb.get(it["item_id"])
            n_cau += a is not None
            if a is None and s is None:
                continue
            ok = (a is not None and s is not None and a["text"] == s["cau"] and a["b_star"] == int(s["b_star"])
                  and a["rho"] == s["rho"] and a["c_star"] == _none(s["c_star"]) and a["verified"] and not a["errors"]
                  and json.loads(s["loi"]) == [])
            n_cau_ok += ok
            if not ok:
                lech.append({"l": it["item_id"], "dich_vu": a and a["text"], "notebook": s and s["cau"]})
        dong = {"top10_dich_vu": dv_top, "top10_notebook_M9": nb_ids, "so_duoc": so_duoc, "top10_trung": top_ok,
                "max_abs_diem": d_diem, "n_bi_chan": r["mask"]["n_lenses_blocked"], "n_cau_dich_vu": n_cau,
                "n_cau_notebook": len(cau_nb), "n_cau_trung": n_cau_ok, "cau_lech": lech, "n_bodies": r["n_bodies"]}
        loi = (not so_duoc) or (not top_ok) or d_diem > TOL or lech or n_cau_ok != len(cau_nb)
        n_loi += bool(loi)
        log(f"  người {u:>5}: top-10 {'TRÙNG' if top_ok else 'LỆCH'} M9 ({'so được' if so_duoc else 'KHÔNG SO ĐƯỢC: có ống bị chặn trong top-10 trước mặt nạ'}) | "
            f"|Δ điểm| lớn nhất {d_diem:.2e} | chặn {dong['n_bi_chan']} ống | câu: dịch vụ {n_cau}, notebook "
            f"{len(cau_nb)}, trùng từng chữ + b*, ρ, c* {n_cau_ok}, lệch {len(lech)}")
        if not top_ok:
            log(f"    dịch vụ {dv_top}\n    M9      {nb_ids}")
        for x in lech:
            log(f"    LỆCH câu ống {x['l']}: {json.dumps(x, ensure_ascii=False)}")
        res["users"][str(u)] = dong
        if u == 409:
            n_ok, n_tr = 0, 0
            for it, g in zip(r["items"], dv409["goi_y"]):
                n_tr += 1
                n_ok += (it["rank"] == g["hang"] and it["item_id"] == g["item_id"] and it["type"] == g["loai"]
                         and round(it["score"], 4) == g["diem"]
                         and (it["explanation"] and it["explanation"]["text"]) == g["giai_thich"])
            ok409 = n_ok == n_tr == len(dv409["goi_y"]) and dv409["so_ong_bi_chan"] == r["mask"]["n_lenses_blocked"]
            res["dau_ra_409"] = {"n_dong": n_tr, "n_dong_trung": n_ok,
                                 "so_ong_bi_chan": [dv409["so_ong_bi_chan"], r["mask"]["n_lenses_blocked"]], "trung": ok409}
            log(f"  người 409 so M11_dau_ra_dich_vu_409.json: {n_ok}/{n_tr} dòng trùng (hạng, item_id, loại, điểm 4 chữ số, "
                f"câu); ống bị chặn notebook {dv409['so_ong_bi_chan']}, dịch vụ {r['mask']['n_lenses_blocked']} -> "
                f"{'TRÙNG' if ok409 else 'LỆCH'}")
    res["n_nguoi_trung"] = len(users) - n_loi
    log(f"(a) KẾT QUẢ: {len(users) - n_loi}/{len(users)} người trùng hoàn toàn (top-10, điểm, câu); đầu ra JSON của 409 "
        f"{'TRÙNG' if res['dau_ra_409']['trung'] else 'LỆCH'}")
    ch3 = {}
    for mode in ("all_history", "train_val"):
        for u in USERS_CH3:
            ch3[f"{u}_{mode}"] = {"recommend": core.recommend(u, 10, mode), "bodies": core.user_bodies(u, mode)}
    (out_dir / "phan_hoi_6_ho_so.json").write_text(json.dumps(ch3, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"  phản hồi /recommend, /users/<id>/bodies (gọi thẳng core) của {USERS_CH3}, hai chế độ -> phan_hoi_6_ho_so.json")
    return res


# -- (b) ----------------------------------------------------------------------------

def load_ref(test_dir, seed, meta, log):
    d = Path(test_dir) / f"lightgcn_s{seed}"
    r = json.loads((d / "result.json").read_text(encoding="utf-8"))[BR]
    assert r["checkpoint"]["dir"] == meta["run_dir"], r["checkpoint"]
    arr = {}
    for nm in ("users", "top20_full", "rank_full"):
        fn = d / f"test_{BR}_{nm}.npy"
        assert E.sha256(fn) == r["arrays_sha256"][fn.name], f"sha256 khác result.json: {fn}"
        arr[nm] = np.load(fn)
    emb = Path(test_dir) / f"emb_s{seed}.npz"
    emb_ok = emb.exists() and E.sha256(emb) == r["checkpoint"]["embeddings_sha256"]
    log(f"  kết quả đã lưu: {d} (checkpoint {r['checkpoint']['dir']}, vector lúc chấm sha256 "
        f"{r['checkpoint']['embeddings_sha256'][:12]}…; {emb.name} {'có, sha256 khớp' if emb_ok else 'KHÔNG dùng được'})")
    return r, arr, (emb if emb_ok else None)


def phan_b(core, nb, out_dir, log, ref_test_dir):
    users = np.arange(C.N_USERS)
    pos = np.array([core.test[u] for u in users.tolist()], np.int64)
    top = np.zeros((C.N_USERS, 20), np.int64)
    t = time.time()
    for u in users.tolist():
        r = core.recommend(u, 20, "train_val")
        top[u] = [it["item_id"] for it in r["items"]]
        if (u + 1) % 10000 == 0:
            log(f"  {u + 1:,} người ({time.time() - t:.0f}s)")
    np.save(out_dir / "top20_dich_vu_train_val.npy", top)
    hit = top == pos[:, None]
    rank = np.where(hit.any(1), hit.argmax(1) + 1, 21)
    pu = E.per_user_metrics(rank, top, pos, k_list=[10, 20])
    m = E.mean_metrics(pu)
    cvr = E.cvr_from_top(users, top, core.bodies, core.item_type, core.ctx, k_list=[10])[0]
    so = {"R@10": m["recall@10"], "N@10": m["ndcg@10"], "R@20": m["recall@20"], "N@20": m["ndcg@20"],
          "CVR@10": cvr["cvr@10"]}
    log(f"  dịch vụ, {C.N_USERS:,} người ({time.time() - t:.0f}s): " + ", ".join(f"{k} {v:.6f}" for k, v in so.items())
        + f" | CVR@10: {cvr['cvr_n_violations@10']:,} vi phạm / {cvr['cvr_n_lenses@10']:,} ống chấm được, "
          f"{cvr['cvr_n_users@10']:,} người")
    e12 = {row["chỉ số"]: float(row["notebook"]) for row in csv.DictReader(open(nb / "E1_E2_so_chuong_2.csv", encoding="utf-8"))
           if row["mô hình"] == "LightGCN" and row["nhánh"] == BR}
    bang = []
    for k, v in so.items():
        nbv = e12[k]
        bang.append({"chi_so": k, "dich_vu": v, "notebook_E1_E2": nbv, "trung_6_chu_so": round(v, 6) == nbv})
    res = {"chi_so": so, "cvr_n": {k: cvr[k] for k in ("cvr_n_users@10", "cvr_n_lenses@10", "cvr_n_violations@10")},
           "bang": bang}
    if ref_test_dir:
        r, arr, emb = load_ref(ref_test_dir, core.meta["seed"], core.meta, log)
        full = {"R@10": r["full"]["recall@10"], "N@10": r["full"]["ndcg@10"], "R@20": r["full"]["recall@20"],
                "N@20": r["full"]["ndcg@20"], "CVR@10": r["cvr"]["cvr@10"]}
        for b in bang:
            b["v3_result_json"] = full[b["chi_so"]]
            b["abs_lech_v3"] = abs(b["dich_vu"] - full[b["chi_so"]])
        row = {int(u): i for i, u in enumerate(arr["users"].tolist())}
        sv_top = arr["top20_full"][[row[u] for u in users.tolist()]]
        sv_rank = np.minimum(arr["rank_full"][[row[u] for u in users.tolist()]], 21)
        lech10 = np.flatnonzero((sv_top[:, :10] != top[:, :10]).any(1))
        lech20 = np.flatnonzero((sv_top != top).any(1))
        lech_rank = np.flatnonzero(sv_rank != rank)
        res["so_top_luu"] = {"n_top10_trung": int(C.N_USERS - len(lech10)), "n_top20_trung": int(C.N_USERS - len(lech20)),
                             "n_hang_trung": int(C.N_USERS - len(lech_rank)), "users_lech_top10": lech10.tolist(),
                             "users_lech_top20": lech20.tolist(), "users_lech_hang": lech_rank.tolist()}
        log(f"  so với mảng đã lưu của lần chấm test: top-10 trùng đúng thứ tự {C.N_USERS - len(lech10):,}/{C.N_USERS:,} "
            f"người; top-20 trùng {C.N_USERS - len(lech20):,}; hạng sản phẩm test (cắt ở 21) trùng "
            f"{C.N_USERS - len(lech_rank):,}")
        res["chan_doan"] = chan_doan(core, sv_top, top, sorted(set(lech20.tolist()) | set(lech_rank.tolist())), emb, log)
    log("\n  Bảng (LightGCN + mặt nạ QĐ 4-9, tập kiểm tra, train_val):")
    for b in bang:
        log(f"    {b['chi_so']:<7} dịch vụ {b['dich_vu']:.6f} | notebook E1_E2 {b['notebook_E1_E2']:.6f} "
            f"{'TRÙNG' if b['trung_6_chu_so'] else 'LỆCH'} (6 chữ số)"
            + (f" | result.json v3 {b['v3_result_json']:.9f}, |Δ| {b['abs_lech_v3']:.2e}" if "v3_result_json" in b else ""))
    res["n_chi_so_trung"] = sum(b["trung_6_chu_so"] for b in bang)
    log(f"(b) KẾT QUẢ: {res['n_chi_so_trung']}/{len(bang)} chỉ số trùng notebook E1_E2 (6 chữ số)")
    return res


def chan_doan(core, sv_top, top, users, emb, log, max_in=50):
    """Như diag_mismatch.py: với người lệch, điểm các sản phẩm khác vị trí theo nhiều cách tính, và π."""
    if not users:
        return []
    pi = E.tie_keys()
    eU2 = eI2 = None
    if emb is not None:
        z = np.load(emb)
        eU2, eI2 = torch.as_tensor(z["eU"]), torch.as_tensor(z["eI"])
    gpu = torch.cuda.is_available() and eU2 is not None
    rows = []
    log(f"  chẩn đoán {len(users)} người lệch (in tối đa {max_in}):")
    for n, u in enumerate(users):
        a, s = top[u].tolist(), sv_top[u].tolist()
        items = sorted({x for k in range(20) if a[k] != s[k] for x in (a[k], s[k])})
        ways = {"dich_vu_cpu_1hang": (core.eU[u:u + 1] @ core.eI.T)[0]}
        if eU2 is not None:
            ways["luc_cham_cpu_1hang"] = (eU2[u:u + 1] @ eI2.T)[0]
        if gpu:
            st = (u // 1024) * 1024
            ways["luc_cham_gpu_lo1024"] = (eU2[st:st + 1024].cuda() @ eI2.T.cuda()).cpu()[u - st]
        d = {"u": u, "vi_tri_lech": [k + 1 for k in range(20) if a[k] != s[k]], "dich_vu": a, "da_luu": s,
             "cung_tap_top20": sorted(a) == sorted(s), "items": items,
             "diem": {nm: {str(i): float(v[i]) for i in items} for nm, v in ways.items()},
             "pi": {str(i): int(pi[i]) for i in items}}
        d["chenh_lon_nhat"] = {nm: (max(x.values()) - min(x.values())) if x else 0.0 for nm, x in d["diem"].items()}
        rows.append(d)
        if n < max_in:
            log(f"    u {u}: hạng lệch {d['vi_tri_lech']}, cùng tập top-20 {d['cung_tap_top20']}; dịch vụ "
                f"{[a[k - 1] for k in d['vi_tri_lech']]}, đã lưu {[s[k - 1] for k in d['vi_tri_lech']]}")
            for nm, x in d["diem"].items():
                log(f"      {nm:<20}: " + ", ".join(f"{i}: {v!r}" for i, v in x.items())
                    + f" | chênh lớn nhất {d['chenh_lon_nhat'][nm]:.3e}")
            log(f"      π: {d['pi']}")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--nb-out", required=True, help="thư mục out/ của lần chạy notebook (vd kmain_out_v9/out)")
    ap.add_argument("--label", required=True)
    ap.add_argument("--phan", required=True, choices=["a", "b"])
    ap.add_argument("--ref-test-dir", default=None)
    a = ap.parse_args()
    nb = Path(a.nb_out)
    out_dir = C.RESULTS_DIR / "service" / f"check_dung_{a.phan}_{a.label}"
    out_dir.mkdir(parents=True, exist_ok=False)
    log = E.Log(out_dir / f"check_dung_{E.now_tag()}.log")
    meta = json.loads((C.ROOT / a.emb_dir / "meta.json").read_text(encoding="utf-8"))
    nb_sha = {f.name: E.sha256(f) for f in sorted(nb.glob("*")) if f.is_file()}
    log(f"check_dung | phần {a.phan} | emb {a.emb_dir} (seed {meta['seed']}, best.pt {meta['best_pt_sha256'][:12]}…, "
        f"embeddings {meta['embeddings_sha256'][:12]}…) | git {E.git_state()} | script sha256 {E.sha256(__file__)} | "
        f"core.py sha256 {E.sha256(HERE / 'core.py')} | máy {LAT.machine()}")
    log(f"output notebook: {nb}; sha256: " + ", ".join(f"{k} {v[:12]}…" for k, v in nb_sha.items()))
    core = RecommenderCore(C.ROOT / a.emb_dir, device="cpu", log=log)
    res = {"phan": a.phan, "git": E.git_state(), "emb_meta": meta, "nb_out": str(nb), "nb_sha256": nb_sha,
           "ref_test_dir": a.ref_test_dir}
    if a.phan == "a":
        res["a"] = phan_a(core, nb, out_dir, log)
    else:
        res["b"] = phan_b(core, nb, out_dir, log, a.ref_test_dir)
    (out_dir / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    log(f"-> {out_dir / 'summary.json'}")
    log.close()


if __name__ == "__main__":
    main()
