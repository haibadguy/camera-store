# -*- coding: utf-8 -*-
"""C4 (16/12/2026): số thật của người 409 cho M6 (RGAT), M7 (hợp nhất hai kênh), M8 (hàm mất mát) từ ĐÚNG mô hình
CaKG-Rec chương 2 dùng: M8_ckpt_cakg_s1_best.pt (seed 1, biến thể A lens_gate, λ1 = 0,1, epoch 470,
sha256 a3077dd3…8b754 = mã băm ghi ở lần chấm tập kiểm tra).

CHỈ ĐỌC: output notebook (kmain_out_v11/out) và mã nguồn repo E:/DATN/camera-store-nop (rgat_layer.py để dựng lại
kênh phần cứng). Không ghi gì ngoài log.

Phần notebook ĐÃ in (log V10/V11, ô M6, M7): h_409[:5], ‖h_409‖, h_409ᵀh_l, β_409, β_i, ŷ. Script in lại để đối chiếu,
và in thêm phần notebook CHƯA in: hàng xóm của D3100 trong H và hệ số chú ý α ở hai lớp; tách h_D3100 thành tin
từng quan hệ + phần tự giữ; phần hành vi và phần phần cứng của ŷ cho thân và ống; số hạng L_comp của D3100.

Chạy:
  E:/DATN/camera-store/ai/.venv/Scripts/python.exe -X utf8 -I -B c4_so_m6_m8_409.py <log mới>
"""
import csv
import hashlib
import json
import math
import pathlib
import sys
import warnings

import numpy as np
import torch
import torch.nn.functional as F

warnings.filterwarnings("ignore")
OUT = pathlib.Path("E:/DATN/kaggle_pkg/pipeline_v4/kmain_out_v11/out")
REPO_PIPE = pathlib.Path(__file__).resolve().parents[4] / "ai/pipeline"
SHA_CKPT = "a3077dd35b0f918984e453c6a42cbc6605623717c3ce56e7f4b1c073a5e8b754"
U409, D3100, VAL, TEST = 409, 9022, 6726, 21410
TAU = 0.2

log_path = pathlib.Path(sys.argv[1])
if log_path.exists():
    sys.exit(f"log {log_path} đã có, không ghi đè")
lines = []


def out(s=""):
    lines.append(str(s))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def v5(v, k=5):
    return "[" + ", ".join(f"{x:+.4f}" for x in v[:k]) + "]"


sys.path.insert(0, str(REPO_PIPE))
from rgat_layer import RGATLayer  # noqa: E402

pck = OUT / "M8_ckpt_cakg_s1_best.pt"
s_ck = sha(pck)
out(f"checkpoint {pck.name}: sha256 {s_ck} | trùng mã băm lần chấm test: {s_ck == SHA_CKPT}")
assert s_ck == SHA_CKPT
ck = torch.load(pck, map_location="cpu", weights_only=False)
sd = ck["model"]
out(f"  epoch {ck['epoch']}, NDCG@20 val {ck['val_ndcg@20']:.6f}")
out(f"  rgat_layer.py sha256 {sha(REPO_PIPE / 'rgat_layer.py')}")
nidx = json.loads((OUT / "M4_kg_node_index.json").read_text(encoding="utf-8"))
ITEM = nidx["item"]
TYPE = {"than": "thân", "ong": "ống", "phu_kien": "phụ kiện", "khac": "máy khác"}


def ten(i, n=48):
    t = ITEM[i][2]
    return t if len(t) <= n else t[:n] + "…"


# ================= M6 =================
Z = np.load(OUT / "M4_H.npz", allow_pickle=False)
ei = torch.as_tensor(Z["edge_index"])
et = torch.as_tensor(Z["edge_type"])
rel = Z["rel_names"].tolist()
loai, tend = Z["loai_dinh"].tolist(), Z["ten_dinh"].tolist()
N, R = len(loai), len(rel)
loc = {("item", int(t)) if l_ == "item" else (l_, t): k for k, (l_, t) in enumerate(zip(loai, tend))}
d = loc[("item", D3100)]
convs = [RGATLayer(64, 64, R) for _ in range(2)]
for k, c in enumerate(convs):
    c.weight.data = sd[f"enc.convs.{k}.weight"]
    c.q.data = sd[f"enc.convs.{k}.q"]
    c.k.data = sd[f"enc.convs.{k}.k"]
    c.bias.data = sd[f"enc.convs.{k}.bias"]
W0 = [sd[f"enc.roots.{k}.weight"] for k in range(2)]
x0 = sd["enc.x"]
with torch.no_grad():
    o1, a1 = convs[0](x0, ei, et)
    h1 = F.relu(o1 + x0 @ W0[0].T)
    o2, a2 = convs[1](h1, ei, et)
    h2 = o2 + h1 @ W0[1].T
M6 = np.load(OUT / "M6_vector_phan_cung.npz", allow_pickle=False)
out(f"\n[M6] H: {N} đỉnh, {R} quan hệ, {ei.shape[1]:,} cạnh. D3100 là đỉnh cục bộ {d}.")
out(f"  h tính lại bằng RGATLayer của repo trùng M6_vector_phan_cung.npz: lệch lớn nhất "
    f"{float(np.abs(h2.numpy() - M6['h']).max()):.2e}")
out(f"  Đầu vào M6: h^(0) = enc.x (tham số học được) {tuple(x0.shape)}; ‖h^(0)_D3100‖ = {float(x0[d].norm()):.4f}; "
    f"h^(0)_D3100[:5] = {v5(x0[d].tolist())}")
hd = h2[d]
out(f"  Đầu ra: h_D3100 = h_409; h[:5] = {v5(hd.tolist())}; ‖h_D3100‖ = {float(hd.norm()):.4f}")
out(f"  h^(1)_D3100 (sau lớp 1, ReLU): ‖·‖ = {float(h1[d].norm()):.4f}; số phần tử bằng 0 sau ReLU: "
    f"{int((h1[d] == 0).sum())}/64")

dst_mask = ei[1] == d
out(f"\n  Hàng xóm gửi tin tới D3100 (cạnh w → D3100), theo quan hệ:")
for r in sorted(set(et[dst_mask].tolist())):
    m = dst_mask & (et == r)
    idx = m.nonzero().view(-1)
    srcs = ei[0, idx].tolist()
    for lay, a in (("lớp 1", a1), ("lớp 2", a2)):
        al = a[idx].numpy()
        out(f"    {rel[r]:28s} {len(srcs):>4} hàng xóm | {lay}: α min {al.min():.6f}, max {al.max():.6f}, "
            f"TB {al.mean():.6f} (= 1/{len(srcs)} = {1 / len(srcs):.6f}), tổng {al.sum():.6f}")
    if len(srcs) > 1:
        al2 = a2[idx].numpy()
        order = np.argsort(-al2)
        out(f"      5 ống có α lớp 2 lớn nhất:")
        for k in order[:5]:
            w = srcs[k]
            iid = int(tend[w])
            out(f"        iid {iid:>6} α2 {al2[k]:.6f} α1 {float(a1[idx[k]]):.6f} | {ten(iid)}")
        out(f"      5 ống có α lớp 2 nhỏ nhất:")
        for k in order[-5:]:
            iid = int(tend[srcs[k]])
            out(f"        iid {iid:>6} α2 {al2[k]:.6f} | {ten(iid)}")
        for iid in (13212, 15485):
            k = srcs.index(loc[("item", iid)])
            rank = int((al2 > al2[k]).sum()) + 1
            out(f"      ống {iid}: α1 {float(a1[idx[k]]):.6f}, α2 {al2[k]:.3e} (hạng {rank}/{len(srcs)} theo α2)")
        for thr in (0.5, 0.01, 0.001, 1e-6):
            out(f"      số ống có α2 > {thr:g}: {int((al2 > thr).sum())}")
        al1 = a1[idx].numpy()
        out(f"      lớp 1: 5 ống α1 lớn nhất: " + ", ".join(f"{int(tend[srcs[k]])} ({al1[k]:.6f})"
                                                       for k in np.argsort(-al1)[:5]))
    else:
        out(f"      hàng xóm duy nhất: {loai[srcs[0]]}:{tend[srcs[0]]}")

for key in [("mount", "nikon_f"), ("sensor_format", "apsc")]:
    k = loc[key]
    out(f"  h^(1) của đỉnh {key[0]}:{key[1]}: ‖·‖ {float(h1[k].norm()):.4f}, số phần tử bằng 0 {int((h1[k] == 0).sum())}/64")
k95 = loc[("item", 19859)]
out(f"  h^(1) của ống 19859: ‖·‖ {float(h1[k95].norm()):.4f}; ‖h^(1)‖ TB của 219 ống lắp được D3100: "
    f"{float(h1[ei[0, (dst_mask & (et == rel.index('rev_compatible_with'))).nonzero().view(-1)]].norm(dim=1).mean()):.4f}")
# tách h_D3100 lớp 2 thành từng phần
with torch.no_grad():
    G2 = torch.einsum("nf,rfo->rno", h1, convs[1].weight)
    parts = {}
    for r in sorted(set(et[dst_mask].tolist())):
        idx = (dst_mask & (et == r)).nonzero().view(-1)
        parts[f"tin qua {rel[r]}"] = (a2[idx, None] * G2[r, ei[0, idx]]).sum(0)
    parts["tự giữ W0·h^(1)_D3100"] = h1[d] @ W0[1].T
    parts["vector dời o^(2)"] = convs[1].bias
    tong = sum(parts.values())
out(f"\n  Tách h_D3100 (lớp 2) = Σ tin từng quan hệ + tự giữ + dời; tổng trùng h_D3100: "
    f"{torch.allclose(tong, hd, atol=1e-3)} (lệch {float((tong - hd).abs().max()):.2e})")
for k, v in parts.items():
    out(f"    {k:42s} ‖·‖ {float(v.norm()):10.4f} | [:5] {v5(v.tolist())} | tích vô hướng với h_D3100 "
        f"{float(v @ hd):+.1f} ({float(v @ hd) / float(hd @ hd) * 100:.1f}% của ‖h_D3100‖² = {float(hd @ hd):.1f})")

# h_409 với vài ống
hu = hd
out(f"\n  h_409ᵀh_l và cos với vài ống:")
Mz = np.load(OUT / "M3_ma_tran_M.npz", allow_pickle=False)
imap = json.loads((OUT / "M1_item_map.json").read_text(encoding="utf-8"))
MUC = Mz["muc"].tolist()
brow = {imap[a]: k for k, a in enumerate(Mz["body_asin"].tolist())}
lcol = {imap[a]: k for k, a in enumerate(Mz["lens_asin"].tolist())}
for l_ in (13212, 15485, 23, 773, 175):
    hl = h2[loc[("item", l_)]]
    out(f"    ống {l_:>6} [{ITEM[l_][0]}] h_409ᵀh_l {float(hu @ hl):+12.4f} | cos {float(F.cosine_similarity(hu, hl, 0)):+.4f}"
        f" | M(D3100, l) = {MUC[Mz['M'][brow[D3100], lcol[l_]]]} | {ten(l_, 40)}")

# ================= M7 =================
E = np.load(OUT / "M5_vector_cakg.npz", allow_pickle=False)
eU, eI = torch.as_tensor(E["e_u"]), torch.as_tensor(E["e_i"])
uid_hu = M6["uid_h_u"].tolist()
hU409 = torch.as_tensor(M6["h_u"][uid_hu.index(U409)])
out(f"\n[M7] h_u của 409 trong M6_vector_phan_cung.npz trùng h_D3100: {torch.allclose(hU409, hd, atol=1e-3)}; "
    f"số người có h_u: {len(uid_hu):,}")
it_code = {"than": 0, "ong": 1, "phu_kien": 2, "khac": 3}


def fusion(side, e, h, has_h):
    W, b, q = sd[f"{side}.W.weight"], sd[f"{side}.W.bias"], sd[f"{side}.q.weight"]
    we = float(q @ torch.tanh(W @ e + b))
    if not has_h:
        return we, None, (1.0, 0.0)
    wh = float(q @ torch.tanh(W @ h + b))
    m = max(we, wh)
    be, bh = math.exp(we - m), math.exp(wh - m)
    return we, wh, (be / (be + bh), bh / (be + bh))


with torch.no_grad():
    wu_e, wu_h, bu = fusion("fu", eU[U409], hu, True)
out(f"  Phía người 409: ω_e {wu_e:+.4f}, ω_h {wu_h:+.4f} -> β_409 = (hành vi {bu[0]:.6f}; phần cứng {bu[1]:.6f})")
sc_file = {}
with open(OUT / "M7_diem_4_nguoi.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        sc_file[int(r["iid"])] = float(r["điểm người 409"])
top_ck = [int(r["iid"]) for r in csv.DictReader(open(OUT / "M9_top10_4_nguoi.csv", encoding="utf-8"))
          if r["uid"] == str(U409) and r["mo_hinh"] == "CaKG-Rec"]
out(f"  top-10 CaKG-Rec trước mặt nạ (M9_top10_4_nguoi.csv): {top_ck}")
ds = [D3100, VAL, TEST] + [i for i in top_ck if i not in (D3100, VAL, TEST)]
out(f"\n  {'iid':>6} {'loại':8s} {'có h_i':6s} {'cổng':5s} {'e_uᵀe_i':>9s} {'h_uᵀh_i':>12s} {'β_i (e; h)':>18s} "
    f"{'phần hành vi':>13s} {'phần phần cứng':>15s} {'ŷ':>9s} {'ŷ file M7':>10s}")
with torch.no_grad():
    for i in ds:
        ty = ITEM[i][1]
        has_h = ("item", i) in loc
        hi = h2[loc[("item", i)]] if has_h else None
        gate = has_h and it_code[ty] == 1
        se = float(eU[U409] @ eI[i])
        sh = float(hu @ hi) if has_h else float("nan")
        _, _, bi = fusion("fi", eI[i], hi, has_h)
        if gate:
            pe, ph = bu[0] * bi[0] * se, bu[1] * bi[1] * sh
            y = pe + ph
        else:
            pe, ph, y = se, 0.0, se
        out(f"  {i:>6} {TYPE[ty]:8s} {'có' if has_h else 'không':6s} {'mở' if gate else 'đóng':5s} {se:+9.4f} "
            f"{sh:+12.4f} ({bi[0]:.6f}; {bi[1]:.6f}) {pe:+13.4f} {ph:+15.6f} {y:+9.4f} {sc_file[i]:+10.4f}"
            f"  | {ten(i, 40)}")
        if i == D3100:
            pe1, ph1 = bu[0] * bi[0] * se, bu[1] * bi[1] * sh
            out(f"         (nếu cổng mở cho thân như bản v1: {pe1:+.4f} + {ph1:+.6f} = {pe1 + ph1:+.4f}; biến thể A "
                f"không cộng phần này)")
# đếm cổng mở trên toàn bộ sản phẩm
it_arr = np.array([it_code[x[1]] for x in ITEM])
has_arr = np.array([("item", i) in loc for i in range(len(ITEM))])
out(f"\n  Toàn bộ {len(ITEM):,} sản phẩm: có đỉnh trong H {int(has_arr.sum()):,} (thân {int((has_arr & (it_arr == 0)).sum())},"
    f" ống {int((has_arr & (it_arr == 1)).sum())}); cổng mở (ống có đỉnh trong H) {int((has_arr & (it_arr == 1)).sum()):,}")
out(f"  Với người 409, số sản phẩm có ŷ khác e_uᵀe_i (cổng mở): {int((has_arr & (it_arr == 1)).sum()):,}; "
    f"mọi thân máy (kể cả D3100) có ŷ = e_uᵀe_i")

# ================= M8 =================
out("\n[M8]")
Mrow = Mz["M"][brow[D3100]]
lens_iids = {k: iid for iid, k in lcol.items()}
pos = [lens_iids[k] for k in np.flatnonzero(np.isin(Mrow, [MUC.index("compatible_with"), MUC.index("crops_sensor")]))]
neg = [lens_iids[k] for k in np.flatnonzero(np.isin(Mrow, [MUC.index("incompatible"), MUC.index("requires_adapter")]))]
unk = [lens_iids[k] for k in np.flatnonzero(Mrow == MUC.index("unknown"))]
out(f"  Hàng D3100 của M: dương (Q+) {len(pos)}, âm (Q−) {len(neg)}, unknown {len(unk)}")
with torch.no_grad():
    hn = F.normalize(h2, dim=1)
    s = lambda l_: float(hn[d] @ hn[loc[("item", l_)]]) / TAU  # noqa: E731
    s_neg = np.array([s(l_) for l_ in neg])
    lse_neg = float(torch.logsumexp(torch.as_tensor(s_neg), 0))
    terms = {}
    for l_ in pos:
        sp = s(l_)
        terms[l_] = float(np.logaddexp(sp, lse_neg) - sp)
out(f"  cos(h_D3100, h_l) của ống âm: min {s_neg.min() * TAU:+.4f}, max {s_neg.max() * TAU:+.4f}, TB {s_neg.mean() * TAU:+.4f};"
    f" log Σ_l− exp(cos/τ) = {lse_neg:.4f}")
for l_ in (13212, 15485):
    out(f"  cặp dương (D3100, {l_}): cos {s(l_) * TAU:+.4f}, cos/τ {s(l_):+.4f}, số hạng −log(e^s+/(e^s+ + Σ e^s−)) "
        f"= {terms[l_]:.6f}")
tv = np.array(list(terms.values()))
out(f"  219 số hạng của D3100: TB {tv.mean():.6f}, min {tv.min():.6f}, max {tv.max():.6f}")
# L_comp toàn bộ (tham số đã học)
Mfull = Mz["M"]
with torch.no_grad():
    bl = torch.tensor([loc[("item", imap[a])] for a in Mz["body_asin"].tolist()])
    ll = torch.tensor([loc[("item", imap[a])] for a in Mz["lens_asin"].tolist()])
    S = hn[bl] @ hn[ll].T / TAU
    Mp = torch.as_tensor(np.isin(Mfull, [1, 2]))
    Mn = torch.as_tensor(np.isin(Mfull, [0, 3]))
    lse = torch.logsumexp(S.masked_fill(~Mn, -float("inf")), 1)
    rows_ = Mp.nonzero()[:, 0]
    lc_all = float((torch.logaddexp(S[Mp], lse[rows_]) - S[Mp]).mean())
out(f"  L_comp trên toàn bộ {int(Mp.sum()):,} cặp dương, {int(Mn.sum()):,} cặp âm (mô hình đã học, epoch {ck['epoch']}): "
    f"{lc_all:.6f}")
# BPR của một bộ ba
for j in (13212, TEST):
    diff = sc_file[D3100] - sc_file[j]
    out(f"  bộ ba (409, D3100, {j}): ŷ_ui − ŷ_uj = {sc_file[D3100]:+.4f} − ({sc_file[j]:+.4f}) = {diff:+.4f}; "
        f"−ln σ = {float(F.softplus(torch.tensor(-diff))):.6f}")
n_tr = sum(len(ln.split()) - 1 for ln in (OUT / "M1_train.txt").read_text(encoding="utf-8").splitlines() if ln.strip())
nb = math.ceil(n_tr / 2048)
out(f"  R_train: {n_tr:,} cặp; lô 2.048 -> {nb} lô mỗi epoch (lô cuối {n_tr - 2048 * (nb - 1)} bộ ba)")
l2 = 1e-3
e0u, e0i = sd["user_emb.weight"][U409], sd["item_emb.weight"][D3100]
out(f"  ‖e^(0)_409‖² = {float(e0u.pow(2).sum()):.4f}, ‖e^(0)_D3100‖² = {float(e0i.pow(2).sum()):.4f} (vector lớp 0 đã học)")
log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
