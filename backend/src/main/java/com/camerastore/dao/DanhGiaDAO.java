package com.camerastore.dao;

import com.camerastore.model.DanhGia;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanhVien;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import javax.sql.DataSource;
import org.springframework.stereotype.Repository;

/** Đọc bảng tblDanhGia. */
@Repository
public class DanhGiaDAO extends DAO {

    public DanhGiaDAO(DataSource csdl) {
        super(csdl);
    }

    /**
     * Mọi đánh giá của thành viên idThanhVien, sắp theo id (thứ tự thời gian, như lúc chia train / val / test: đánh
     * giá cuối là test, áp chót là val). Thành viên không có thì trả danh sách rỗng.
     */
    public List<DanhGia> layDanhGiaCuaThanhVien(int idThanhVien) {
        String sql = "SELECT d.id, d.soSao, d.thoiDiem, v.id AS v_id, v.tenDangNhap AS v_tenDangNhap, "
                + cotSanPham("s", "s_") + " FROM tblDanhGia d JOIN tblThanhVien v ON v.id = d.idThanhVien"
                + " JOIN tblSanPham s ON s.id = d.idSanPham WHERE d.idThanhVien = ? ORDER BY d.id";
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, idThanhVien);
            List<DanhGia> ds = new ArrayList<>();
            List<SanPham> sp = new ArrayList<>();
            try (ResultSet rs = ps.executeQuery()) {
                ThanhVien tv = null;
                while (rs.next()) {
                    if (tv == null) {
                        tv = new ThanhVien(rs.getInt("v_id"), rs.getString("v_tenDangNhap"));
                    }
                    DanhGia dg = new DanhGia();
                    dg.setId(rs.getInt("id"));
                    dg.setThanhVien(tv);
                    dg.setSanPham(docSanPham(rs, "s_"));
                    dg.setSoSao(rs.getInt("soSao"));
                    dg.setThoiDiem(rs.getObject("thoiDiem", OffsetDateTime.class));
                    ds.add(dg);
                    sp.add(dg.getSanPham());
                }
            }
            napMucDich(c, sp);
            return ds;
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }
}
