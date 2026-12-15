package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.camerastore.model.ThanhVien;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

/** Kiểm thử đơn vị ThanhVienDAO.kiemTraDangNhap (use case Đăng nhập). Chỉ đọc tblThanhVien: không cần rollback. */
class ThanhVienDAOTest extends KiemThuDAO {
    /**
     * Mật khẩu demo chung của mọi tài khoản (nhóm chốt 15/12/2026); cột matKhau chỉ lưu chuỗi BCrypt của nó, sinh bằng
     * tools/bam_mat_khau. Đây là dữ liệu vào của ca test; ca chuẩn kiểm trước rằng nó khớp chuỗi băm trong CSV.
     */
    static final String MAT_KHAU_DEMO = "camera2026";

    @Autowired
    ThanhVienDAO thanhVienDAO;

    private ThanhVien tv(String tenDangNhap, String matKhau) {
        ThanhVien tv = new ThanhVien();
        tv.setId(-1);       // giá trị gác: ca sai không được đổi id
        tv.setTenDangNhap(tenDangNhap);
        tv.setMatKhau(matKhau);
        return tv;
    }

    @Test
    void kiemTraDangNhap_testChuan1() {
        // tv409: thành viên dùng trong kịch bản demo MD1
        Map<String, String> dong = csv().mot("tblThanhVien", DuLieuCsv.cot("tenDangNhap", "tv409"));
        assertTrue(new BCryptPasswordEncoder().matches(MAT_KHAU_DEMO, dong.get("matKhau")));
        ThanhVien tv = tv("tv409", MAT_KHAU_DEMO);
        assertTrue(thanhVienDAO.kiemTraDangNhap(tv));
        assertEquals(Integer.parseInt(dong.get("id")), tv.getId());
        assertEquals("tv409", tv.getTenDangNhap());
    }

    @Test
    void kiemTraDangNhap_testChuan2() {
        // thành viên đầu bảng và cuối bảng (biên của mã thành viên)
        var ds = csv().loc("tblThanhVien", m -> true);
        for (Map<String, String> dong : List.of(ds.get(0), ds.get(ds.size() - 1))) {
            ThanhVien tv = tv(dong.get("tenDangNhap"), MAT_KHAU_DEMO);
            assertTrue(thanhVienDAO.kiemTraDangNhap(tv), dong.get("tenDangNhap"));
            assertEquals(Integer.parseInt(dong.get("id")), tv.getId());
        }
    }

    @Test
    void kiemTraDangNhap_testNgoaile1() {
        // đúng tên đăng nhập, sai mật khẩu
        ThanhVien tv = tv("tv409", "matkhausai");
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv));
        assertEquals(-1, tv.getId());
    }

    @Test
    void kiemTraDangNhap_testNgoaile2() {
        // tên đăng nhập không có trong tblThanhVien
        String ten = "tv99999999";
        assertTrue(csv().loc("tblThanhVien", DuLieuCsv.cot("tenDangNhap", ten)).isEmpty());
        ThanhVien tv = tv(ten, MAT_KHAU_DEMO);
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv));
        assertEquals(-1, tv.getId());
    }

    @Test
    void kiemTraDangNhap_testNgoaile3() {
        // tên đăng nhập phân biệt hoa thường: "TV409" không phải "tv409"
        assertTrue(csv().loc("tblThanhVien", DuLieuCsv.cot("tenDangNhap", "TV409")).isEmpty());
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv("TV409", MAT_KHAU_DEMO)));
    }

    @Test
    void kiemTraDangNhap_testNgoaile4() {
        // thiếu tên, thiếu mật khẩu, mật khẩu rỗng, không có thành viên
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv(null, MAT_KHAU_DEMO)));
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv("tv409", null)));
        assertFalse(thanhVienDAO.kiemTraDangNhap(tv("tv409", "")));
        assertFalse(thanhVienDAO.kiemTraDangNhap(null));
    }

    @Test
    void kiemTraDangNhap_testNgoaile5() {
        // CSDL không mở được: lỗi 500 DATABASE_ERROR, không lộ câu SQL
        ThanhVienDAO dao = new ThanhVienDAO(DAOThuNghiem.csdlHong());
        loiCsdl(() -> dao.kiemTraDangNhap(tv("tv409", MAT_KHAU_DEMO)));
    }
}
