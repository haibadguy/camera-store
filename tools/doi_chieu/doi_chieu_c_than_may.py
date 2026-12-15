"""
doi_chieu_c_than_may.py -- Đối chiếu (c): với MỌI người dùng, thân máy suy từ tblDanhGia trùng FastAPI
/users/{id}/bodies. Viết 15/12/2026.

"Suy từ tblDanhGia": thân máy của người u là các sản phẩm loai = 'than' trong các dòng tblDanhGia của u (QĐ 4-9: xét mọi
thân người dùng đã có). Từ CSDL dựng lại TOÀN BỘ phản hồi /users/{id}/bodies rồi so chuỗi JSON chuẩn, không chỉ so tập thân:
  - n_history_items: số dòng tblDanhGia của u (exclude=train_val: bỏ hai dòng cuối theo id, tức val và test);
  - bodies: mỗi thân một object, xếp theo mã: asin, title (ten), mount (ngam), khung (khoCamBien), may_phim (laMayPhim)
    đọc từ tblSanPham; in_matrix = thân có dòng trong tblTuongThich; n_lenses_m1 = số ô compatible_with hoặc crops_sensor
    của thân; source = train / val / test theo vị trí dòng (xếp theo id trong từng người: cuối = test, kế cuối = val);
  - n_lenses_blocked: số ống trong bảng tương thích mà MỌI thân của u đều không lắp trực tiếp (không compatible_with,
    crops_sensor) và không unknown; u có thân không có trong bảng thì 0 (QĐ 4-9, như eval_05.certain_violation_mask).
Ví dụ: người 47 có 10 dòng tblDanhGia, trong đó 12369 (Nikon D4S, dòng train) và 14934 (Nikon D500, dòng kế cuối = val)
là thân; cả hai có 219 ô lắp trực tiếp; 814 ống không lắp trực tiếp với cả hai thân -> n_lenses_blocked 814.

Hai chế độ exclude của dịch vụ đều so: all_history (mặc định, giao diện dùng) và train_val (lịch sử = train).

Chạy (từ thư mục gốc repo): ai\\.venv\\Scripts\\python.exe tools/doi_chieu/doi_chieu_c_than_may.py --label <nhãn>
Kết quả: results/doi_chieu/c_than_may_<nhãn>/ (log, log FastAPI, ket_qua.json).
"""

import argparse
import time
from collections import Counter, defaultdict

import httpx
import numpy as np

import chung as G

C, E, CS, HD = G.C, G.E, G.CS, G.HD
MUC_M1 = ("compatible_with", "crops_sensor")
MUC_KHONG_CHAN = MUC_M1 + ("unknown",)
CHE_DO = ("all_history", "train_val")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--emb-dir", default=G.EMB_DIR)
    ap.add_argument("--fastapi-port", type=int, default=8072)
    a = ap.parse_args()
    run_dir, tag, log = G.mo_lan_chay("c_than_may", a.label, __file__)

    log("bước 1: đọc CSDL")
    d = HD.sql({
        "dg": "SELECT idThanhVien, idSanPham FROM tblDanhGia ORDER BY id",
        "than": 'SELECT id AS "id", asin AS "asin", ten AS "ten", ngam AS "ngam", khoCamBien AS "khoCamBien", '
                'laMayPhim AS "laMayPhim" FROM tblSanPham WHERE loai = \'than\' ORDER BY id',
        "tt": 'SELECT idThanMay AS "idThanMay", idOngKinh AS "idOngKinh", muc FROM tblTuongThich',
    })
    theo_nguoi = defaultdict(list)
    for u, i in d["dg"]["dong"]:
        theo_nguoi[u].append(i)
    than = {r["id"]: r for r in HD.ban_ghi(d["than"])}
    ong = sorted({l for _, l, _ in d["tt"]["dong"]})
    cot = {l: j for j, l in enumerate(ong)}
    khong_chan = {}                       # thân -> mảng bool theo ống: ô M1 hoặc unknown
    m1 = Counter()
    for b, l, muc in d["tt"]["dong"]:
        khong_chan.setdefault(b, np.zeros(len(ong), bool))
        if muc in MUC_KHONG_CHAN:
            khong_chan[b][cot[l]] = True
        if muc in MUC_M1:
            m1[b] += 1
    log(f"  tblDanhGia {len(d['dg']['dong']):,} dòng, {len(theo_nguoi):,} người; {len(than):,} sản phẩm loai = 'than'; "
        f"tblTuongThich {len(d['tt']['dong']):,} ô, {len(khong_chan):,} thân x {len(ong):,} ống")
    vi_du_than = next(iter(than.values()))
    log(f"  cột đọc được của tblSanPham: {list(vi_du_than)}")

    def mong_doi(u, che_do):
        r = theo_nguoi[u]
        nguon = {i: "train" for i in r[:-2]}
        nguon[r[-2]], nguon[r[-1]] = "val", "test"
        so_huu = r if che_do == "all_history" else r[:-2]
        bs = sorted(i for i in set(so_huu) if i in than)
        if bs and all(b in khong_chan for b in bs):
            ok = np.zeros(len(ong), bool)
            for b in bs:
                ok |= khong_chan[b]
            chan = int((~ok).sum())
        else:
            chan = 0
        return {"user_id": u, "exclude": che_do, "n_history_items": len(so_huu), "n_bodies": len(bs),
                "bodies": [{"item_id": b, "asin": than[b]["asin"], "title": than[b]["ten"], "mount": than[b]["ngam"],
                            "khung": than[b]["khoCamBien"], "may_phim": than[b]["laMayPhim"],
                            "in_matrix": b in khong_chan, "n_lenses_m1": m1.get(b, 0), "source": nguon[b]}
                           for b in bs],
                "n_lenses_blocked": chan}

    log("bước 2: bật FastAPI")
    fp, fbase, h = CS.start_server(a.emb_dir, a.fastapi_port, run_dir / f"serve_{tag}.log", log)
    kq = {"health": h, "che_do": {}}
    try:
        with httpx.Client(base_url=fbase, timeout=30) as f:
            for che_do in CHE_DO:
                log(f"bước 3: so /users/{{id}}/bodies?exclude={che_do} với bản dựng từ CSDL, {C.N_USERS:,} người")
                t0 = time.perf_counter()
                trung, lech, co_than, chan = 0, [], 0, 0
                for u in range(C.N_USERS):
                    r = f.get(f"/users/{u}/bodies", params={"exclude": che_do})
                    md = mong_doi(u, che_do)
                    if r.status_code == 200 and G.chuan(r.json()) == G.chuan(md):
                        trung += 1
                        co_than += md["n_bodies"] > 0
                        chan += md["n_lenses_blocked"] > 0
                    else:
                        lech.append({"u": u, "status": r.status_code, "khoa_lech": G.khoa_lech(r.json(), md)})
                        if len(lech) <= 20:
                            log(f"  LỆCH người {u}: {lech[-1]}")
                    if (u + 1) % 10000 == 0:
                        log(f"  {u + 1:,}/{C.N_USERS:,}: trùng {trung:,} ({time.perf_counter() - t0:.0f}s)")
                kq["che_do"][che_do] = {"trung": trung, "lech": len(lech), "vi_du_lech": lech[:100],
                                        "so_nguoi_co_than": co_than, "so_nguoi_bi_an_ong": chan}
                log(f"  exclude={che_do}: trùng {trung:,}/{C.N_USERS:,} người, lệch {len(lech):,}; người có thân "
                    f"{co_than:,}, người bị ẩn ít nhất một ống {chan:,}; {time.perf_counter() - t0:.0f}s")
            for u in (409, 47, 1476):
                md = mong_doi(u, "all_history")
                log(f"  ví dụ người {u}: tblDanhGia {theo_nguoi[u]} -> thân {[b['item_id'] for b in md['bodies']]} "
                    f"(nguồn {[b['source'] for b in md['bodies']]}, trong bảng {[b['in_matrix'] for b in md['bodies']]}), "
                    f"số ống bị ẩn {md['n_lenses_blocked']}")
    finally:
        G.tat(fp)
        log(f"đã tắt FastAPI; RAM trống {HD.CD.free_gb():.2f} GB")

    G.ghi_ket_qua(run_dir, log, kq, {f"moi_nguoi_trung_{c}": kq["che_do"][c]["trung"] == C.N_USERS for c in CHE_DO})


if __name__ == "__main__":
    main()
