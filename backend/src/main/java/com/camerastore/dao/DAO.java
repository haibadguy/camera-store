package com.camerastore.dao;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.model.MucDichChup;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import javax.sql.DataSource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;

/**
 * Lớp DAO trừu tượng: giữ kết nối CSDL dùng chung cho các DAO con (ThanhVienDAO, SanPhamDAO, TuongThichDAO,
 * DanhGiaDAO).
 *
 * <p>Kết nối dùng chung là một bể kết nối (DataSource, HikariCP, tạo ở config/CsdlConfig) thay cho một đối tượng
 * Connection tĩnh: máy chủ web phục vụ nhiều yêu cầu cùng lúc, mỗi phương thức mượn một kết nối của bể rồi trả lại
 * (try-with-resources). Mọi DAO chỉ đọc CSDL.
 *
 * <p>Ngoài ra giữ phần đọc sản phẩm mà nhiều DAO cùng dùng: một dòng tblSanPham thành SanPham / ThanMay / OngKinh
 * theo cột loai, kèm hai thuộc tính dẫn xuất từ tblTuongThich (trongMaTran, soOngLapDuoc) và danh sách mục đích chụp.
 */
public abstract class DAO {
    private static final Logger log = LoggerFactory.getLogger(DAO.class);

    /** Hai mức có M = 1 (lắp trực tiếp), dùng để đếm soOngLapDuoc. */
    protected static final String MUC_M1 = "('compatible_with', 'crops_sensor')";

    protected final DataSource csdl;

    protected DAO(DataSource csdl) {
        this.csdl = csdl;
    }

    protected Connection layKetNoi() throws SQLException {
        return csdl.getConnection();
    }

    /** Lỗi SQL: ghi log đầy đủ, trả cho React lỗi 500 DATABASE_ERROR không kèm câu SQL. */
    protected static ApiException loiCsdl(SQLException e) {
        log.error("Lỗi đọc CSDL", e);
        return new ApiException(HttpStatus.INTERNAL_SERVER_ERROR,
                ApiErrorResponse.of("DATABASE_ERROR", "Lỗi đọc cơ sở dữ liệu.", null));
    }

    /**
     * Danh sách cột của tblSanPham (bí danh bảng b) để đặt trong SELECT, mỗi cột đặt tên tienTo + tên cột; thêm hai
     * cột dẫn xuất tienTo + "trongMaTran", tienTo + "soOngLapDuoc". Vd cotSanPham("s", "sp_") cho "s.id AS sp_id, ...".
     */
    protected static String cotSanPham(String b, String tienTo) {
        StringBuilder sb = new StringBuilder();
        for (String cot : new String[] {"id", "asin", "ten", "loai", "ngam", "khoCamBien", "laMayPhim", "ngamKhongChac",
                "nguonNgam", "danhMuc", "tieuCuNhoNhat", "tieuCuLonNhat", "khauDoTaiTieuCuNhoNhat",
                "khauDoTaiTieuCuLonNhat"}) {
            sb.append(b).append('.').append(cot).append(" AS ").append(tienTo).append(cot).append(", ");
        }
        sb.append("(EXISTS (SELECT 1 FROM tblTuongThich t1 WHERE t1.idThanMay = ").append(b).append(".id) OR EXISTS ")
                .append("(SELECT 1 FROM tblTuongThich t2 WHERE t2.idOngKinh = ").append(b).append(".id)) AS ")
                .append(tienTo).append("trongMaTran, ");
        sb.append("(SELECT COUNT(*) FROM tblTuongThich t3 WHERE t3.idThanMay = ").append(b).append(".id AND t3.muc IN ")
                .append(MUC_M1).append(") AS ").append(tienTo).append("soOngLapDuoc");
        return sb.toString();
    }

    /** Đọc một sản phẩm từ dòng hiện tại của rs (cột đặt tên theo cotSanPham); loai than -> ThanMay, ong -> OngKinh. */
    protected static SanPham docSanPham(ResultSet rs, String tienTo) throws SQLException {
        String loai = rs.getString(tienTo + "loai");
        SanPham sp;
        if ("than".equals(loai)) {
            ThanMay t = new ThanMay();
            t.setLaMayPhim(rs.getBoolean(tienTo + "laMayPhim"));
            t.setSoOngLapDuoc(rs.getInt(tienTo + "soOngLapDuoc"));
            sp = t;
        } else if ("ong".equals(loai)) {
            OngKinh o = new OngKinh();
            o.setNgamKhongChac(rs.getBoolean(tienTo + "ngamKhongChac"));
            o.setTieuCuNhoNhat(rs.getObject(tienTo + "tieuCuNhoNhat", Double.class));
            o.setTieuCuLonNhat(rs.getObject(tienTo + "tieuCuLonNhat", Double.class));
            o.setKhauDoTaiTieuCuNhoNhat(rs.getObject(tienTo + "khauDoTaiTieuCuNhoNhat", Double.class));
            o.setKhauDoTaiTieuCuLonNhat(rs.getObject(tienTo + "khauDoTaiTieuCuLonNhat", Double.class));
            sp = o;
        } else {
            sp = new SanPham();
        }
        sp.setId(rs.getInt(tienTo + "id"));
        sp.setAsin(rs.getString(tienTo + "asin"));
        sp.setTen(rs.getString(tienTo + "ten"));
        sp.setLoai(loai);
        sp.setNgam(rs.getString(tienTo + "ngam"));
        sp.setKhoCamBien(rs.getString(tienTo + "khoCamBien"));
        sp.setNguonNgam(rs.getString(tienTo + "nguonNgam"));
        sp.setDanhMuc(rs.getString(tienTo + "danhMuc"));
        sp.setTrongMaTran(rs.getBoolean(tienTo + "trongMaTran"));
        return sp;
    }

    /** Điền danhSachMucDich cho các ống kính trong ds (một câu truy vấn), giữ thứ tự tblPhuHopMucDich.id. */
    protected static void napMucDich(Connection c, List<? extends SanPham> ds) throws SQLException {
        Map<Integer, List<OngKinh>> ong = new LinkedHashMap<>();
        for (SanPham sp : ds) {
            if (sp instanceof OngKinh o) {
                ong.computeIfAbsent(o.getId(), id -> new ArrayList<>()).add(o);
            }
        }
        if (ong.isEmpty()) {
            return;
        }
        String dauHoi = String.join(", ", Collections.nCopies(ong.size(), "?"));
        String sql = "SELECT p.idOngKinh, m.id, m.ma, m.ten FROM tblPhuHopMucDich p "
                + "JOIN tblMucDichChup m ON m.id = p.idMucDichChup WHERE p.idOngKinh IN (" + dauHoi + ") ORDER BY p.id";
        try (PreparedStatement ps = c.prepareStatement(sql)) {
            int i = 1;
            for (int id : ong.keySet()) {
                ps.setInt(i++, id);
            }
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    MucDichChup md = new MucDichChup(rs.getInt(2), rs.getString(3), rs.getString(4));
                    for (OngKinh o : ong.get(rs.getInt(1))) {
                        o.getDanhSachMucDich().add(md);
                    }
                }
            }
        }
    }
}
