"""run_crc_v3.py -- CRC bản cuối trên nhúng LightGCN v3 (5 seed), theo E:\\DATN\\phan_tich\\crc\\thiet_ke_crc.md bản 3
và QĐ 11–20. Viết 07/11/2026 từ run_crc.py (bản chạy thử v2 seed 1, E:\\DATN\\phan_tich\\crc\\run_crc.py, sha256
ebd6af10…). Logic chọn H, điểm r, α, P2, lấp chỗ trống, 2.000 lần lặp GIỮ NGUYÊN; chỉ đổi:
  1. nguồn nhúng: emb_s<seed>.npz do cham_test_lightgcn_v3.py ghi (nhúng từ best.pt v3, lan truyền CPU), kiểm sha256;
  2. chạy nhiều seed trong một lần, gộp trung bình ± độ lệch chuẩn mẫu (ddof = 1) qua seed (thiết kế 5.1);
  3. thêm phép kiểm test (QĐ 6, thiết kế 5.2): áp λ̂ chọn trên val MỘT lần cho góc nhìn test (bỏ train + item val)
     của nửa đánh giá; cùng H (rút trên góc nhìn val), cùng lần chia seed 20261107. Test không mù.
  4. --emb-v2: chạy lại đúng bản v2 seed 1 (không test) để kiểm việc tách hàm không đổi số (so với summary.json cũ).

Ví dụ (thiết kế mục 4): 4 người hiệu chỉnh, α = 0,3 -> λ̂ = 0,6: giữ ống bị che có r < 0,4.

Chạy (từ thư mục camera-store-test):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/crc/run_crc_v3.py --emb-dir results/v3/test_lightgcn_<nhãn> --label <nhãn>
  kiểm tách hàm: ... run_crc_v3.py --emb-v2 E:/DATN/camera-store/results/service/emb_s1_20261021 --label <nhãn>
"""
import os
import sys
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tainguyen as TN  # noqa: E402  (2 luồng, batch nhỏ, đỉnh RAM, canh chuỗi v3)

import argparse  # noqa: E402
import csv  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
import crc_core as X  # noqa: E402
import common_05 as C  # noqa: E402
import eval_05 as E  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

ap = argparse.ArgumentParser()
ap.add_argument("--emb-dir", help="thư mục ra của cham_test_lightgcn_v3.py (emb_s<seed>.npz, emb_s<seed>.json)")
ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
ap.add_argument("--emb-v2", help="(kiểm tách hàm) thư mục nhúng v2 kiểu results/service/emb_s1_20261021; không chạy test")
ap.add_argument("--label", required=True)
ap.add_argument("--n-h", type=int, default=20)
ap.add_argument("--n-split", type=int, default=100)
ap.add_argument("--quick", action="store_true")
ap.add_argument("--mc", type=int, default=400, help="số ứng viên giữ lại mỗi người")
ap.add_argument("--h-mode", choices=["co_dinh_15", "khop_cho"], default="co_dinh_15")
args = ap.parse_args()
if args.quick:
    args.n_h, args.n_split = 2, 5
assert (args.emb_dir is None) != (args.emb_v2 is None), "chọn đúng một: --emb-dir hoặc --emb-v2"

SEED = 20261107
K = 10
H_FRAC = 0.15
ALPHA = {"norm": [0.05, 0.10], "any": [0.02, 0.05], "slot": [0.001, 0.002]}
P2_COS = 0.5
FIRST_PARTY = {"canon", "nikon", "sony", "panasonic", "lumix", "pentax", "ricoh", "olympus", "om", "fujinon",
               "fujifilm", "fuji", "samsung", "minolta", "leica", "hasselblad"}
# best.pt v3 được phép (kế hoạch chấm test mục 2)
V3_BEST = {1: "6b76b7951c5cd9d2e0dd7428b5e55467b8634ad0d81b0da1dde72cd8018f5bdf",
           2: "a6edeaaee0e5946c3fe678130ecb2bf5a174bc61c3a34e6b93f24a17403bd682",
           3: "9cc8a7922b522596d6fbb132986eb67e456733ea8ea3cab0f6b5a38a8cc2eb51",
           4: "d0e15243270ce03d71dd18de92e1a29e2d1a64c13bc1e44c989daa04b0d8920e",
           5: "3bb14cd5b45c6357055383e752c3f22be39ec2e2e585db1d883dd2c1ff9501e2"}

STAMP = time.strftime("%Y%m%d_%H%M%S")
OUT = ROOT / "results" / "v3" / "crc" / (f"run_crc_{'v2s1' if args.emb_v2 else 'v3'}_{args.label}_{STAMP}"
                                         f"{'_quick' if args.quick else ''}{'_khopcho' if args.h_mode == 'khop_cho' else ''}")
OUT.mkdir(parents=True)
LOG = open(OUT / "run.log", "w", encoding="utf-8")
FAULT = open(OUT / "faulthandler.txt", "w", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def pct(a, q):
    return float(np.percentile(a, q)) if len(a) else float("nan")


def h_seed(h):
    return SEED + h


def split_seed(s):
    return SEED if s == 0 else SEED + 1000 + s


t_start = time.time()
git = E.git_state()
log(f"run_crc_v3.py | {STAMP} | clone git {git} | script sha256 {E.sha256(Path(__file__))[:12]} | crc_core sha256 "
    f"{E.sha256(HERE / 'crc_core.py')[:12]} | n_h={args.n_h} n_split={args.n_split} Mc={args.mc} | h_mode={args.h_mode} "
    f"| CPU {TN.THREADS} luồng")
TN.setup(log, E, fault_file=FAULT)
log(f"seed {SEED} | K={K} | |H| = {H_FRAC:.0%} ống trong M | α {ALPHA} | P2: cos ≥ {P2_COS}")

# -- dữ liệu chung (không phụ thuộc nhúng) ----------------------------------------------------------
train = C.load_train()
val = C.load_pos("val")
test = C.load_pos("test")
item_type = C.load_item_type()
ctx = C.load_cvr_context()
bodies_all = C.build_train_bodies(train, None, item_type)
attrs = {int(r["iid"]): r for r in csv.DictReader(open(C.ITEM_ATTR_CSV, encoding="utf-8"))}
film = {i for i, r in attrs.items() if r["item_type"] == "than" and r["may_phim"] == "True"}
users = np.array(sorted(u for u, bs in bodies_all.items() if not (bs & film)), dtype=np.int64)
log(f"người có thân trong train: {len(bodies_all):,}; có thân phim (loại, QĐ 5): {len(bodies_all) - len(users):,};"
    f" còn lại: {len(users):,}")
pi = E.tie_keys()
U = len(users)
lens_cols, cmask = E.certain_violation_mask(bodies_all, ctx)
colmap = {int(l): j for j, l in enumerate(lens_cols.tolist())}

lens_all = np.flatnonzero(item_type == 1)
pop = Counter(i for u in train for i in train[u] if item_type[i] == 1)
pop_arr = np.array([pop.get(int(l), 0) for l in lens_all])
rank_ = np.argsort(np.argsort(pop_arr, kind="stable"), kind="stable")
terc = {int(l): int(3 * rk // len(lens_all)) for l, rk in zip(lens_all, rank_)}


def brand(l):
    t = attrs[l]["title"].split()
    return "chinh_hang" if t and t[0].lower().strip(",") in FIRST_PARTY else "hang_thu_ba"


stratum = {int(l): (brand(int(l)), terc[int(l)]) for l in lens_all}
in_m = np.array(sorted(ctx.lenses_in_m), dtype=np.int64)


def split_mask(seed):
    perm = np.random.default_rng(seed).permutation(U)
    cal = np.zeros(U, bool)
    cal[perm[:U // 2]] = True
    return cal


# -- một góc nhìn: ứng viên top-Mc, cos, mã trạng thái --------------------------------------------------
def build_view(eU, eI, eIn, view):
    """view 'val': bỏ sản phẩm train; 'test': bỏ train + item val (QĐ 5-1). Thân luôn lấy từ train."""
    t0 = time.time()
    Mc = args.mc
    cand = np.zeros((U, Mc), dtype=np.int64)
    cosv = np.full((U, Mc), np.nan, dtype=np.float32)
    B = TN.BATCH
    for s in range(0, U, B):
        ub = users[s:s + B]
        S = (eU[ub] @ eI.T).float()
        for r_, u in enumerate(ub.tolist()):
            ex = list(train[u]) + ([val[u]] if view == "test" else [])
            S[r_, ex] = -float("inf")
        top = torch.topk(S, Mc + 64, dim=1)
        idx, sc = top.indices.numpy(), top.values.numpy()
        order = np.lexsort((pi[idx], -sc), axis=-1)
        idx = np.take_along_axis(idx, order, axis=1)[:, :Mc]
        cand[s:s + len(ub)] = idx
        for r_, u in enumerate(ub.tolist()):
            bl = sorted(bodies_all[u])
            cosv[s + r_] = (eIn[torch.as_tensor(idx[r_])] @ eIn[bl].T).max(dim=1).values.numpy()
    t1 = time.time()
    code = np.zeros((U, Mc), dtype=np.int8)
    is_lens = item_type[cand] == 1
    for i, u in enumerate(users.tolist()):
        bs = bodies_all[u]
        for p in np.flatnonzero(is_lens[i]):
            v = C.judge_lens(int(cand[i, p]), bs, ctx)
            code[i, p] = 1 if v is False else (2 if v is True else 3)
    mism = 0
    for i, u in enumerate(users.tolist()):
        for p in np.flatnonzero(is_lens[i]):
            l = int(cand[i, p])
            m = l in colmap and cmask[u, colmap[l]]
            mism += int(m != (code[i, p] == 2))
    assert mism == 0, f"mã 2 lệch certain_violation_mask: {mism} ô"
    vpos = np.array([val[u] for u in users.tolist()], dtype=np.int64)
    if view == "test":
        assert not (cand == vpos[:, None]).any(), "item val của người dùng nằm trong ứng viên test"
    pos = np.array([(val if view == "val" else test)[u] for u in users.tolist()], dtype=np.int64)
    log(f"[{view}] ứng viên top-{Mc}: {t1 - t0:.1f} s | mã trạng thái {time.time() - t1:.1f} s | đếm ô theo mã "
        f"{dict(sorted(Counter(code.ravel().tolist()).items()))} | mã 2 trùng certain_violation_mask: 0 ô lệch")
    return dict(cand=cand, cosv=cosv, code=code, is_lens=is_lens, r=((1.0 - cosv.astype(np.float64)) / 2.0), pos=pos)


def curves_from(isA, viol_cell, r_risk):
    n_a = isA.sum(axis=1)
    rows = np.flatnonzero(n_a >= 1)
    rr, cc = np.nonzero(isA[rows])
    cv = X.user_curves(rr, r_risk[rows][rr, cc], viol_cell[rows][rr, cc], n_a[rows].astype(float), K=K)
    return rows, cv


def sim_for(V, H):
    in_h = np.isin(V["cand"], H)
    orig, last, isA, viol, safe = X.sim_world(V["code"], in_h, K)
    rows, cv = curves_from(isA, viol, V["r"])
    return dict(in_h=in_h, orig=orig, last=last, isA=isA, viol=viol, safe=safe, rows=rows, cv=cv)


def real_for(V):
    orig, last, isA, safe = X.real_world(V["code"], K)
    rows, cv = curves_from(isA, np.ones_like(isA), V["r"])
    return dict(orig=orig, last=last, isA=isA, safe=safe, rows=rows, cv=cv)


def calib(rows, cv, cal, loss, alpha):
    return X.crc_lambda_index(cv[loss][cal[rows]], alpha)


def eval_risk(rows, cv, cal, loss, j):
    x = cv[loss][~cal[rows]][:, j]
    return float(x.mean()) if len(x) else float("nan"), int(len(x))


def policies(V, sim, real, ev, a, jA, jC, tag):
    """So 4 chính sách trên nửa đánh giá (ev), theo L_norm α = a. Trả dict."""
    pol = {"P0": ("lam", 0), "P1": ("lam", jA), "P2": ("cos", None), "P3": ("lam", jC)}
    lab = {"P0": "P0 mặt nạ hiện tại", "P1": f"P1 CRC-A λ̂={X.LAM[jA]:.3f}", "P2": f"P2 cos ≥ {P2_COS}",
           "P3": f"P3 CRC-C λ̂={X.LAM[jC]:.3f}"}
    log(f"\nSO 4 CHÍNH SÁCH — {tag}, nửa đánh giá, α(L_norm) = {a}")
    log(f"  {'chính sách':24s} | giả lập: {'L_norm':>7s} ±1,96SE  {'L_any':>6s} {'L_slot':>7s} %H chặn %H-an-toàn chặn"
        f" | thật: {'L^up':>6s} %chưa-rõ chặn  NDCG@10  Recall@10  ΔNDCG")
    out, nd0 = {}, None
    for p, (kind, j) in pol.items():
        keep = X.keep_by_lambda(V["r"], j) if kind == "lam" else (V["cosv"] >= P2_COS)
        rows = sim["rows"]
        e = ev[rows]
        isA, viol, kp = sim["isA"][rows][e], sim["viol"][rows][e], keep[rows][e]
        nAu = isA.sum(1)
        vk = (isA & viol & kp).sum(1)
        Ln = vk / nAu
        La = (vk > 0).mean()
        Ls = (vk / K).mean()
        hb = (isA & ~kp).sum() / isA.sum()
        hsb = (isA & ~viol & ~kp).sum() / (isA & ~viol).sum()
        se = Ln.std(ddof=1) / np.sqrt(len(Ln))
        rr = real["rows"][ev[real["rows"]]]
        iA = real["isA"][rr]
        Lup = ((iA & keep[rr]).sum(1) / iA.sum(1)).mean()
        ub = (iA & ~keep[rr]).sum() / iA.sum()
        fin, _ = X.final_list(real["orig"][ev], real["last"][ev], real["isA"][ev], keep[ev], real["safe"][ev])
        nd, hit = X.ndcg_recall_at_k(fin, V["cand"][ev], V["pos"][ev], K)
        if p == "P0":
            nd0 = nd.mean()
        log(f"  {lab[p]:24s} | {Ln.mean():7.4f} ±{1.96 * se:.4f}  {La:6.4f} {Ls:7.5f} {hb * 100:6.1f}% {hsb * 100:9.1f}%"
            f"      | {Lup:6.4f} {ub * 100:10.1f}%   {nd.mean():.5f}  {hit.mean():.5f}  {nd.mean() - nd0:+.5f}")
        out[p] = dict(label=lab[p], lam=(float(X.LAM[j]) if kind == "lam" else None),
                      cos_thr=(float(2 * X.LAM[j] - 1) if kind == "lam" else P2_COS),
                      L_norm=float(Ln.mean()), se=float(se), L_any=float(La), L_slot=float(Ls), H_blocked=float(hb),
                      H_safe_blocked=float(hsb), L_up=float(Lup), real_blocked=float(ub), ndcg10=float(nd.mean()),
                      recall10=float(hit.mean()), n_eval_sim=int(len(Ln)), n_eval_real=int(len(rr)),
                      n_eval_all=int(ev.sum()))
    return out


def run_seed(eU, eI, name, do_test):
    t_seed = time.time()
    log(f"\n################ {name} ################")
    eIn = torch.nn.functional.normalize(eI, dim=1)
    V = build_view(eU, eI, eIn, "val")
    S = {"name": name}

    # mục tiêu tầng: số chỗ T2 + T3 thật trong top-10 thật (sau mặt nạ), góc nhìn val
    real = real_for(V)
    t23 = real["orig"] & V["is_lens"] & ~np.isin(V["cand"], in_m)
    tgt = Counter(stratum[int(l)] for l in V["cand"][t23])
    tot_t = sum(tgt.values())
    p_s = {s: tgt.get(s, 0) / tot_t for s in sorted(set(stratum.values()))}
    pre = V["cand"][:, :K]
    expo = Counter(int(l) for l in pre[np.isin(pre, in_m)])
    log(f"TẦNG (hãng, tam phân vị phổ biến): mục tiêu theo số chỗ T2+T3 thật (tổng {tot_t:,} chỗ)")
    for s in sorted(p_s):
        nl = sum(1 for l in in_m if stratum[int(l)] == s)
        ex = sum(expo.get(int(l), 0) for l in in_m if stratum[int(l)] == s)
        log(f"  {s}: mục tiêu {p_s[s]:.3f} | ống trong M ở tầng {nl} | chỗ trước mặt nạ của tầng {ex:,}")

    def select_h(seed, n_target=int(round(H_FRAC * len(in_m)))):
        rng = np.random.default_rng(seed)
        perm = {s: [int(l) for l in rng.permutation([l for l in in_m if stratum[int(l)] == s])] for s in sorted(p_s)}

        def take(T):
            chosen, infeas = [], []
            for s in sorted(p_s):
                need = p_s[s] * T
                if need <= 0:
                    continue
                cum, got = 0, []
                for l in perm[s]:
                    if cum >= need:
                        break
                    got.append(l)
                    cum += expo.get(l, 0)
                if cum < need:
                    infeas.append(s)
                chosen += got
            return chosen, infeas
        if args.h_mode == "khop_cho":
            cap = {s: sum(expo.get(int(l), 0) for l in in_m if stratum[int(l)] == s) for s in p_s}
            T = min(cap[s] / p_s[s] for s in p_s if p_s[s] > 0)
            ch, inf_ = take(T * (1 - 1e-12))
            return np.array(sorted(ch), dtype=np.int64), inf_
        lo, hi = 0.0, float(sum(expo.values()))
        for _ in range(60):
            mid = (lo + hi) / 2
            if len(take(mid)[0]) < n_target:
                lo = mid
            else:
                hi = mid
        best = min((take(lo), take(hi)), key=lambda x: abs(len(x[0]) - n_target))
        return np.array(sorted(best[0]), dtype=np.int64), best[1]

    log(f"\nthế giới thật (val): người có ≥ 1 ống chưa rõ trong top-10: {len(real['rows']):,} / {U:,};"
        f" số ống chưa rõ {int(real['isA'].sum()):,}; L^up_norm(λ=0) TB = {real['cv']['norm'][:, 0].mean():.4f}")
    for k_ in real["cv"]:
        X.assert_nonincreasing(real["cv"][k_], f"C {k_}")

    # == 1. lần triển khai (QĐ 15) ==
    t0 = time.time()
    H0, infeas0 = select_h(h_seed(0))
    sim0 = sim_for(V, H0)
    for k_ in sim0["cv"]:
        X.assert_nonincreasing(sim0["cv"][k_], f"A {k_}")
    cal0 = split_mask(split_seed(0))
    achieved = Counter(stratum[int(l)] for l in V["cand"][sim0["isA"]])
    tot_a = sum(achieved.values())
    log(f"\n== LẦN TRIỂN KHAI (H seed {h_seed(0)}, chia seed {split_seed(0)}) ==")
    log(f"|H| = {len(H0)} ống; tầng không khả thi: {infeas0 or 'không'}")
    log(f"độ khớp tầng (số chỗ của H trong danh sách giả lập top-10, {tot_a:,} chỗ) so với mục tiêu:")
    for s in sorted(p_s):
        log(f"  {s}: đạt {achieved.get(s, 0) / tot_a:.3f} | mục tiêu {p_s[s]:.3f}")
    nA = sim0["isA"].sum(1)
    log(f"thế giới giả lập: người có ≥ 1 ống H: {len(sim0['rows']):,} / {U:,}; số ống H trong top-10: {int(nA.sum()):,}"
        f" (vi phạm {int((sim0['isA'] & sim0['viol']).sum()):,}); |A_u| TB (người có ≥1) {nA[nA > 0].mean():.2f}")
    log(f"L_norm(λ=0) TB = {sim0['cv']['norm'][:, 0].mean():.4f}; L_any(0) = {sim0['cv']['any'][:, 0].mean():.4f};"
        f" L_slot(0) = {sim0['cv']['slot'][:, 0].mean():.5f}")
    log(f"n hiệu chỉnh / đánh giá: giả lập {int(cal0[sim0['rows']].sum())} / {int((~cal0[sim0['rows']]).sum())};"
        f" thật {int(cal0[real['rows']].sum())} / {int((~cal0[real['rows']]).sum())}")
    S.update(H0=H0.tolist(), H_size=int(len(H0)), H_infeasible=[list(x) for x in infeas0],
             strata={f"{s[0]}|{s[1]}": {"target": p_s[s], "achieved": achieved.get(s, 0) / tot_a} for s in p_s},
             sim_n_users=int(len(sim0["rows"])), sim_n_H_slots=int(nA.sum()),
             sim_n_H_viol=int((sim0["isA"] & sim0["viol"]).sum()), sim_L_norm0=float(sim0["cv"]["norm"][:, 0].mean()),
             real_n_users=int(len(real["rows"])), real_n_unknown=int(real["isA"].sum()),
             n_cal_eval={"sim": [int(cal0[sim0["rows"]].sum()), int((~cal0[sim0["rows"]]).sum())],
                         "real": [int(cal0[real["rows"]].sum()), int((~cal0[real["rows"]]).sum())]})

    pre_orig = np.zeros_like(V["code"], dtype=bool)
    pre_orig[:, :K] = True
    cosv = V["cosv"]
    sets = {"an toàn đã biết (top-10 trước mặt nạ, mã 1)": cosv[pre_orig & (V["code"] == 1)],
            "vi phạm đã biết (top-10 trước mặt nạ, mã 2)": cosv[pre_orig & (V["code"] == 2)],
            "bị che H (danh sách giả lập, A_u)": cosv[sim0["isA"]],
            "  trong đó H an toàn": cosv[sim0["isA"] & ~sim0["viol"]],
            "  trong đó H vi phạm": cosv[sim0["isA"] & sim0["viol"]],
            "chưa rõ thật (top-10 sau mặt nạ, A_u thật)": cosv[real["isA"]]}
    log("\nPHÂN BỐ max cos(ống, thân) — người không thân phim (val):")
    log(f"  {'tập':48s} {'n':>7s} {'P5':>6s} {'P50':>6s} {'P95':>6s} {'%cos≥0,5':>9s}")
    S["cos_dist"] = {}
    for nm, a in sets.items():
        log(f"  {nm:48s} {len(a):7,} {pct(a, 5):6.3f} {pct(a, 50):6.3f} {pct(a, 95):6.3f} "
            f"{np.mean(a >= P2_COS) * 100:8.2f}%")
        S["cos_dist"][nm.strip()] = dict(n=int(len(a)), p5=pct(a, 5), p50=pct(a, 50), p95=pct(a, 95),
                                         frac_ge_p2=float(np.mean(a >= P2_COS)))

    lam_hat = {}
    S["deploy"] = {}
    for loss, al in ALPHA.items():
        for a in al:
            jA, nA_ = calib(sim0["rows"], sim0["cv"], cal0, loss, a)
            jC, nC_ = calib(real["rows"], real["cv"], cal0, loss, a)
            lam_hat[(loss, a)] = (jA, jC)
            rA, neA = eval_risk(sim0["rows"], sim0["cv"], cal0, loss, jA)
            rC, neC = eval_risk(real["rows"], real["cv"], cal0, loss, jC)
            log(f"  [{loss} α={a}] λ̂_A = {X.LAM[jA]:.3f} (cos > {2 * X.LAM[jA] - 1:.3f}; n_cal {nA_}) -> rủi ro A nửa "
                f"đánh giá {rA:.4f} (n {neA}) | λ̂_C = {X.LAM[jC]:.3f} (cos > {2 * X.LAM[jC] - 1:.3f}; n_cal {nC_}) -> "
                f"L^up nửa đánh giá {rC:.4f}" + ("  [λ_max: KHÔNG KHẢ THI, chặn hết]" if jA == X.J - 1 else ""))
            S["deploy"][f"{loss}|{a}"] = dict(lamA=float(X.LAM[jA]), cosA=float(2 * X.LAM[jA] - 1), n_calA=int(nA_),
                                             riskA_eval=rA, n_evalA=neA, lamC=float(X.LAM[jC]),
                                             cosC=float(2 * X.LAM[jC] - 1), n_calC=int(nC_), riskC_eval=rC,
                                             lamA_is_max=bool(jA == X.J - 1))
    ev = ~cal0
    S["policies_val"] = {}
    for a in ALPHA["norm"]:
        jA, jC = lam_hat[("norm", a)]
        S["policies_val"][str(a)] = policies(V, sim0, real, ev, a, jA, jC, "VAL")
    log(f"(thời gian lần triển khai: {time.time() - t0:.1f} s)")

    # == 2. độ dao động (QĐ 15) ==
    t0 = time.time()
    rep = {(l, a): {"jA": [], "rA": [], "h": []} for l in ALPHA for a in ALPHA[l]}
    repC = {(l, a): {"jC": [], "rC": []} for l in ALPHA for a in ALPHA[l]}
    splits = [split_mask(split_seed(s)) for s in range(args.n_split)]
    for cal in splits:
        for (l, a) in repC:
            jC, _ = calib(real["rows"], real["cv"], cal, l, a)
            repC[(l, a)]["jC"].append(jC)
            repC[(l, a)]["rC"].append(eval_risk(real["rows"], real["cv"], cal, l, jC)[0])
    for h in range(args.n_h):
        simh = sim0 if h == 0 else sim_for(V, select_h(h_seed(h))[0])
        for k_ in simh["cv"]:
            X.assert_nonincreasing(simh["cv"][k_], f"A h{h} {k_}")
        for cal in splits:
            for (l, a) in rep:
                jA, _ = calib(simh["rows"], simh["cv"], cal, l, a)
                rep[(l, a)]["jA"].append(jA)
                rep[(l, a)]["rA"].append(eval_risk(simh["rows"], simh["cv"], cal, l, jA)[0])
                rep[(l, a)]["h"].append(h)
    log(f"\n== ĐỘ DAO ĐỘNG: {args.n_h} lần rút H × {args.n_split} lần chia = {args.n_h * args.n_split} lần "
        f"({time.time() - t0:.1f} s) ==")
    log("  (SE theo cụm H: độ lệch chuẩn của các trung bình theo H / √n_h; RT R8)")
    S["variability"] = {}
    for (l, a), d in rep.items():
        jA, rA, hh = np.array(d["jA"]), np.array(d["rA"]), np.array(d["h"])
        mh = np.array([rA[hh == h].mean() for h in range(args.n_h)])
        se_c = mh.std(ddof=1) / np.sqrt(args.n_h) if args.n_h > 1 else float("nan")
        ok = rA.mean() <= a + 2 * se_c if args.n_h > 1 else None
        dC = repC[(l, a)]
        log(f"  [{l} α={a}] A: λ̂ P5/P50/P95 {pct(X.LAM[jA], 5):.3f}/{pct(X.LAM[jA], 50):.3f}/{pct(X.LAM[jA], 95):.3f};"
            f" rủi ro đánh giá TB {rA.mean():.4f} (SE cụm {se_c:.4f}); TB theo H max {mh.max():.4f};"
            f" % lần vượt α {np.mean(rA > a) * 100:.1f}% -> {'ĐẠT' if ok else ('KHÔNG ĐẠT' if ok is not None else '-')}"
            f" (TB ≤ α + 2·SE) | C: λ̂ P50 {pct(X.LAM[np.array(dC['jC'])], 50):.3f}, L^up đánh giá TB "
            f"{np.mean(dC['rC']):.4f}, % vượt α {np.mean(np.array(dC['rC']) > a) * 100:.1f}%")
        S["variability"][f"{l}|{a}"] = dict(lamA_p5=pct(X.LAM[jA], 5), lamA_p50=pct(X.LAM[jA], 50),
                                           lamA_p95=pct(X.LAM[jA], 95), riskA_mean=float(rA.mean()),
                                           se_cluster=float(se_c), riskA_max_h=float(mh.max()),
                                           frac_over=float(np.mean(rA > a)), pass_=(None if ok is None else bool(ok)),
                                           riskC_mean=float(np.mean(dC["rC"])),
                                           lamC_p50=pct(X.LAM[np.array(dC["jC"])], 50))

    # == 3. phép kiểm test (QĐ 6): áp λ̂ từ val một lần, nửa đánh giá, cùng H0, cùng chia ==
    if do_test:
        t0 = time.time()
        log("\n== PHÉP KIỂM TEST (QĐ 6): λ̂ chọn trên val, áp một lần cho góc nhìn test (bỏ train + item val) của "
            "nửa đánh giá. TEST KHÔNG MÙ. ==")
        TN.mem(log, f"trước góc nhìn test {name}")
        Vt = build_view(eU, eI, eIn, "test")
        sim_t = sim_for(Vt, H0)
        real_t = real_for(Vt)
        for k_ in sim_t["cv"]:
            X.assert_nonincreasing(sim_t["cv"][k_], f"A test {k_}")
        log(f"test: giả lập {len(sim_t['rows']):,} người có ≥ 1 ống H (nửa đánh giá {int((~cal0[sim_t['rows']]).sum())}); "
            f"thật {len(real_t['rows']):,} người có ≥ 1 ống chưa rõ (nửa đánh giá {int((~cal0[real_t['rows']]).sum())})")
        S["test"] = {"deploy": {}, "policies": {}}
        for loss, al in ALPHA.items():
            for a in al:
                jA, jC = lam_hat[(loss, a)]
                rA, neA = eval_risk(sim_t["rows"], sim_t["cv"], cal0, loss, jA)
                rC, neC = eval_risk(real_t["rows"], real_t["cv"], cal0, loss, jC)
                r0, _ = eval_risk(sim_t["rows"], sim_t["cv"], cal0, loss, 0)
                log(f"  [{loss} α={a}] λ̂_A {X.LAM[jA]:.3f} -> rủi ro A test nửa đánh giá {rA:.4f} (n {neA}; λ=0: {r0:.4f})"
                    f" | λ̂_C {X.LAM[jC]:.3f} -> L^up test {rC:.4f} (n {neC})")
                S["test"]["deploy"][f"{loss}|{a}"] = dict(riskA=rA, n_evalA=neA, riskA_lam0=r0, riskC=rC, n_evalC=neC)
        for a in ALPHA["norm"]:
            jA, jC = lam_hat[("norm", a)]
            S["test"]["policies"][str(a)] = policies(Vt, sim_t, real_t, ev, a, jA, jC, "TEST")
        log(f"(thời gian phép kiểm test: {time.time() - t0:.1f} s)")
    TN.mem(log, f"cuối {name}")
    S["seconds"] = round(time.time() - t_seed, 1)
    return S


# -- chạy ---------------------------------------------------------------------------------------------
results = {}
if args.emb_v2:
    d = Path(args.emb_v2)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    assert E.sha256(d / "embeddings.npz") == meta["embeddings_sha256"]
    z = np.load(d / "embeddings.npz")
    log(f"nhúng v2 {d.name} | {meta['model']} seed {meta['seed']} | sha256 khớp meta")
    results["v2s1"] = run_seed(torch.as_tensor(z["eU"]), torch.as_tensor(z["eI"]), "v2 seed 1 (kiểm tách hàm)", False)
else:
    ed = (ROOT / args.emb_dir) if not Path(args.emb_dir).is_absolute() else Path(args.emb_dir)
    for s in args.seeds:
        m = json.loads((ed / f"emb_s{s}.json").read_text(encoding="utf-8"))
        assert m["best_pt_sha256"] == V3_BEST[s], f"best.pt seed {s} khác kế hoạch"
        assert E.sha256(ed / f"emb_s{s}.npz") == m["embeddings_sha256"], f"sha256 nhúng seed {s} khác"
        z = np.load(ed / f"emb_s{s}.npz")
        log(f"\nnhúng v3 seed {s}: {ed.name}/emb_s{s}.npz sha256 {m['embeddings_sha256'][:12]} | best.pt {m['run_dir']} "
            f"sha256 {m['best_pt_sha256'][:12]} (khớp kế hoạch)")
        results[f"s{s}"] = run_seed(torch.as_tensor(z["eU"]), torch.as_tensor(z["eI"]), f"LightGCN v3 seed {s}", True)
        json.dump(results[f"s{s}"], open(OUT / f"summary_s{s}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# -- gộp qua seed (thiết kế 5.1) -------------------------------------------------------------------------
def msd(v):
    v = np.asarray(v, dtype=np.float64)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else None, "per_seed": v.tolist()}


def f_(d, nd=4):
    return f"{d['mean']:.{nd}f}" + (f" ± {d['sd']:.{nd}f}" if d["sd"] is not None else "")


agg = {}
if len(results) > 1:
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
    for part, nm in (("policies_val", "VAL"), ("policies_test", "TEST")):
        for a, d in agg[part].items():
            log(f"\nBẢNG P0–P3 ({nm}, nửa đánh giá, α(L_norm) = {a}; trung bình ± sd qua seed):")
            log("  chính sách | giả lập L_norm | L_any | %H chặn | %H an toàn chặn oan | thật L^up | %chưa rõ chặn | NDCG@10 | Recall@10")
            for p, x in d.items():
                log(f"  {p} | {f_(x['L_norm'])} | {f_(x['L_any'])} | {f_(x['H_blocked'])} | {f_(x['H_safe_blocked'])} | "
                    f"{f_(x['L_up'])} | {f_(x['real_blocked'])} | {f_(x['ndcg10'], 5)} | {f_(x['recall10'], 5)}")

TN.mem(log, "cuối")
agg["peak_ram_gb"] = {"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)}
json.dump({"stamp": STAMP, "git": git, "args": vars(args), "seeds": results, "aggregate": agg},
          open(OUT / "summary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log(f"\ntổng thời gian {time.time() - t_start:.1f} s | đầu ra {OUT} | ĐỈNH RAM tiến trình: working set "
    f"{TN.PEAK['ws']:.2f} GB, commit riêng {TN.PEAK['commit']:.2f} GB")
LOG.close()
