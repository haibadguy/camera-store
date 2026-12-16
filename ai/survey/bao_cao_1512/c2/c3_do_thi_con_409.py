# -*- coding: utf-8 -*-
"""C3 (16/12/2026): vẽ đồ thị con THẬT của Đồ thị tri thức G quanh người 409 (hình số liệu, vẽ bằng script).

CHỈ ĐỌC output notebook (kmain_out_v11/out): M4_kg_hetero.pt (G), M4_H.npz (H), M4_kg_node_index.json (tên đỉnh),
M10_top10_4_nguoi.csv (top-10 của người 409). Ghi: một PNG 300 dpi vào hinh/script/ và log (không ghi đè).

Quy tắc chọn đỉnh (không chọn tay từng đỉnh):
  1. Người 409.
  2. Mọi sản phẩm 409 nối tới bằng interacted_with trong G (tức các món trong R_train của 409).
  3. Các ống mà thân của 409 nối tới bằng compatible_with VÀ nằm trong top-10 của người 409 ở hệ thống triển khai
     (LightGCN đối chứng + mặt nạ, file M10_top10_4_nguoi.csv, mo_hinh = LightGCN).
  4. Mọi đỉnh thuộc tính (ngàm, khổ cảm biến, khoảng tiêu cự, nhóm khẩu độ, mục đích) mà các sản phẩm ở bước 2–3 nối
     tới bằng has_spec hoặc suitable_for.
  5. Cạnh vẽ: mọi cạnh chiều xuôi của G có hai đầu đều là đỉnh đã chọn (đồ thị con cảm sinh). Chiều ngược rev_* không vẽ.
  6. Hai đỉnh tóm tắt: "k người dùng khác" (người khác có interacted_with tới thân của 409) và "m ống kính khác"
     (ống compatible_with của thân 409 ngoài các ống ở bước 3). Đỉnh tóm tắt không phải một đỉnh của G.
Đỉnh hoặc cạnh có trong đồ thị con phần cứng H vẽ viền / nét đậm liền; chỉ có trong G thì viền nét đứt / nét xám.

Chạy:
  E:/DATN/camera-store/ai/.venv/Scripts/python.exe -X utf8 -I -B c3_do_thi_con_409.py <log mới> <png mới>
"""
import csv
import hashlib
import json
import pathlib
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from matplotlib.patches import Ellipse, FancyArrowPatch  # noqa: E402

warnings.filterwarnings("ignore")
OUT = pathlib.Path("E:/DATN/kaggle_pkg/pipeline_v4/kmain_out_v11/out")
U409 = 409

log_path, png_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for p in (log_path, png_path):
    if p.exists():
        sys.exit(f"{p} đã có, không ghi đè")
lines = []


def out(s=""):
    lines.append(str(s))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


G = torch.load(OUT / "M4_kg_hetero.pt", map_location="cpu", weights_only=False)
nidx = json.loads((OUT / "M4_kg_node_index.json").read_text(encoding="utf-8"))
Z = np.load(OUT / "M4_H.npz", allow_pickle=False)
for f in ["M4_kg_hetero.pt", "M4_H.npz", "M4_kg_node_index.json", "M10_top10_4_nguoi.csv"]:
    out(f"đọc {f}: sha256 {sha(OUT / f)}")
item_type = G["item"].item_type.numpy()
TYPE_VI = {0: "thân máy", 1: "ống kính", 2: "phụ kiện", 3: "máy ảnh khác"}


def fwd(rel, src_t, dst_t):
    return G[(src_t, rel, dst_t)].edge_index


# ---- chọn đỉnh ----
iw = fwd("interacted_with", "user", "item")
train409 = sorted(iw[1, iw[0] == U409].tolist())
bodies = [i for i in train409 if item_type[i] == 0]
assert len(bodies) == 1, bodies
B = bodies[0]
cw = fwd("compatible_with", "item", "item")
lens_B = sorted(cw[1, cw[0] == B].tolist())
top10 = [int(r["iid"]) for r in csv.DictReader(open(OUT / "M10_top10_4_nguoi.csv", encoding="utf-8"))
         if r["uid"] == str(U409) and r["mo_hinh"] == "LightGCN"]
lens_sel = [l for l in top10 if l in set(lens_B)]
items_sel = train409 + lens_sel
out(f"\nbước 2: sản phẩm train của 409 = {train409}; thân = {B}")
out(f"bước 3: top-10 của 409 (LightGCN + mặt nạ) = {top10}; ống compatible_with của {B} trong đó = {lens_sel}")

attr_edges = []          # (iid, quan hệ, loại đích, tên đích)
for rel, dt in [("has_spec", "mount"), ("has_spec", "sensor_format"), ("has_spec", "focal_range"),
                ("has_spec", "aperture_class"), ("suitable_for", "usecase")]:
    st = G[("item", rel, dt)]
    for k in range(st.edge_index.shape[1]):
        s, d = int(st.edge_index[0, k]), int(st.edge_index[1, k])
        if s in items_sel:
            attr_edges.append((s, rel, dt, nidx[dt][d]))
out(f"bước 4: cạnh thuộc tính của các sản phẩm đã chọn: {len(attr_edges)}")

others_users = int((iw[1] == B).sum()) - 1
others_lens = len(lens_B) - len(lens_sel)
for rel in ["crops_sensor", "requires_adapter"]:
    out(f"  thân {B} —{rel}→ ống: {int((fwd(rel, 'item', 'item')[0] == B).sum())} cạnh")

# ---- dựng đồ thị networkx ----
g = nx.DiGraph()
g.add_node("u409", kind="user", label="Người dùng\n409")
g.add_node("u_khac", kind="user", label=f"{others_users} người dùng\nkhác", summary=True)
SHORT = {155: ("Túi Tamrac 5747", "Tamrac 5747"), 1138: ("PowerShot IXY", "PowerShot IXY D800"),
         9022: ("Nikon D3100", "D3100"), 13212: ("35mm f/1.8G", "35mm f/1.8G"),
         15485: ("55-200mm f/4-5.6", "55-200mm f/4-5.6G")}
for i in items_sel:
    short, must = SHORT[i]
    assert must in nidx["item"][i][2], (i, nidx["item"][i])          # tên rút gọn phải lấy từ tiêu đề thật
    g.add_node(f"i{i}", kind="item", label=f"{short}\n{TYPE_VI[int(item_type[i])]} · {i}", iid=i)
g.add_node("l_khac", kind="item", label=f"{others_lens} ống kính\nkhác", summary=True)
TEN_LOAI = {"mount": "ngàm", "sensor_format": "khổ cảm biến", "focal_range": "tiêu cự",
            "aperture_class": "khẩu độ", "usecase": "mục đích"}


def attr_label(dt, name):
    if dt == "focal_range":
        name = name + " mm"
    if dt == "aperture_class":
        name = name.replace("<=", "≤ f/").replace(">", "> f/")
    return f"{name}\n{TEN_LOAI[dt]}"


for s, rel, dt, name in attr_edges:
    nid = f"{dt}:{name}"
    if nid not in g:
        g.add_node(nid, kind="attr", label=attr_label(dt, name), dtype=dt, name=name)
for i in train409:
    g.add_edge("u409", f"i{i}", rel="interacted_with")
g.add_edge("u_khac", f"i{B}", rel=f"interacted_with ({others_users} cạnh)", summary=True)
for l_ in lens_sel:
    g.add_edge(f"i{B}", f"i{l_}", rel="compatible_with")
g.add_edge(f"i{B}", "l_khac", rel=f"compatible_with ({others_lens} cạnh)", summary=True)
for s, rel, dt, name in attr_edges:
    g.add_edge(f"i{s}", f"{dt}:{name}", rel=rel)

# ---- đỉnh / cạnh nào có trong H ----
loai, ten = Z["loai_dinh"], Z["ten_dinh"]
hloc = {(l_, t): k for k, (l_, t) in enumerate(zip(loai.tolist(), ten.tolist()))}
rel_h = Z["rel_names"].tolist()
hedges = set()
for (s, d), r in zip(Z["edge_index"].T.tolist(), Z["edge_type"].tolist()):
    if not rel_h[r].startswith("rev_"):
        hedges.add((s, d))


def hkey(n):
    a = g.nodes[n]
    if a["kind"] == "item" and "iid" in a:
        return ("item", str(a["iid"]))
    if a["kind"] == "attr":
        return (a["dtype"], a["name"])
    return None


for n, a in g.nodes(data=True):
    if a.get("summary"):
        a["in_h"] = n == "l_khac" and all(("item", str(l_)) in hloc for l_ in lens_B)
    else:
        a["in_h"] = hkey(n) in hloc
for s, d, a in g.edges(data=True):
    if a.get("summary"):
        a["in_h"] = s == f"i{B}" and all((hloc[("item", str(B))], hloc[("item", str(l_))]) in hedges
                                         for l_ in lens_B if l_ not in lens_sel)
    else:
        ks, kd = hkey(s), hkey(d)
        a["in_h"] = ks in hloc and kd in hloc and (hloc[ks], hloc[kd]) in hedges

out(f"\nĐỈNH ({g.number_of_nodes()}):")
for n, a in g.nodes(data=True):
    out(f"  {n:28s} loại {a['kind']:5s} | trong H: {a['in_h']} | {'đỉnh tóm tắt | ' if a.get('summary') else ''}"
        f"nhãn: {a['label'].replace(chr(10), ' / ')}")
out(f"\nCẠNH chiều xuôi ({g.number_of_edges()}):")
for s, d, a in g.edges(data=True):
    out(f"  {s:20s} —{a['rel']}→ {d:28s} | trong H: {a['in_h']}")
out(f"\nH: đỉnh có trong H {sum(a['in_h'] for _, a in g.nodes(data=True))}, "
    f"cạnh có trong H {sum(a['in_h'] for _, _, a in g.edges(data=True))}")

# ---- vẽ ----
POS = {"u_khac": (1.5, 10.8), "u409": (1.3, 6.6), "i155": (1.6, 3.7), "i1138": (4.1, 2.2),
       f"i{B}": (4.9, 6.6), "l_khac": (4.9, 10.8), "mount:nikon_f": (7.2, 10.8), "sensor_format:apsc": (7.2, 2.4),
       "i13212": (10.6, 8.4), "i15485": (10.6, 4.8),
       "focal_range:24-35": (14.9, 10.9), "aperture_class:<=2.0": (14.9, 9.6),
       "focal_range:36-70": (14.9, 7.2), "focal_range:71-135": (14.9, 5.9), "focal_range:136-300": (14.9, 4.6),
       "aperture_class:<=4": (14.9, 3.3), "usecase:the_thao_chim": (11.9, 2.1)}
missing = set(g.nodes) - set(POS)
assert not missing, f"chưa có vị trí cho {missing}"
# màu theo nhóm loại đỉnh (3 ô đầu của bảng màu mặc định, đã kiểm validate_palette.js --pairs all: không ô nào FAIL);
# loại cụ thể của từng đỉnh in ngay trong nhãn, nên màu chỉ là mã hóa phụ.
COL = {"user": "#257de0", "item": "#f47230", "attr": "#00b894"}


def tint(hexc, a=0.22):
    c = np.array([int(hexc[k:k + 2], 16) for k in (1, 3, 5)]) / 255
    return tuple(1 - a * (1 - c))


plt.rcParams.update({"font.family": "Arial", "font.size": 7})
W, Hh = 16.0, 11.9
fig = plt.figure(figsize=(W / 2.54, Hh / 2.54), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, Hh)
ax.set_aspect("equal")
ax.axis("off")
r = fig.canvas.get_renderer()
inv = ax.transData.inverted()
patch = {}
for n, a in g.nodes(data=True):
    x, y = POS[n]
    t = ax.text(x, y, a["label"], ha="center", va="center", fontsize=7, zorder=4, linespacing=1.15,
                color="#191919")
    bb = t.get_window_extent(r)
    (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    w, h = (x1 - x0) * 1.32 + 0.35, (y1 - y0) * 1.45 + 0.28
    e = Ellipse((x, y), w, h, facecolor=tint(COL[a["kind"]]), edgecolor=COL[a["kind"]] if a["in_h"] else "#555555",
                linewidth=1.3 if a["in_h"] else 0.8, linestyle="-" if a["in_h"] else (0, (3, 2)), zorder=3)
    ax.add_patch(e)
    patch[n] = e
    a["wh"] = (w, h)
LBL_T = {("i15485", "mount:nikon_f"): 0.66, ("i13212", "sensor_format:apsc"): 0.66,
         ("i13212", "mount:nikon_f"): 0.5, ("i15485", "sensor_format:apsc"): 0.5,
         ("i9022", "i13212"): 0.36, ("i9022", "i15485"): 0.36}
LBL_OFF = {("u409", "i9022"): 0.6}
for s_, d, a in g.edges(data=True):
    col = "#333333" if a["in_h"] else "#8a8a8a"
    ar = FancyArrowPatch(POS[s_], POS[d], patchA=patch[s_], patchB=patch[d], arrowstyle="-|>", mutation_scale=7,
                         linewidth=1.0 if a["in_h"] else 0.8, color=col, shrinkA=0.5, shrinkB=0.5, zorder=2)
    ax.add_patch(ar)
    (x0, y0), (x1, y1) = POS[s_], POS[d]
    L = np.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L

    def r_el(n):                                           # khoảng từ tâm elip tới viền theo hướng cạnh
        a_, b_ = g.nodes[n]["wh"][0] / 2, g.nodes[n]["wh"][1] / 2
        return 1 / np.hypot(ux / a_, uy / b_)
    rs, rd = r_el(s_), r_el(d)
    t = LBL_T.get((s_, d), (rs + (L - rs - rd) / 2) / L)  # mặc định: giữa khoảng hở giữa hai elip
    off = LBL_OFF.get((s_, d), 0.0)                        # dời nhãn vuông góc với cạnh (cm), cho cạnh ngắn
    ang = np.degrees(np.arctan2(y1 - y0, x1 - x0))
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    ax.text(x0 + t * (x1 - x0) - off * uy, y0 + t * (y1 - y0) + off * ux, a["rel"], ha="center", va="center", fontsize=7,
            color="#191919", zorder=5, rotation=ang, rotation_mode="anchor",
            bbox=dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none"))

# chú giải: hàng trên là màu đỉnh và viền liền, hàng dưới là viền đứt và hai kiểu cạnh
ly0, ly1 = 0.95, 0.35


def leg_el(x, y, fc, ec, lw, ls="-"):
    ax.add_patch(Ellipse((x + 0.4, y), 0.8, 0.4, facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls))


def leg_ar(x, y, col, lw):
    ax.add_patch(FancyArrowPatch((x, y), (x + 0.8, y), arrowstyle="-|>", mutation_scale=7, color=col, linewidth=lw))


x = 0.3
for k, txt in [("user", "Người dùng"), ("item", "Sản phẩm"), ("attr", "Giá trị thuộc tính")]:
    leg_el(x, ly0, tint(COL[k]), COL[k], 1.3)
    ax.text(x + 0.95, ly0, txt, ha="left", va="center")
    x += 0.95 + len(txt) * 0.14 + 0.4
leg_el(x, ly0, "white", "#333333", 1.3)
ax.text(x + 0.95, ly0, "viền liền: đỉnh có trong H", ha="left", va="center")
x = 0.3
leg_el(x, ly1, "white", "#555555", 0.8, (0, (3, 2)))
ax.text(x + 0.95, ly1, "viền đứt: đỉnh chỉ có trong G", ha="left", va="center")
x += 0.95 + 3.9
leg_ar(x, ly1, "#333333", 1.0)
ax.text(x + 0.95, ly1, "cạnh có trong H", ha="left", va="center")
x += 0.95 + 2.4
leg_ar(x, ly1, "#8a8a8a", 0.8)
ax.text(x + 0.95, ly1, "cạnh chỉ có trong G", ha="left", va="center")
png_path.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(png_path, dpi=300, facecolor="white")
out(f"\nĐã ghi {png_path}: {W} × {Hh} cm ở 300 dpi, sha256 {sha(png_path)}")
log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
