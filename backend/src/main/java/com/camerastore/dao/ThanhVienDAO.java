package com.camerastore.dao;

import com.camerastore.model.ThanhVien;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import javax.sql.DataSource;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Repository;

/** Đọc bảng tblThanhVien. */
@Repository
public class ThanhVienDAO extends DAO {
    private final BCryptPasswordEncoder bcrypt = new BCryptPasswordEncoder();

    public ThanhVienDAO(DataSource csdl) {
        super(csdl);
    }

    /**
     * Kiểm tên đăng nhập và mật khẩu của tv. Đúng: điền id của thành viên vào tv, trả true. Sai tên, sai mật khẩu
     * hoặc thiếu một trong hai: trả false, không đổi tv. Mật khẩu so bằng BCrypt với chuỗi băm trong cột matKhau.
     */
    public boolean kiemTraDangNhap(ThanhVien tv) {
        if (tv == null || tv.getTenDangNhap() == null || tv.getMatKhau() == null) {
            return false;
        }
        String sql = "SELECT id, matKhau FROM tblThanhVien WHERE tenDangNhap = ?";
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setString(1, tv.getTenDangNhap());
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next() || !bcrypt.matches(tv.getMatKhau(), rs.getString("matKhau"))) {
                    return false;
                }
                tv.setId(rs.getInt("id"));
                return true;
            }
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }
}
