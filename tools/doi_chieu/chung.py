"""
chung.py -- Phần dùng chung của ba script đối chiếu CSDL với Recommendation Service (quyết định điều phối 15/12, mục 4.5):
  (a) doi_chieu_a_san_pham.py: /api/items/{id} (Spring đọc CSDL) trùng FastAPI /items/{id} ở mọi sản phẩm;
  (b) doi_chieu_b_danh_gia.py: tập cặp (người, sản phẩm) của tblDanhGia trùng train ∪ val ∪ test;
  (c) doi_chieu_c_than_may.py: thân máy suy từ tblDanhGia trùng /users/{id}/bodies ở mọi người.
Viết 15/12/2026.

Đọc CSDL H2 bằng tools/kiem_thu/InDuLieuCsdl.java (chỉ chạy SELECT, kết nối chỉ đọc), như kiểm thử hộp đen. Không sửa gì
của Recommendation Service: chỉ nạp các hàm có sẵn (bật dịch vụ, bật Spring, đọc train / val / test).

So "trùng nội dung" chặt hơn check_backend: hai phản hồi được đọc thành object rồi in lại thành chuỗi JSON chuẩn (khóa xếp
theo tên); hai chuỗi phải bằng nhau. Như vậy thứ tự khóa không tính, nhưng true khác 1, 35 khác 35.0, null khác "".
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "kiem_thu"))
sys.path.insert(0, str(ROOT / "ai" / "service"))
import hop_den as HD  # noqa: E402  (bien_dich_in_du_lieu, sql, ban_ghi; CB, CS, C, E)

CB, CS, C, E = HD.CB, HD.CS, HD.C, HD.E
EMB_DIR = "results/service/emb_v3_s1_goi"     # Gói mô hình v3 seed 1, như demo
SPRING_JVM = HD.SPRING_JVM
SPRING_EXTRA = HD.SPRING_EXTRA
BANG = ("tblThanhVien", "tblSanPham", "tblMucDichChup", "tblPhuHopMucDich", "tblDanhGia", "tblTuongThich")


def chuan(j):
    """Chuỗi JSON chuẩn của một object để so: khóa xếp theo tên, giữ kiểu (true khác 1, 35 khác 35.0)."""
    return json.dumps(j, ensure_ascii=False, sort_keys=True)


def khoa_lech(a, b):
    """Các khóa ở mức ngoài cùng có giá trị khác nhau (để ghi log khi lệch)."""
    if not (isinstance(a, dict) and isinstance(b, dict)):
        return ["(không phải object)"]
    return sorted(k for k in set(a) | set(b) if chuan(a.get(k, "<thiếu>")) != chuan(b.get(k, "<thiếu>")))


def mo_lan_chay(ten, label, script):
    """Tạo thư mục kết quả mới results/doi_chieu/<ten>_<label>/ (không ghi đè), mở log, biên dịch InDuLieuCsdl, ghi đầu
    log (commit, sha256 script, số dòng 6 bảng). Trả về (run_dir, tag, log)."""
    run_dir = ROOT / "results" / "doi_chieu" / f"{ten}_{label}"
    run_dir.mkdir(parents=True, exist_ok=False)
    tag = E.now_tag()
    log = E.Log(run_dir / f"{ten}_{tag}.log")
    log(f"{Path(script).name} | git {E.git_state()} | script sha256 {E.sha256(script)} | chung.py sha256 "
        f"{E.sha256(__file__)} | CSDL {HD.TEP_H2}")
    HD.bien_dich_in_du_lieu(run_dir / "lop_java")
    d = HD.sql({b: f'SELECT COUNT(*) AS "soDong" FROM {b}' for b in BANG})
    log(f"số dòng 6 bảng: {({b: d[b]['dong'][0][0] for b in BANG})}")
    return run_dir, tag, log


def ghi_ket_qua(run_dir, log, kq, kiem):
    """Ghi ket_qua.json, dòng KẾT QUẢ, đóng log, thoát mã 0 nếu mọi phép kiểm đạt."""
    kq["kiem"] = kiem
    kq["git_cuoi"] = E.git_state()
    (run_dir / "ket_qua.json").write_text(json.dumps(kq, indent=2, ensure_ascii=False), encoding="utf-8")
    dat = all(kiem.values())
    log(f"KẾT QUẢ: {kiem} -> {'ĐẠT' if dat else 'KHÔNG ĐẠT'}; {run_dir / 'ket_qua.json'}")
    log.close()
    sys.exit(0 if dat else 1)


def tat(p):
    """Tắt cả cây tiến trình do script bật."""
    for x in reversed(CS.tree(p)):
        x.kill()
    p.wait(30)
