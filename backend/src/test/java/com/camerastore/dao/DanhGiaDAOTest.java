package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.camerastore.model.DanhGia;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

/** Kiểm thử đơn vị DanhGiaDAO.layDanhGiaCuaThanhVien (use case Xem lịch sử đánh giá). Chỉ đọc: không cần rollback. */
class DanhGiaDAOTest extends KiemThuDAO {
    @Autowired
    DanhGiaDAO danhGiaDAO;

    private void kiem(int idThanhVien) {
        DuLieuCsv csv = csv();
        List<Map<String, String>> mong = csv.loc("tblDanhGia", DuLieuCsv.cot("idThanhVien", idThanhVien));
        mong.sort((a, b) -> Integer.compare(Integer.parseInt(a.get("id")), Integer.parseInt(b.get("id"))));
        assertTrue(mong.size() > 0);
        String ten = csv.mot("tblThanhVien", DuLieuCsv.cot("id", idThanhVien)).get("tenDangNhap");

        List<DanhGia> ds = danhGiaDAO.layDanhGiaCuaThanhVien(idThanhVien);
        assertEquals(mong.size(), ds.size());
        for (int i = 0; i < ds.size(); i++) {
            Map<String, String> m = mong.get(i);
            DanhGia dg = ds.get(i);
            assertEquals(Integer.parseInt(m.get("id")), dg.getId());
            assertEquals(Integer.parseInt(m.get("soSao")), dg.getSoSao());
            assertEquals(DuLieuCsv.thoiDiem(m.get("thoiDiem")), dg.getThoiDiem());
            assertEquals(idThanhVien, dg.getThanhVien().getId());
            assertEquals(ten, dg.getThanhVien().getTenDangNhap());
            assertSame(ds.get(0).getThanhVien(), dg.getThanhVien());     // một đối tượng ThanhVien cho cả danh sách
            kiemSanPham(csv.mot("tblSanPham", DuLieuCsv.cot("id", m.get("idSanPham"))), dg.getSanPham());
        }
    }

    @Test
    void layDanhGiaCuaThanhVien_testChuan1() {
        // tv409 (MD1, MD3): có thân máy, ống kính và phụ kiện trong lịch sử
        kiem(409);
    }

    @Test
    void layDanhGiaCuaThanhVien_testChuan2() {
        // tv47 (MD3) và thành viên đầu bảng (id 0)
        kiem(47);
        kiem(0);
    }

    @Test
    void layDanhGiaCuaThanhVien_testNgoaile1() {
        // mã thành viên không có trong tblThanhVien: danh sách rỗng
        int khongCo = csv().loc("tblThanhVien", m -> true).size();
        assertTrue(csv().loc("tblThanhVien", DuLieuCsv.cot("id", khongCo)).isEmpty());
        assertEquals(List.of(), danhGiaDAO.layDanhGiaCuaThanhVien(khongCo));
        assertEquals(List.of(), danhGiaDAO.layDanhGiaCuaThanhVien(-1));
    }

    @Test
    void layDanhGiaCuaThanhVien_testNgoaile2() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        loiCsdl(() -> new DanhGiaDAO(DAOThuNghiem.csdlHong()).layDanhGiaCuaThanhVien(409));
    }
}
