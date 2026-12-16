# -*- coding: utf-8 -*-
"""C2 (16/12/2026): đếm đỉnh, cạnh của Đồ thị tri thức G và đồ thị con phần cứng H, và kiểm "cạnh có trọng số không".

CHỈ ĐỌC output của notebook (phiên bản chạy trên Kaggle, thư mục kmain_out_v11/out), không ghi gì ngoài log.

Ví dụ trước: cạnh (409 —interacted_with→ D3100) trong G chỉ là một cặp chỉ số (409, 9022) trong edge_index, không kèm số
nào. Khi M5 (LightGCN) lan truyền, cạnh này nhân hệ số 1/√(|N_409|·|N_D3100|) = 1/√(3·100); hệ số đó tính từ BẬC của hai
đỉnh lúc chạy, không lưu trên cạnh. Khi M6 (RGAT) lan truyền, cạnh (ống → D3100) nhân hệ số chú ý α, tính từ tham số
đã học và vector hai đầu cạnh; α cũng không lưu trên cạnh. Script kiểm đúng các điều này trên file thật.

Chạy:
  E:/DATN/camera-store/ai/.venv/Scripts/python.exe -X utf8 -I -B c2_dem_do_thi.py <log mới>
"""
import collections
import hashlib
import json
import pathlib
import sys
import warnings

import numpy as np
import torch

warnings.filterwarnings("ignore")
OUT = pathlib.Path("E:/DATN/kaggle_pkg/pipeline_v4/kmain_out_v11/out")
U409, D3100 = 409, 9022

log_path = pathlib.Path(sys.argv[1])
if log_path.exists():
    sys.exit(f"log {log_path} đã có, không ghi đè; đặt tên mới")
lines = []


def out(s=""):
    lines.append(str(s))


def vn(x):
    return f"{x:,}".replace(",", ".")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------- G ----------------
pg = OUT / "M4_kg_hetero.pt"
G = torch.load(pg, map_location="cpu", weights_only=False)
out(f"G = {pg} | sha256 {sha(pg)}")
out()
out("1. Loại đỉnh của G (số đỉnh; thuộc tính lưu trên đỉnh)")
tong_dinh = 0
for nt in G.node_types:
    st = G[nt]
    tong_dinh += st.num_nodes
    attrs = {k: tuple(v.shape) for k, v in st.items() if torch.is_tensor(v)}
    out(f"  {nt:15s} {vn(st.num_nodes):>7} đỉnh | thuộc tính đỉnh: {attrs or 'không có'}")
out(f"  Tổng: {vn(tong_dinh)} đỉnh, {len(G.node_types)} loại")
nidx = json.loads((OUT / "M4_kg_node_index.json").read_text(encoding="utf-8"))
out(f"  item.x gồm {len(nidx['item_x'])} cột: {nidx['item_x']}")
out(f"  item_type: {nidx['item_type_code']}")
it = G["item"].item_type.numpy()
out("  số sản phẩm theo loại: " + ", ".join(f"{k} {vn(int((it == v).sum()))}" for k, v in nidx["item_type_code"].items()))
for nt in ["mount", "sensor_format", "focal_range", "aperture_class", "usecase"]:
    out(f"  tên đỉnh {nt}: {list(nidx[nt])}")
    if "x" in G[nt]:
        x = G[nt].x
        out(f"    {nt}.x là ma trận đơn vị {tuple(x.shape)}: {bool(torch.equal(x, torch.eye(x.shape[0], dtype=x.dtype)))}")
out()

out("2. Loại cạnh của G (số cạnh; mọi thuộc tính lưu trên cạnh ngoài edge_index)")
fwd, rev = 0, 0
TEN_TRONG_SO = {"edge_weight", "edge_attr", "weight", "w", "trong_so"}
co_trong_so = False
for et in G.edge_types:
    st = G[et]
    n = st.edge_index.shape[1]
    extra = {k: v for k, v in st.items() if k != "edge_index"}
    co_trong_so |= bool(TEN_TRONG_SO & set(extra))
    if et[1].startswith("rev_"):
        rev += n
    else:
        fwd += n
    mo_ta = []
    for k, v in extra.items():
        c = collections.Counter(v.tolist())
        mo_ta.append(f"{k} ({str(v.dtype).replace('torch.', '')}, giá trị: "
                     + ", ".join(f"{a}→{vn(b)}" for a, b in sorted(c.items())) + ")")
    out(f"  {'(' + ', '.join(et) + ')':55s} {vn(n):>9} | {'; '.join(mo_ta) or 'chỉ edge_index'}")
out(f"  Chiều xuôi: {len([e for e in G.edge_types if not e[1].startswith('rev_')])} loại, {vn(fwd)} cạnh; "
    f"chiều ngược: {vn(rev)}; tổng {len(G.edge_types)} loại, {vn(fwd + rev)} cạnh")
out(f"  Có thuộc tính tên kiểu trọng số ({sorted(TEN_TRONG_SO)}) trên loại cạnh nào không: {co_trong_so}")
out()

# đỉnh 409, D3100 trong G
out("3. Đỉnh của người 409 và của D3100 (iid 9022) trong G")
for et in G.edge_types:
    ei = G[et].edge_index
    if et[0] == "user":
        k = (ei[0] == U409).nonzero().view(-1)
        if len(k):
            out(f"  409 —{et[1]}→ {et[2]}: {len(k)} cạnh, tới {ei[1, k].tolist()}")
    if et[0] == "item" and not et[1].startswith("rev_"):
        k = (ei[0] == D3100).nonzero().view(-1)
        if len(k):
            dst = ei[1, k].tolist()
            ten = [nidx[et[2]][d] if et[2] != "item" else d for d in dst]
            extra = {a: collections.Counter(G[et][a][k].tolist()) for a in G[et].keys() if a != "edge_index"}
            out(f"  D3100 —{et[1]}→ {et[2]}: {len(k)} cạnh; {ten[:8]}{' …' if len(ten) > 8 else ''} {extra or ''}")
    if et[2] == "item" and et[0] == "item" and not et[1].startswith("rev_"):
        k = (ei[1] == D3100).nonzero().view(-1)
        if len(k):
            out(f"  ? —{et[1]}→ D3100: {len(k)} cạnh")
out()

# ---------------- H ----------------
ph = OUT / "M4_H.npz"
Z = np.load(ph, allow_pickle=False)
out(f"H = {ph} | sha256 {sha(ph)}")
out(f"  các mảng trong file: {[(k, Z[k].shape, str(Z[k].dtype)) for k in Z.files]}")
loai, ten = Z["loai_dinh"], Z["ten_dinh"]
c = collections.Counter(loai.tolist())
out("4. Đỉnh của H: " + ", ".join(f"{k} {vn(v)}" for k, v in c.items()) + f"; tổng {vn(len(loai))}")
items_h = [int(t) for l_, t in zip(loai, ten) if l_ == "item"]
ct = collections.Counter(int(it[i]) for i in items_h)
inv_t = {v: k for k, v in nidx["item_type_code"].items()}
out("  sản phẩm của H theo loại: " + ", ".join(f"{inv_t[k]} {vn(v)}" for k, v in sorted(ct.items())))
out(f"  tên đỉnh mount/sensor/usecase trong H: "
    + "; ".join(f"{t}: {sorted(set(ten[loai == t].tolist()))}" for t in ["mount", "sensor_format", "usecase"]))
rel = Z["rel_names"]
et_h = Z["edge_type"]
cnt = collections.Counter(et_h.tolist())
out("5. Quan hệ của H (số cạnh)")
fwd_h = 0
for r, name in enumerate(rel):
    out(f"  {r:>2} {name:38s} {vn(cnt[r]):>8}")
    if not name.startswith("rev_"):
        fwd_h += cnt[r]
out(f"  {len(rel)} quan hệ ({len([r for r in rel if not r.startswith('rev_')])} xuôi), {vn(fwd_h)} cạnh xuôi, "
    f"{vn(len(et_h))} cạnh kể cả chiều ngược")
out(f"  File H có mảng trọng số cạnh không: {any(k not in ('edge_index', 'edge_type', 'rel_names', 'loai_dinh', 'ten_dinh') for k in Z.files)}")
out()

# G -> H: compatible_with tách, has_spec_mount bị lọc bằng các cờ
out("6. Từ G sang H: các cờ trên cạnh chỉ dùng để LỌC hoặc TÁCH quan hệ")
cw = G[("item", "compatible_with", "item")]
cu = cw.crop_unknown
out(f"  compatible_with của G {vn(cw.edge_index.shape[1])} = crop_unknown 0: {vn(int((cu == 0).sum()))} "
    f"(-> quan hệ compatible_with của H) + crop_unknown 1: {vn(int((cu == 1).sum()))} (-> compatible_with_crop_unknown)")
hm = G[("item", "has_spec", "mount")]
src_t = it[hm.edge_index[0].numpy()]
bang = collections.Counter(zip([inv_t[t] for t in src_t], hm.src_phu_kien.tolist(), hm.ngam_khong_chac.tolist(),
                               hm.phia.tolist()))
out("  has_spec→mount của G theo (loại sản phẩm, src_phu_kien, ngam_khong_chac, phia):")
for k, v in sorted(bang.items()):
    giu = k[0] in ("than", "ong") and k[1] == 0 and k[2] == 0
    out(f"    {k}: {vn(v)} {'-> giữ trong H' if giu else '-> bỏ'}")
out(f"  giữ = {vn(sum(v for k, v in bang.items() if k[0] in ('than', 'ong') and k[1] == 0 and k[2] == 0))}; "
    f"bỏ vì ngam_khong_chac = 1: {vn(int((hm.ngam_khong_chac == 1).sum()))}; "
    f"bỏ vì src_phu_kien ≠ 0: {vn(int(((hm.src_phu_kien != 0) & (hm.ngam_khong_chac == 0)).sum()))}")
out()

# D3100 trong H
loc = {int(t): k for k, (l_, t) in enumerate(zip(loai, ten)) if l_ == "item"}
d = loc[D3100]
ei = Z["edge_index"]
out(f"7. D3100 trong H: đỉnh cục bộ {d}. Hàng xóm gửi tin TỚI D3100 (cạnh j → D3100) theo quan hệ:")
k = np.flatnonzero(ei[1] == d)
for r, n in sorted(collections.Counter(et_h[k].tolist()).items()):
    srcs = ei[0, k[et_h[k] == r]]
    nm = [f"{loai[s]}:{ten[s]}" for s in srcs[:5]]
    out(f"  {rel[r]:38s} {n:>4} hàng xóm, ví dụ {nm}")
out()

# ---------------- LightGCN: A nhị phân, hệ số từ bậc ----------------
out("8. Kênh hành vi (M5): ma trận kề A của R_train là 0/1; hệ số chuẩn hóa tính từ bậc lúc chạy")
deg_u, deg_i = collections.Counter(), collections.Counter()
pairs = set()
with open(OUT / "M1_train.txt", encoding="utf-8") as f:
    for ln in f:
        a = list(map(int, ln.split()))
        for i in a[1:]:
            pairs.add((a[0], i))
            deg_u[a[0]] += 1
            deg_i[i] += 1
n_pair = sum(deg_u.values())
out(f"  M1_train.txt: {vn(n_pair)} cặp (người, sản phẩm), cặp khác nhau {vn(len(pairs))} -> "
    f"mỗi ô của A là 1 hoặc 0, không có cặp lặp để cộng dồn: {n_pair == len(pairs)}")
iw = G[("user", "interacted_with", "item")].edge_index
out(f"  interacted_with của G trùng đúng các cặp này: {set(zip(iw[0].tolist(), iw[1].tolist())) == pairs}")
coef = 1 / np.sqrt(deg_u[U409] * deg_i[D3100])
out(f"  |N_409| = {deg_u[U409]}, |N_D3100| = {deg_i[D3100]} -> hệ số cạnh 409–D3100 = 1/√({deg_u[U409]}·{deg_i[D3100]}) "
    f"= {coef:.5f}")
vals = np.array([1 / np.sqrt(deg_u[u] * deg_i[i]) for u, i in pairs])
out(f"  hệ số chuẩn hóa trên {vn(len(vals))} cạnh: min {vals.min():.5f}, max {vals.max():.5f} "
    f"(khác nhau theo bậc, không phải số lưu trên cạnh)")
out()
out("9. Kênh phần cứng (M6): hệ số chú ý α của RGAT không có trong G hay H; script c4_so_m6_m8_409.py tính α từ "
    "checkpoint đã học.")
log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
