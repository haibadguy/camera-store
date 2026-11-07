"""Hàm lõi CRC cho thiết kế thiet_ke_crc.md bản 3 (không phụ thuộc repo, để kiểm thử dựng tay dùng chung).

Ký hiệu: lưới λ_j = j/1000, j = 0..1000. Ống chưa rõ / bị che được GIỮ ⇔ r < 1 − λ (r = (1 − cos)/2).
Danh sách: mỗi hàng là ứng viên đã xếp (điểm giảm, π tăng). Mã trạng thái thật của ứng viên:
  0 = không phải ống, 1 = ống an toàn (M = 1 với ≥ 1 thân), 2 = ống chắc chắn vi phạm, 3 = ống chưa rõ thật (None).
"""
import numpy as np

LAM = np.arange(1001) / 1000.0
J = len(LAM)
# ngưỡng 1 − λ_j tính thẳng là (1000 − j)/1000 để tránh lệch làm tròn (1 − 0,7 = 0,30000000000000004 trong float)
THR = (1000 - np.arange(1001)) / 1000.0
K_DEFAULT = 10


# -- CRC ------------------------------------------------------------------------------------------

def crc_lambda_index(curves, alpha, B=1.0):
    """curves [n, J] (mất mát từng người theo λ, không tăng). Trả (chỉ số j của λ̂, n).
    λ̂ = inf{λ : n/(n+1)·R̂(λ) + B/(n+1) ≤ α}; tập rỗng -> λ_max (j = J−1). (bài gốc eq. 4)"""
    n = curves.shape[0]
    if n == 0:
        return J - 1, 0
    R = curves.mean(axis=0)
    ok = (n / (n + 1)) * R + B / (n + 1) <= alpha
    idx = np.flatnonzero(ok)
    return (int(idx[0]) if len(idx) else J - 1), n


def keep_by_lambda(r, j):
    """Giữ ⇔ r < 1 − λ_j. r: mảng bất kỳ."""
    return r < THR[j]


def item_keep_grid(r):
    """[m, J] bool: ống có điểm r được giữ ở từng λ."""
    return r[:, None] < THR[None, :]


def user_curves(u_of_item, r, viol, n_a, K=K_DEFAULT):
    """Từ danh sách ống trong A_u (u_of_item = chỉ số người 0..U−1, r, viol bool) và n_a[u] = |A_u| (≥ 1),
    trả dict {'norm','slot','any'} -> [U, J] float. Chỉ ống vi phạm mới đóng góp vào mất mát."""
    U = len(n_a)
    cnt = np.zeros((U, J), dtype=np.float64)
    sel = np.flatnonzero(viol)
    if len(sel):
        g = item_keep_grid(r[sel]).astype(np.float64)
        np.add.at(cnt, u_of_item[sel], g)
    return {"norm": cnt / n_a[:, None], "slot": cnt / K, "any": (cnt > 0).astype(np.float64)}


def assert_nonincreasing(curves, name):
    d = np.diff(curves, axis=1)
    bad = int((d > 1e-12).sum())
    assert bad == 0, f"{name}: {bad} chỗ mất mát TĂNG theo λ"
    return True


# -- dựng danh sách --------------------------------------------------------------------------------

def first_k(ok, K=K_DEFAULT):
    """ok [U, Mc] bool -> (orig [U, Mc] bool: K vị trí ok đầu tiên mỗi hàng, last [U]: vị trí của ô thứ K)."""
    cs = np.cumsum(ok, axis=1)
    assert (cs[:, -1] >= K).all(), "thiếu ứng viên: có hàng không đủ K sản phẩm hợp lệ"
    orig = ok & (cs <= K)
    last = np.argmax(cs >= K, axis=1)
    return orig, last


def sim_world(code, in_h, K=K_DEFAULT):
    """Thế giới giả lập (thiết kế 3.1, QĐ 11). Trả (orig, isA, viol, safe).
    - ống chưa rõ thật (mã 3) bị bỏ, kể cả khi thuộc H;
    - ống chắc vi phạm ngoài H bị mặt nạ chặn; ống H (mã 1, 2) không bị chặn, nằm trong A_u, nhãn = (mã == 2);
    - vùng an toàn để lấp: không phải ống, hoặc ống an toàn NGOÀI H (M đã che H, RT R7 (i))."""
    safe = (code == 0) | ((code == 1) & ~in_h)
    h_lab = in_h & ((code == 1) | (code == 2))
    ok = safe | h_lab
    orig, last = first_k(ok, K)
    isA = orig & h_lab
    viol = code == 2
    return orig, last, isA, viol, safe


def real_world(code, K=K_DEFAULT):
    """Thế giới thật: mặt nạ QĐ 4-9 chặn mã 2; A_u = ống chưa rõ thật (mã 3) trong top-K; vùng an toàn = mã 0, 1."""
    ok = code != 2
    orig, last = first_k(ok, K)
    isA = orig & (code == 3)
    safe = (code == 0) | (code == 1)
    return orig, last, isA, safe


def final_list(orig, last, isA, keep, safe):
    """Danh sách cuối sau khi chặn ống A không được giữ và lấp bằng vùng an toàn NẰM SAU ô thứ K (QĐ 9).
    keep [U, Mc] bool (chỉ có nghĩa ở ô isA). A_u lấy từ orig, trước khi lấp (RT R7 (ii))."""
    blocked = isA & ~keep
    nb = blocked.sum(axis=1)
    pos = np.arange(orig.shape[1])[None, :]
    after = safe & (pos > last[:, None])
    cs = np.cumsum(after, axis=1)
    assert (cs[:, -1] >= nb).all(), "thiếu sản phẩm an toàn để lấp"
    refill = after & (cs <= nb[:, None])
    return (orig & ~blocked) | refill, blocked


def ndcg_recall_at_k(final, cand, pos_item, K=K_DEFAULT):
    """NDCG@K, Recall@K (1 item cần đoán / người) trên danh sách cuối. cand [U, Mc] mã sản phẩm."""
    hit_cell = final & (cand == pos_item[:, None])
    hit = hit_cell.any(axis=1)
    rank = np.where(hit, (np.cumsum(final, axis=1) * hit_cell).max(axis=1), 0)
    assert (rank[hit] <= K).all()
    ndcg = np.where(hit, 1.0 / np.log2(np.maximum(rank, 1) + 1.0), 0.0)
    return ndcg, hit.astype(np.float64)
