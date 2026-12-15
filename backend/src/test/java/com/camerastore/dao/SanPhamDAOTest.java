package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.camerastore.model.SanPham;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

/**
 * Kiểm thử đơn vị SanPhamDAO: timKiem (use case Tìm kiếm sản phẩm, chọn thân máy, chọn ống kính), layChiTiet (Xem chi
 * tiết sản phẩm), demSanPham. Chỉ đọc tblSanPham, tblPhuHopMucDich, tblMucDichChup, tblTuongThich: không cần rollback.
 */
class SanPhamDAOTest extends KiemThuDAO {
    @Autowired
    SanPhamDAO sanPhamDAO;

    /** Kết quả mong đợi của timKiem tính từ CSV: dòng có tên chứa mọi từ (không phân biệt hoa thường), sắp theo id. */
    private List<Map<String, String>> mongDoi(String tuKhoa, String loai) {
        String[] tu = tuKhoa.toLowerCase(Locale.ROOT).trim().split("\\s+");
        Predicate<Map<String, String>> dk = m -> {
            String ten = m.get("ten").toLowerCase(Locale.ROOT);
            for (String t : tu) {
                if (!ten.contains(t)) {
                    return false;
                }
            }
            return loai == null || loai.equals(m.get("loai"));
        };
        List<Map<String, String>> ds = csv().loc("tblSanPham", dk);
        ds.sort((a, b) -> Integer.compare(Integer.parseInt(a.get("id")), Integer.parseInt(b.get("id"))));
        return ds.subList(0, Math.min(ds.size(), SanPhamDAO.SO_KET_QUA_TOI_DA));
    }

    private void kiemDanhSach(List<Map<String, String>> mong, List<SanPham> thuc) {
        assertEquals(mong.stream().map(m -> Integer.parseInt(m.get("id"))).toList(),
                thuc.stream().map(SanPham::getId).toList());
        for (int i = 0; i < mong.size(); i++) {
            kiemSanPham(mong.get(i), thuc.get(i));
        }
    }

    // ---- timKiem ----------------------------------------------------------------------------------------------------

    @Test
    void timKiem_testChuan1() {
        // một từ, lọc thân máy: "d3100" (bước chọn thân máy của MD2)
        List<Map<String, String>> mong = mongDoi("d3100", "than");
        assertTrue(mong.size() > 1);
        kiemDanhSach(mong, sanPhamDAO.timKiem("d3100", "than"));
    }

    @Test
    void timKiem_testChuan2() {
        // nhiều từ, khác hoa thường, thừa khoảng trắng, lọc ống kính: tên phải chứa đủ cả ba từ
        List<Map<String, String>> mong = mongDoi("nikon 35mm 1.8g", "ong");
        assertTrue(mong.size() > 1);
        kiemDanhSach(mong, sanPhamDAO.timKiem("  NIKON   35mm 1.8G ", "ong"));
    }

    @Test
    void timKiem_testChuan3() {
        // không từ khóa, không lọc loại: SO_KET_QUA_TOI_DA sản phẩm đầu tiên theo id
        List<Map<String, String>> mong = mongDoi("", null);
        assertEquals(SanPhamDAO.SO_KET_QUA_TOI_DA, mong.size());
        kiemDanhSach(mong, sanPhamDAO.timKiem(null, null));
        kiemDanhSach(mong, sanPhamDAO.timKiem("   ", ""));
    }

    @Test
    void timKiem_testChuan4() {
        // từ khóa có ký tự đặc biệt của LIKE: "100%" phải tìm đúng chuỗi "100%", không coi % là ký tự đại diện
        List<Map<String, String>> mong = mongDoi("100%", null);
        assertTrue(mong.size() > 0);
        assertTrue(mong.size() < mongDoi("100", null).size());
        kiemDanhSach(mong, sanPhamDAO.timKiem("100%", null));
    }

    @Test
    void timKiem_testNgoaile1() {
        // không sản phẩm nào chứa từ khóa: danh sách rỗng
        assertTrue(mongDoi("khongcosanphamnay", null).isEmpty());
        assertEquals(List.of(), sanPhamDAO.timKiem("khongcosanphamnay", null));
    }

    @Test
    void timKiem_testNgoaile2() {
        // từ khóa có sản phẩm nhưng không có sản phẩm nào thuộc loại lọc ("d3100" không có sản phẩm loại khac), và loại
        // không có trong bảng
        assertTrue(mongDoi("d3100", null).size() > 0);
        assertTrue(mongDoi("d3100", "khac").isEmpty());
        assertEquals(List.of(), sanPhamDAO.timKiem("d3100", "khac"));
        assertEquals(List.of(), sanPhamDAO.timKiem("d3100", "may_anh"));
    }

    @Test
    void timKiem_testNgoaile3() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        loiCsdl(() -> new SanPhamDAO(DAOThuNghiem.csdlHong()).timKiem("d3100", "than"));
    }

    // ---- layChiTiet -------------------------------------------------------------------------------------------------

    @Test
    void layChiTiet_testChuan1() {
        // thân máy 9022 (Nikon D3100 trong MD1, MD2): ThanMay, có số ống lắp được
        Map<String, String> dong = csv().mot("tblSanPham", DuLieuCsv.cot("id", 9022));
        assertEquals("than", dong.get("loai"));
        kiemSanPham(dong, sanPhamDAO.layChiTiet(9022));
    }

    @Test
    void layChiTiet_testChuan2() {
        // ống kính 13212 (Nikon AF-S DX 35mm f/1.8G trong MD2): OngKinh, có tiêu cự, khẩu độ; không có dòng nào trong
        // tblPhuHopMucDich nên danh sách mục đích chụp rỗng
        Map<String, String> dong = csv().mot("tblSanPham", DuLieuCsv.cot("id", 13212));
        assertEquals("ong", dong.get("loai"));
        assertTrue(csv().loc("tblPhuHopMucDich", DuLieuCsv.cot("idOngKinh", 13212)).isEmpty());
        kiemSanPham(dong, sanPhamDAO.layChiTiet(13212));
    }

    @Test
    void layChiTiet_testChuan3() {
        // ống kính có hai mục đích chụp: ống đầu tiên (theo tblPhuHopMucDich.id) có hai dòng trong tblPhuHopMucDich
        Map<String, Integer> dem = new LinkedHashMap<>();
        csv().loc("tblPhuHopMucDich", m -> {
            dem.merge(m.get("idOngKinh"), 1, Integer::sum);
            return false;
        });
        String id = dem.entrySet().stream().filter(e -> e.getValue() == 2).findFirst().orElseThrow().getKey();
        kiemSanPham(csv().mot("tblSanPham", DuLieuCsv.cot("id", id)), sanPhamDAO.layChiTiet(Integer.parseInt(id)));
    }

    @Test
    void layChiTiet_testChuan4() {
        // sản phẩm đầu bảng (id 0, phụ kiện, các cột ngàm để trống) và ống "không chắc" ngàm 118 (MD2)
        for (int id : new int[] {0, 118}) {
            kiemSanPham(csv().mot("tblSanPham", DuLieuCsv.cot("id", id)), sanPhamDAO.layChiTiet(id));
        }
        assertEquals("true", csv().mot("tblSanPham", DuLieuCsv.cot("id", 118)).get("ngamKhongChac"));
    }

    @Test
    void layChiTiet_testNgoaile1() {
        // mã ngay sau mã cuối (= số sản phẩm) và mã âm: không có, trả null
        int soSanPham = csv().loc("tblSanPham", m -> true).size();
        assertTrue(csv().loc("tblSanPham", DuLieuCsv.cot("id", soSanPham)).isEmpty());
        assertNull(sanPhamDAO.layChiTiet(soSanPham));
        assertNull(sanPhamDAO.layChiTiet(-1));
    }

    @Test
    void layChiTiet_testNgoaile2() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        loiCsdl(() -> new SanPhamDAO(DAOThuNghiem.csdlHong()).layChiTiet(9022));
    }

    // ---- demSanPham -------------------------------------------------------------------------------------------------

    @Test
    void demSanPham_testChuan1() {
        // số sản phẩm bằng số dòng tblSanPham.csv
        assertEquals(csv().loc("tblSanPham", m -> true).size(), sanPhamDAO.demSanPham());
    }

    @Test
    void demSanPham_testNgoaile1() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        loiCsdl(() -> new SanPhamDAO(DAOThuNghiem.csdlHong()).demSanPham());
    }
}
