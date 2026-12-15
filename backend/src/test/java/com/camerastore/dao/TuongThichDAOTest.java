package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.camerastore.model.TuongThich;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

/** Kiểm thử đơn vị TuongThichDAO.kiemTra (use case Kiểm tra ống kính lắp được). Chỉ đọc: không cần rollback. */
class TuongThichDAOTest extends KiemThuDAO {
    @Autowired
    TuongThichDAO tuongThichDAO;

    /** Ô của cặp (thân, ống) trong tblTuongThich.csv; không có thì null. */
    private Map<String, String> o(int than, int ong) {
        List<Map<String, String>> ds = csv().loc("tblTuongThich",
                m -> m.get("idThanMay").equals(String.valueOf(than)) && m.get("idOngKinh").equals(String.valueOf(ong)));
        assertTrue(ds.size() <= 1);
        return ds.isEmpty() ? null : ds.get(0);
    }

    private void kiemO(Map<String, String> o, TuongThich tt) {
        assertNotNull(tt);
        assertEquals(Integer.parseInt(o.get("id")), tt.getId());
        assertEquals(o.get("muc"), tt.getMuc());
        assertEquals(o.get("maLuat"), tt.getMaLuat());
        kiemSanPham(csv().mot("tblSanPham", DuLieuCsv.cot("id", o.get("idThanMay"))), tt.getThanMay());
        kiemSanPham(csv().mot("tblSanPham", DuLieuCsv.cot("id", o.get("idOngKinh"))), tt.getOngKinh());
    }

    @Test
    void kiemTra_testChuan1() {
        // MD2: Nikon D3100 (9022) + Nikon AF-S DX 35mm f/1.8G (13212)
        Map<String, String> o = o(9022, 13212);
        assertNotNull(o);
        kiemO(o, tuongThichDAO.kiemTra(9022, 13212));
    }

    @Test
    void kiemTra_testChuan2() {
        // MD2: Nikon D3100 (9022) + 13448 (ống Canon EF trong kịch bản demo)
        Map<String, String> o = o(9022, 13448);
        assertNotNull(o);
        kiemO(o, tuongThichDAO.kiemTra(9022, 13448));
    }

    @Test
    void kiemTra_testChuan3() {
        // đủ 5 mức tương thích: ô đầu tiên (theo id) của mỗi mức; có ô không có luật (maLuat trống trong CSV -> null)
        Map<String, Map<String, String>> dauTien = new LinkedHashMap<>();
        csv().loc("tblTuongThich", m -> {
            dauTien.putIfAbsent(m.get("muc"), m);
            return false;
        });
        assertEquals(5, dauTien.size());
        boolean coLuatTrong = false;
        for (Map<String, String> o : dauTien.values()) {
            kiemO(o, tuongThichDAO.kiemTra(Integer.parseInt(o.get("idThanMay")), Integer.parseInt(o.get("idOngKinh"))));
            coLuatTrong |= o.get("maLuat") == null;
        }
        assertTrue(coLuatTrong);
    }

    @Test
    void kiemTra_testNgoaile1() {
        // MD2: ống 118 "không chắc" ngàm nên không có trong ma trận: không có ô, trả null
        assertEquals("true", csv().mot("tblSanPham", DuLieuCsv.cot("id", 118)).get("ngamKhongChac"));
        assertNull(o(9022, 118));
        assertNull(tuongThichDAO.kiemTra(9022, 118));
    }

    @Test
    void kiemTra_testNgoaile2() {
        // đảo thân và ống: (13212, 9022) không phải ô của ma trận
        assertNull(o(13212, 9022));
        assertNull(tuongThichDAO.kiemTra(13212, 9022));
    }

    @Test
    void kiemTra_testNgoaile3() {
        // mã không có trong tblSanPham (thân, ống, cả hai)
        int khongCo = csv().loc("tblSanPham", m -> true).size();
        assertNull(tuongThichDAO.kiemTra(khongCo, 13212));
        assertNull(tuongThichDAO.kiemTra(9022, khongCo));
        assertNull(tuongThichDAO.kiemTra(-1, -1));
    }

    @Test
    void kiemTra_testNgoaile4() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        loiCsdl(() -> new TuongThichDAO(DAOThuNghiem.csdlHong()).kiemTra(9022, 13212));
    }
}
