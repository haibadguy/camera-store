"""
doi_chieu_a_san_pham.py -- Đối chiếu (a): /api/items/{id} của Spring (SanPhamController -> SanPhamDAO.layChiTiet, đọc
tblSanPham, tblPhuHopMucDich, tblTuongThich) trùng nội dung FastAPI /items/{id} ở MỌI sản phẩm. Viết 15/12/2026.

Ví dụ: id 13212 (Nikon AF-S DX 35mm f/1.8G). Spring đọc dòng 13212 của tblSanPham và các mục đích của nó trong
tblPhuHopMucDich rồi dựng JSON; FastAPI đọc Bảng thuộc tính và Đồ thị tri thức. Hai JSON phải bằng nhau từng trường.

Các bước:
  1. CSDL: tblSanPham có đủ id 0..N_ITEMS-1 (đếm, nhỏ nhất, lớn nhất).
  2. Đóng gói Spring, bật FastAPI (Gói mô hình v3 seed 1) và Spring (đọc CSDL, chỉ nghe 127.0.0.1).
  3. Với mọi id 0..N_ITEMS-1: gọi hai bên, so mã trạng thái và chuỗi JSON chuẩn (chung.chuan).
  4. Mã là số nhưng không có sản phẩm (-1, N_ITEMS, 99999, 2147483648): so mã trạng thái và nội dung lỗi, phải trùng.
     Mã không phải số (abc): Spring tự từ chối khi đổi kiểu tham số, không đọc CSDL cũng không gọi FastAPI (như vậy từ
     trước khi có CSDL: commit 919c891, ca "/api/items/abc, path, id" của AdvisorControllerTest, nay là
     SanPhamControllerTest). Hợp đồng mục 7 chỉ quy định mã 422 INVALID_PARAM và details.errors[] có loc, msg; chữ của
     loc, msg do bên trả lỗi đặt (Spring: ["path","id"], "Phải là số nguyên."; FastAPI: chữ của Pydantic). Nên ca này
     kiểm theo hợp đồng: cùng mã trạng thái, cùng error.code, cùng message, details.errors[] mỗi phần tử có đúng hai
     khóa loc, msg; ghi lại chữ hai bên. Lần 20261215_lan1 so cả chữ của details nên ca abc ghi LỆCH; giữ log lần đó.

Chạy (từ thư mục gốc repo): ai\\.venv\\Scripts\\python.exe tools/doi_chieu/doi_chieu_a_san_pham.py --label <nhãn>
Kết quả: results/doi_chieu/a_san_pham_<nhãn>/ (log, log FastAPI / Spring, ket_qua.json).
"""

import argparse
import time

import httpx

import chung as G

C, E, CB, CS, HD = G.C, G.E, G.CB, G.CS, G.HD
MA_SAI = ["-1", str(C.N_ITEMS), "99999", "2147483648"]
MA_KHONG_PHAI_SO = ["abc"]


def doc(r):
    """Thân phản hồi dạng JSON; không phải JSON thì ghi lại chữ (để so vẫn chạy và log thấy được)."""
    try:
        return r.json()
    except ValueError:
        return {"khong_phai_json": r.text[:300]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--emb-dir", default=G.EMB_DIR)
    ap.add_argument("--fastapi-port", type=int, default=8071)
    ap.add_argument("--spring-port", type=int, default=8097)
    a = ap.parse_args()
    run_dir, tag, log = G.mo_lan_chay("a_san_pham", a.label, __file__)

    log("bước 1: tblSanPham có đủ mã sản phẩm")
    n, lo, hi = HD.sql({"sp": 'SELECT COUNT(*) AS "soDong", MIN(id) AS "idNhoNhat", MAX(id) AS "idLonNhat" '
                              "FROM tblSanPham"})["sp"]["dong"][0]
    du_ma = (n, lo, hi) == (C.N_ITEMS, 0, C.N_ITEMS - 1)
    log(f"  {n:,} dòng, id {lo}..{hi}; dịch vụ có {C.N_ITEMS:,} sản phẩm -> {'đủ' if du_ma else 'THIẾU / THỪA'}")
    if not du_ma:
        G.ghi_ket_qua(run_dir, log, {"so_dong": n}, {"du_ma": False})

    log("bước 2: bật dịch vụ")
    CB.build(log)
    fp, fbase, h = CS.start_server(a.emb_dir, a.fastapi_port, run_dir / f"serve_{tag}.log", log)
    sp = sf = None
    kq = {"health": h, "so_san_pham": n, "lech": [], "ma_sai": []}
    try:
        sp, sf, sbase = CB.start_spring(a.spring_port, fbase, run_dir / f"spring_{tag}.log", log,
                                        jvm_args=G.SPRING_JVM, extra_args=G.SPRING_EXTRA)
        with httpx.Client(base_url=sbase, timeout=30) as s, httpx.Client(base_url=fbase, timeout=30) as f:
            log(f"bước 3: so /api/items/{{id}} với FastAPI /items/{{id}}, id 0..{n - 1}")
            t0 = time.perf_counter()
            trung, loai = 0, {}
            for i in range(n):
                rs, rf = s.get(f"/api/items/{i}"), f.get(f"/items/{i}")
                js, jf = doc(rs), doc(rf)
                if rs.status_code == rf.status_code == 200 and G.chuan(js) == G.chuan(jf):
                    trung += 1
                    loai[jf["type"]] = loai.get(jf["type"], 0) + 1
                else:
                    kq["lech"].append({"id": i, "spring": rs.status_code, "fastapi": rf.status_code,
                                       "khoa_lech": G.khoa_lech(js, jf)})
                    if len(kq["lech"]) <= 20:
                        log(f"  LỆCH id {i}: {kq['lech'][-1]}")
                if (i + 1) % 5000 == 0:
                    log(f"  {i + 1:,}/{n:,}: trùng {trung:,} ({time.perf_counter() - t0:.0f}s)")
            kq["trung"], kq["theo_loai"] = trung, loai
            log(f"  trùng {trung:,}/{n:,} sản phẩm (theo loại: {loai}), lệch {len(kq['lech']):,}; "
                f"{time.perf_counter() - t0:.0f}s")

            log(f"bước 4: mã không hợp lệ {MA_SAI}")
            for x in MA_SAI:
                rs, rf = s.get(f"/api/items/{x}"), f.get(f"/items/{x}")
                hang = {"ma": x, "spring": rs.status_code, "fastapi": rf.status_code,
                        "spring_json": doc(rs), "fastapi_json": doc(rf)}
                hang["trung"] = rs.status_code == rf.status_code and G.chuan(hang["spring_json"]) == G.chuan(
                    hang["fastapi_json"])
                kq["ma_sai"].append(hang)
                log(f"  {'TRÙNG' if hang['trung'] else 'LỆCH'} {x}: Spring {rs.status_code} "
                    f"{G.chuan(hang['spring_json'])} | FastAPI {rf.status_code} {G.chuan(hang['fastapi_json'])}")

            log(f"bước 4b: mã không phải số {MA_KHONG_PHAI_SO}: kiểm theo hợp đồng mục 7 (chữ của details ghi lại)")
            kq["khong_phai_so"] = []
            for x in MA_KHONG_PHAI_SO:
                rs, rf = s.get(f"/api/items/{x}"), f.get(f"/items/{x}")
                js, jf = doc(rs), doc(rf)

                def dung_dang(j):
                    e = j.get("error", {})
                    loi = e.get("details", {}).get("errors")
                    return isinstance(loi, list) and len(loi) > 0 and all(set(t) == {"loc", "msg"} for t in loi)

                hang = {"ma": x, "spring": rs.status_code, "fastapi": rf.status_code, "spring_json": js,
                        "fastapi_json": jf}
                hang["dat"] = (rs.status_code == rf.status_code == 422 and dung_dang(js) and dung_dang(jf)
                               and js["error"]["code"] == jf["error"]["code"] == "INVALID_PARAM"
                               and js["error"]["message"] == jf["error"]["message"])
                kq["khong_phai_so"].append(hang)
                log(f"  {'ĐẠT' if hang['dat'] else 'KHÔNG ĐẠT'} {x}: Spring {rs.status_code} {G.chuan(js)} | FastAPI "
                    f"{rf.status_code} {G.chuan(jf)}")
    finally:
        G.tat(fp)
        if sp is not None:
            G.tat(sp)
            sf.close()
        log(f"đã tắt FastAPI và Spring; RAM trống {HD.CD.free_gb():.2f} GB")

    G.ghi_ket_qua(run_dir, log, kq, {
        "du_ma": True,
        "moi_san_pham_trung": kq["trung"] == n and not kq["lech"],
        "ma_khong_co_san_pham_trung": all(r["trung"] for r in kq["ma_sai"]),
        "ma_khong_phai_so_dung_hop_dong": all(r["dat"] for r in kq["khong_phai_so"]),
    })


if __name__ == "__main__":
    main()
