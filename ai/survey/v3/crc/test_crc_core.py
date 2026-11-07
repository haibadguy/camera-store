"""Kiểm thử dựng tay cho crc_core.py (thiết kế bản 3, mục 5.6). Chạy:
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B test_crc_core.py
In ĐẠT / KHÔNG ĐẠT từng ca; thoát mã 1 nếu có ca không đạt."""
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import crc_core as X  # noqa: E402
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

OUT = Path(__file__).resolve().parent
LOG = open(OUT / f"test_crc_core_{time.strftime('%Y%m%d_%H%M%S')}.log", "w", encoding="utf-8")
res = []


def log(s):
    print(s)
    LOG.write(s + "\n")


def check(name, cond, detail=""):
    res.append(bool(cond))
    log(f"[{'ĐẠT' if cond else 'KHÔNG ĐẠT'}] {name}" + (f" | {detail}" if detail else ""))


# (1) Ví dụ mục 4: 4 người, 7 ống bị che, α = 0,3, n = 4 -> λ̂ = 0,6; giữ A, D, G.
names = np.array(list("ABCDEFG"))
u = np.array([0, 0, 1, 2, 2, 3, 3])
r = np.array([0.2, 0.7, 0.4, 0.1, 0.5, 0.8, 0.3])
v = np.array([False, True, True, False, False, True, False])
n_a = np.array([2, 1, 2, 2], dtype=float)
cv = X.user_curves(u, r, v, n_a, K=3)
X.assert_nonincreasing(cv["norm"], "vd mục 4")
R = cv["norm"].mean(0)
check("(1a) R̂ theo khoảng: 0,5 / 0,375 / 0,25 / 0",
      np.allclose([R[0], R[199], R[200], R[299], R[300], R[599], R[600], R[1000]],
                  [0.5, 0.5, 0.375, 0.375, 0.25, 0.25, 0.0, 0.0]),
      f"R̂(0)={R[0]}, R̂(0,2)={R[200]}, R̂(0,3)={R[300]}, R̂(0,599)={R[599]}, R̂(0,6)={R[600]}")
j, n = X.crc_lambda_index(cv["norm"], 0.3)
kept = names[X.keep_by_lambda(r, j)]
check("(1b) λ̂ = 0,6 và giữ A, D, G", j == 600 and "".join(kept) == "ADG", f"λ̂={X.LAM[j]}, giữ {''.join(kept)}, n={n}")
j_naive = int(np.flatnonzero(R <= 0.3)[0])
check("(1c) chọn ngây thơ (không đệm) cho λ = 0,3", j_naive == 300, f"λ={X.LAM[j_naive]}")

# (2) Ví dụ phản chứng mục 3.2: K = 2; thứ tự P (ống an toàn ngoài H), X (H, an toàn, r 0,6), Y (H, vi phạm, r 0,3), Z (phụ kiện)
cand = np.array([[100, 101, 102, 103]])
code = np.array([[1, 1, 2, 0]])
in_h = np.array([[False, True, True, False]])
rr = np.array([[0.0, 0.6, 0.3, 0.0]])
orig, last, isA, viol, safe = X.sim_world(code, in_h, K=2)
check("(2a) danh sách gốc = [P, X], A_u = {X}", orig[0].tolist() == [True, True, False, False] and isA[0].tolist() == [False, True, False, False])
# lấp bằng vùng an toàn: số vi phạm trong danh sách cuối theo λ
viol_safe = []
viol_free = []
for jj in range(X.J):
    keep = X.keep_by_lambda(rr, jj)
    fin, _ = X.final_list(orig, last, isA, keep, safe)
    viol_safe.append(int((fin & viol & in_h & keep).sum() + (fin & viol & ~in_h).sum()))
    # lấp tự do (phản chứng): ô bị chặn được thay bằng ứng viên kế tiếp BẤT KỲ, ống H vẫn theo quy tắc giữ
    lst = [0, 1] if keep[0, 1] else [0, 2]
    nv = sum(1 for p in lst if code[0, p] == 2 and (not in_h[0, p] or keep[0, p]))
    viol_free.append(nv)
vs, vf = np.array(viol_safe), np.array(viol_free)
check("(2b) lấp bằng vùng an toàn: số vi phạm không tăng theo λ", (np.diff(vs) <= 0).all(), f"max={vs.max()}")
check("(2c) lấp tự do: số vi phạm TĂNG trên [0,4; 0,7) (không đơn điệu)",
      (np.diff(vf) > 0).any() and vf[400] == 1 and vf[699] == 1 and vf[700] == 0 and vf[399] == 0,
      f"vf(0,399)={vf[399]}, vf(0,4)={vf[400]}, vf(0,699)={vf[699]}, vf(0,7)={vf[700]}")

# (3) Ống H vi phạm không bị mặt nạ chặn nhưng bộ chấm thấy nhãn; ống vi phạm ngoài H bị chặn
code = np.array([[2, 2, 1, 0, 0, 0]])
in_h = np.array([[True, False, False, False, False, False]])
orig, last, isA, viol, safe = X.sim_world(code, in_h, K=3)
check("(3) ống H vi phạm có trong A_u với nhãn vi phạm; ống vi phạm ngoài H bị chặn",
      orig[0, 0] and isA[0, 0] and viol[0, 0] and not orig[0, 1])

# (4) vùng lấp dùng M đã che H: ống H an toàn dưới hạng K không được lấp lên
code = np.array([[1, 1, 1, 0, 0]])
in_h = np.array([[False, True, True, False, False]])
orig, last, isA, viol, safe = X.sim_world(code, in_h, K=2)
keep = np.zeros_like(in_h)                       # chặn mọi ống H
fin, blocked = X.final_list(orig, last, isA, keep, safe)
check("(4) ống H (vị trí 2) không được lấp; lấp bằng phụ kiện vị trí 3",
      fin[0].tolist() == [True, False, False, True, False], str(fin[0].tolist()))

# (5) A_u lấy từ danh sách gốc, trước khi lấp: sau khi lấp, không có ô A mới
check("(5) danh sách cuối không chứa ống H ngoài danh sách gốc", not (fin & in_h & ~orig).any())

# (6) ống chưa rõ thật (mã 3) không có trong danh sách giả lập, kể cả khi thuộc H
code = np.array([[3, 3, 1, 0, 0]])
in_h = np.array([[False, True, False, False, False]])
orig, last, isA, viol, safe = X.sim_world(code, in_h, K=2)
check("(6) mã 3 bị bỏ khỏi danh sách giả lập (cả khi thuộc H)", not orig[0, 0] and not orig[0, 1] and orig[0, 2] and orig[0, 3])

# (7) thế giới thật: A_u = mã 3 trong top-K; NDCG theo vị trí sau khi lấp
cand = np.array([[10, 11, 12, 13, 14]])
code = np.array([[3, 2, 1, 0, 1]])
orig, last, isA, safe = X.real_world(code, K=3)
keep = np.zeros_like(isA)
fin, _ = X.final_list(orig, last, isA, keep, safe)
nd, hit = X.ndcg_recall_at_k(fin, cand, np.array([14]), K=3)
check("(7) thế giới thật: chặn ống chưa rõ ở hạng 1, lấp ống 14; ống 14 ở hạng 3 -> NDCG = 1/log2(4) = 0,5",
      fin[0].tolist() == [False, False, True, True, True] and abs(nd[0] - 0.5) < 1e-12 and hit[0] == 1.0)

# (8) L_any, L_slot không tăng và L(1) = 0
check("(8) L_any, L_slot không tăng; L(λ=1) = 0",
      X.assert_nonincreasing(cv["any"], "any") and X.assert_nonincreasing(cv["slot"], "slot")
      and cv["norm"][:, -1].max() == 0 and cv["any"][:, -1].max() == 0)

ok = all(res)
log(f"\nTỔNG: {sum(res)}/{len(res)} ĐẠT -> {'ĐẠT CẢ' if ok else 'CÓ CA KHÔNG ĐẠT'}")
LOG.close()
sys.exit(0 if ok else 1)
