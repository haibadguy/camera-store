package com.camerastore.dao;

import com.camerastore.model.SanPham;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import javax.sql.DataSource;
import org.springframework.stereotype.Repository;

/** Đọc bảng tblSanPham (kèm tblPhuHopMucDich, tblMucDichChup và hai thuộc tính dẫn xuất từ tblTuongThich). */
@Repository
public class SanPhamDAO extends DAO {
    /** timKiem trả tối đa chừng này sản phẩm (sắp theo id), để một từ khóa ngắn không trả cả danh mục 27.940 dòng. */
    public static final int SO_KET_QUA_TOI_DA = 100;

    public SanPhamDAO(DataSource csdl) {
        super(csdl);
    }

    /**
     * Tìm sản phẩm theo từ khóa và loại. Từ khóa tách theo khoảng trắng; sản phẩm khớp khi tên chứa mọi từ (không
     * phân biệt hoa thường), vd "nikon 35mm" khớp "Nikon AF-S DX NIKKOR 35mm f/1.8G ...". Từ khóa rỗng hoặc null: không
     * lọc theo tên. loai null hoặc rỗng: mọi loại; khác null thì là than, ong, phu_kien hoặc khac. Trả tối đa
     * SO_KET_QUA_TOI_DA sản phẩm, sắp theo id; không có sản phẩm nào thì trả danh sách rỗng.
     */
    public List<SanPham> timKiem(String tuKhoa, String loai) {
        List<String> tu = new ArrayList<>();
        if (tuKhoa != null) {
            for (String t : tuKhoa.trim().toLowerCase(Locale.ROOT).split("\\s+")) {
                if (!t.isEmpty()) {
                    tu.add(t);
                }
            }
        }
        StringBuilder sql = new StringBuilder("SELECT " + cotSanPham("s", "") + " FROM tblSanPham s WHERE 1 = 1");
        for (int i = 0; i < tu.size(); i++) {
            sql.append(" AND LOWER(s.ten) LIKE ? ESCAPE '\\'");
        }
        boolean locLoai = loai != null && !loai.isEmpty();
        if (locLoai) {
            sql.append(" AND s.loai = ?");
        }
        sql.append(" ORDER BY s.id LIMIT ").append(SO_KET_QUA_TOI_DA);
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement(sql.toString())) {
            int i = 1;
            for (String t : tu) {
                ps.setString(i++, "%" + t.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%");
            }
            if (locLoai) {
                ps.setString(i, loai);
            }
            List<SanPham> ds = new ArrayList<>();
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    ds.add(docSanPham(rs, ""));
                }
            }
            napMucDich(c, ds);
            return ds;
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }

    /** Chi tiết sản phẩm có mã id (ThanMay, OngKinh hoặc SanPham theo loại); không có thì trả null. */
    public SanPham layChiTiet(int id) {
        String sql = "SELECT " + cotSanPham("s", "") + " FROM tblSanPham s WHERE s.id = ?";
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, id);
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next()) {
                    return null;
                }
                SanPham sp = docSanPham(rs, "");
                napMucDich(c, List.of(sp));
                return sp;
            }
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }

    /** Số sản phẩm trong tblSanPham (dùng cho câu báo lỗi "item_id 0..n-1", giống Recommendation Service). */
    public int demSanPham() {
        try (Connection c = layKetNoi(); PreparedStatement ps = c.prepareStatement("SELECT COUNT(*) FROM tblSanPham");
             ResultSet rs = ps.executeQuery()) {
            rs.next();
            return rs.getInt(1);
        } catch (SQLException e) {
            throw loiCsdl(e);
        }
    }
}
