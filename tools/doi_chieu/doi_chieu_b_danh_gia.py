"""
doi_chieu_b_danh_gia.py -- Đối chiếu (b): tập cặp (người, sản phẩm) của tblDanhGia trong CSDL H2 trùng train ∪ val ∪ test
mà Recommendation Service đọc. Viết 15/12/2026.

Ví dụ: người 409 có 5 dòng tblDanhGia; xếp theo id (thứ tự thời gian trong từng người) thì 3 dòng đầu phải đúng dòng của
409 trong train.txt (cả thứ tự), dòng kế cuối là val.txt, dòng cuối là test.txt.

Các bước:
  1. kiem_goi.kiem: train.txt, val.txt, test.txt (và các file dữ liệu khác) của repo trùng nội dung bản trong Gói mô hình
     mà dịch vụ dùng (như lúc dịch vụ khởi động).
  2. Đọc train / val / test bằng common_05 (đúng hàm dịch vụ dùng) và đọc train.txt giữ thứ tự trong dòng.
  3. Đọc tblDanhGia (id, idThanhVien, idSanPham) từ CSDL H2, xếp theo id.
  4. Kiểm: không có cặp trùng; tập cặp CSDL = train ∪ val ∪ test; mọi người dùng có dòng; trong từng người, các dòng xếp
     theo id chia đúng như tập chia (đầu = train theo thứ tự, kế cuối = val, cuối = test).

Chạy (từ thư mục gốc repo): ai\\.venv\\Scripts\\python.exe tools/doi_chieu/doi_chieu_b_danh_gia.py --label <nhãn>
Kết quả: results/doi_chieu/b_danh_gia_<nhãn>/ (log, ket_qua.json).
"""

import argparse
from collections import defaultdict

import chung as G
import kiem_goi as KG

C, E, HD = G.C, G.E, G.HD


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--emb-dir", default=G.EMB_DIR)
    a = ap.parse_args()
    run_dir, tag, log = G.mo_lan_chay("b_danh_gia", a.label, __file__)

    log("bước 1: dữ liệu repo trùng Gói mô hình")
    KG.kiem(G.ROOT / a.emb_dir, log)

    log("bước 2: train / val / test của dịch vụ")
    train, val, test = C.load_train(), C.load_pos("val"), C.load_pos("test")
    train_dong = {}
    with open(C.TRAIN_TXT, encoding="utf-8") as f:
        for dong in f:
            x = dong.split()
            if len(x) >= 2:
                train_dong[int(x[0])] = [int(v) for v in x[1:]]
    cap_chia = {(u, i) for u, s in train.items() for i in s} | set(val.items()) | set(test.items())
    n_train = sum(len(s) for s in train.values())
    log(f"  {len(train):,} người; train {n_train:,} + val {len(val):,} + test {len(test):,} = "
        f"{n_train + len(val) + len(test):,}; số cặp khác nhau {len(cap_chia):,}")

    log("bước 3: tblDanhGia")
    dg = HD.sql({"dg": "SELECT id, idThanhVien, idSanPham FROM tblDanhGia ORDER BY id"})["dg"]["dong"]
    cap_csdl = {(u, i) for _, u, i in dg}
    theo_nguoi = defaultdict(list)
    for _, u, i in dg:
        theo_nguoi[u].append(i)
    log(f"  {len(dg):,} dòng, {len(cap_csdl):,} cặp khác nhau, {len(theo_nguoi):,} người")

    log("bước 4: so")
    chi_csdl, chi_chia = cap_csdl - cap_chia, cap_chia - cap_csdl
    log(f"  cặp chỉ có trong CSDL: {len(chi_csdl):,} (vd {sorted(chi_csdl)[:5]}); chỉ có trong tập chia: "
        f"{len(chi_chia):,} (vd {sorted(chi_chia)[:5]})")
    def chia_dung(u):
        r = theo_nguoi.get(u, [])
        return len(r) >= 3 and r[:-2] == train_dong.get(u) and r[-2] == val.get(u) and r[-1] == test.get(u)

    sai_thu_tu = [u for u in range(C.N_USERS) if not chia_dung(u)]
    log(f"  người có dòng xếp theo id KHÔNG chia đúng train (thứ tự) / val / test: {len(sai_thu_tu):,} "
        f"(vd {sai_thu_tu[:5]})")
    vd = 409
    log(f"  ví dụ người {vd}: tblDanhGia theo id {theo_nguoi[vd]}; train.txt {train_dong[vd]}, val {val[vd]}, "
        f"test {test[vd]}")

    G.ghi_ket_qua(run_dir, log, {
        "so_dong": len(dg), "so_cap_csdl": len(cap_csdl), "so_cap_chia": len(cap_chia),
        "train_val_test": [n_train, len(val), len(test)], "so_nguoi": len(theo_nguoi),
        "chi_csdl": len(chi_csdl), "chi_chia": len(chi_chia), "sai_thu_tu": sai_thu_tu[:100],
    }, {
        "khong_trung_cap": len(cap_csdl) == len(dg),
        "tap_cap_trung": not chi_csdl and not chi_chia,
        "moi_nguoi_co_dong": set(theo_nguoi) == set(range(C.N_USERS)),
        "chia_dung_thu_tu": not sai_thu_tu,
    })


if __name__ == "__main__":
    main()
