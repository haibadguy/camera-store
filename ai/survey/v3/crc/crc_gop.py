"""crc_gop.py -- Gộp kết quả CRC nhiều seed (thiết kế 5.1): trung bình ± độ lệch chuẩn mẫu (ddof = 1) qua seed.
Tách 08/11 từ cuối run_crc_v3.py (code giữ nguyên) để bước gộp chạy riêng, chỉ đọc summary_s<seed>.json đã lưu
(b4 chạy mỗi seed một tiến trình vì tiến trình hay chết do access violation, kế hoạch chấm test 8.5).
Chỉ dùng numpy; không nạp torch / dữ liệu."""
import numpy as np


def msd(v):
    v = np.asarray(v, dtype=np.float64)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else None, "per_seed": v.tolist()}


def f_(d, nd=4):
    return f"{d['mean']:.{nd}f}" + (f" ± {d['sd']:.{nd}f}" if d["sd"] is not None else "")


def aggregate(results, log):
    """results: {"s<seed>": dict của run_seed}. Trả agg (dict), in bảng ra log. Giống hệt khối gộp cũ của run_crc_v3."""
    agg = {}
    R = list(results.values())
    log(f"\n################ GỘP {len(R)} SEED (trung bình ± độ lệch chuẩn mẫu, ddof = 1) ################")
    agg["H_size"] = msd([r["H_size"] for r in R])
    agg["sim_L_norm0"] = msd([r["sim_L_norm0"] for r in R])
    agg["deploy"] = {k: {x: msd([r["deploy"][k][x] for r in R]) for x in ("lamA", "cosA", "riskA_eval", "lamC", "cosC",
                                                                          "riskC_eval", "n_calA", "n_calC")}
                     for k in R[0]["deploy"]}
    agg["variability"] = {k: {x: msd([r["variability"][k][x] for r in R]) for x in ("riskA_mean", "se_cluster",
                                                                                     "frac_over", "lamA_p50")}
                          for k in R[0]["variability"]}
    agg["variability_pass_all"] = {k: all(r["variability"][k]["pass_"] for r in R) for k in R[0]["variability"]}
    # 08/11 (kế hoạch 8.5): lần rút có nửa đánh giá rỗng bị bỏ; > 1 % số lần -> hạn chế. Bản ghi cũ không có khóa -> None
    agg["variability_bo"] = {}
    for k in R[0]["variability"]:
        v = [r["variability"][k] for r in R]
        bo = {"A": [x.get("n_bo") for x in v], "C": [x.get("n_boC") for x in v],
              "n_draws": [x.get("n_draws") for x in v], "n_drawsC": [x.get("n_drawsC") for x in v]}
        bo["han_che_seed_idx"] = [i for i, x in enumerate(v) if x.get("n_bo") is not None and
                                  (x["n_bo"] > 0.01 * x["n_draws"] or x["n_boC"] > 0.01 * x["n_drawsC"])]
        agg["variability_bo"][k] = bo
    keys = ("L_norm", "L_any", "L_slot", "H_blocked", "H_safe_blocked", "L_up", "real_blocked", "ndcg10", "recall10")
    for part, getp in (("policies_val", lambda r: r["policies_val"]), ("policies_test", lambda r: r["test"]["policies"])):
        agg[part] = {a: {p: {x: msd([getp(r)[a][p][x] for r in R]) for x in keys} for p in ("P0", "P1", "P2", "P3")}
                     for a in R[0]["policies_val"]}
    agg["test_deploy"] = {k: {x: msd([r["test"]["deploy"][k][x] for r in R]) for x in ("riskA", "riskA_lam0", "riskC")}
                          for k in R[0]["test"]["deploy"]}
    log("\nλ̂ triển khai (H seed 20261107, chia seed 20261107), mỗi seed một λ̂ [QĐ 15]:")
    for k, d in agg["deploy"].items():
        per = " / ".join(f"{x:.3f}" for x in d["lamA"]["per_seed"])
        log(f"  [{k}] λ̂_A {f_(d['lamA'], 3)} (từng seed {per}; ngưỡng cos {f_(d['cosA'], 3)}) | rủi ro A nửa đánh giá "
            f"val {f_(d['riskA_eval'])} | test {f_(agg['test_deploy'][k]['riskA'])} | λ̂_C {f_(d['lamC'], 3)} | "
            f"L^up val {f_(d['riskC_eval'])} | test {f_(agg['test_deploy'][k]['riskC'])}")
    log("\nĐộ dao động qua 2.000 lần, mỗi seed (gộp qua seed):")
    for k, d in agg["variability"].items():
        log(f"  [{k}] rủi ro A TB {f_(d['riskA_mean'])} (SE cụm {f_(d['se_cluster'])}) | % lần > α {f_(d['frac_over'])}"
            f" | λ̂_A P50 {f_(d['lamA_p50'], 3)} | mọi seed ĐẠT (TB ≤ α + 2·SE): {agg['variability_pass_all'][k]}")
    names = list(results)
    log("\nSố lần bỏ (nửa đánh giá rỗng -> rủi ro không xác định, quy tắc 08/11) / số lần, theo seed; > 1 % = HẠN CHẾ:")
    for k, b in agg["variability_bo"].items():
        cells = [f"{n}: A {a}/{na}, C {c}/{nc}" + (" HẠN CHẾ" if i in b["han_che_seed_idx"] else "")
                 for i, (n, a, na, c, nc) in enumerate(zip(names, b["A"], b["n_draws"], b["C"], b["n_drawsC"]))]
        log(f"  [{k}] " + " | ".join(cells))
    for part, nm in (("policies_val", "VAL"), ("policies_test", "TEST")):
        for a, d in agg[part].items():
            log(f"\nBẢNG P0–P3 ({nm}, nửa đánh giá, α(L_norm) = {a}; trung bình ± sd qua seed):")
            log("  chính sách | giả lập L_norm | L_any | %H chặn | %H an toàn chặn oan | thật L^up | %chưa rõ chặn | NDCG@10 | Recall@10")
            for p, x in d.items():
                log(f"  {p} | {f_(x['L_norm'])} | {f_(x['L_any'])} | {f_(x['H_blocked'])} | {f_(x['H_safe_blocked'])} | "
                    f"{f_(x['L_up'])} | {f_(x['real_blocked'])} | {f_(x['ndcg10'], 5)} | {f_(x['recall10'], 5)}")
    return agg
