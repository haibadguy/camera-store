package com.camerastore.dao;

import com.camerastore.model.OngKinh;
import com.camerastore.model.ThanMay;
import com.camerastore.model.TuongThich;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import javax.sql.DataSource;
import org.springframework.stereotype.Repository;

/** Đọc bảng tblTuongThich (ma trận tương thích M: 537 thân x 1.033 ống). */
@Repository
public class TuongThichDAO extends DAO {

    public TuongThichDAO(DataSource csdl) {
        super(csdl);
    }

    /**
     * Mức tương thích của cặp (thân idThanMay, ống idOngKinh), kèm luật quyết định mức và thông tin hai sản phẩm.
     * Cặp không có trong ma trận M (mã không có, không phải thân / ống, thân hoặc ống không có trong M, vd ống
     * "không chắc" ngàm) thì trả null.
     */
    public TuongThich kiemTra(int idThanMay, int idOngKinh) {
        String sql = "SELECT t.id, t.muc, t.maLuat, " + cotSanPham("b", "b_") + ", " + cotSanPham("l", "l_")
                + " FROM tblTuongThich t JOIN tblSanPham b ON b.id = t.idThanMay JOIN tblSanPham l ON l.id = t.idOngKinh"
                + " WHERE t.idThanMay = ? AND t.idOngKinh = ?";
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, idThanMay);
            ps.setInt(2, idOngKinh);
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next()) {
                    return null;
                }
                TuongThich tt = new TuongThich();
                tt.setId(rs.getInt("id"));
                tt.setMuc(rs.getString("muc"));
                tt.setMaLuat(rs.getString("maLuat"));
                tt.setThanMay((ThanMay) docSanPham(rs, "b_"));
                tt.setOngKinh((OngKinh) docSanPham(rs, "l_"));
                napMucDich(c, List.of(tt.getOngKinh()));
                return tt;
            }
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }
}
