package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.camerastore.common.ApiException;
import com.camerastore.config.CsdlProperties;
import com.camerastore.controller.DichVuMoHinhGia;
import com.camerastore.model.MucDichChup;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.function.Executable;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/**
 * Nền chung của test DAO. Chạy Spring Boot đầy đủ để dùng đúng CSDL H2 của hệ thống (ngữ cảnh Spring kiểm sha256 6
 * file CSV và số dòng 6 bảng trước khi test chạy); DAO lấy từ Spring như lúc chạy thật. KetQuaTuVanDAO gọi
 * Recommendation Service giả lập (DichVuMoHinhGia.CHUNG, trả phản hồi thật đã lưu của FastAPI).
 *
 * <p>Mọi phương thức DAO đều chỉ đọc (SELECT; KetQuaTuVanDAO chỉ gửi GET), nên các ca test không cần mở giao dịch và
 * rollback như ca thêm, sửa dữ liệu trong mẫu kiểm thử đơn vị: CSDL trước và sau mỗi ca là một.
 *
 * <p>Giá trị mong đợi không viết tay: đọc thẳng từ 6 file CSV mà CSDL được nạp từ (DuLieuCsv, thư mục
 * csdl.thu-muc-du-lieu, sinh bởi ai/service/tao_du_lieu_csdl.py) hoặc từ phản hồi thật của FastAPI trong
 * src/test/resources/fastapi/. Mã đầu vào (409, 9022, 13212...) là dữ liệu chọn để thử, kèm lý do ở từng ca.
 */
@SpringBootTest(properties = "model-service.read-timeout=500ms")
abstract class KiemThuDAO {

    @DynamicPropertySource
    static void dichVuMoHinh(DynamicPropertyRegistry r) {
        r.add("model-service.base-url", DichVuMoHinhGia.CHUNG::baseUrl);
    }

    @Autowired
    CsdlProperties csdlProperties;

    DuLieuCsv csv() {
        return new DuLieuCsv(csdlProperties.thuMucDuLieu());
    }

    /** Gọi e phải ném ApiException đúng mã HTTP và mã lỗi; trả lỗi để kiểm thêm. */
    static ApiException baoLoi(int trangThai, String maLoi, Executable e) {
        ApiException loi = assertThrows(ApiException.class, e);
        assertEquals(trangThai, loi.getStatus().value());
        assertEquals(maLoi, loi.getBody().error().code());
        return loi;
    }

    /** Ca CSDL không mở được: phương thức DAO phải ném lỗi 500 DATABASE_ERROR, không lộ câu SQL. */
    static void loiCsdl(Executable e) {
        ApiException loi = baoLoi(500, "DATABASE_ERROR", e);
        assertEquals("Lỗi đọc cơ sở dữ liệu.", loi.getBody().error().message());
    }

    /**
     * So mọi thuộc tính của sp với dòng tblSanPham.csv: lớp đúng theo loai (than -> ThanMay, ong -> OngKinh, còn lại
     * SanPham), các cột của bảng, hai thuộc tính dẫn xuất từ tblTuongThich.csv và danh sách mục đích chụp của ống
     * (tblPhuHopMucDich.csv theo thứ tự id, tên lấy từ tblMucDichChup.csv).
     */
    void kiemSanPham(Map<String, String> dong, SanPham sp) {
        DuLieuCsv csv = csv();
        int id = Integer.parseInt(dong.get("id"));
        assertEquals(id, sp.getId());
        assertEquals(dong.get("asin"), sp.getAsin());
        assertEquals(dong.get("ten"), sp.getTen());
        assertEquals(dong.get("loai"), sp.getLoai());
        assertEquals(dong.get("ngam"), sp.getNgam());
        assertEquals(dong.get("khoCamBien"), sp.getKhoCamBien());
        assertEquals(dong.get("nguonNgam"), sp.getNguonNgam());
        assertEquals(dong.get("danhMuc"), sp.getDanhMuc());
        DuLieuCsv.TomTatTuongThich tt = csv.tomTatTuongThich();
        assertEquals(tt.trongMaTran().contains(id), sp.isTrongMaTran(), "trongMaTran của " + id);
        switch (dong.get("loai")) {
            case "than" -> {
                ThanMay t = assertInstanceOf(ThanMay.class, sp);
                assertEquals(Boolean.parseBoolean(dong.get("laMayPhim")), t.isLaMayPhim());
                assertEquals(tt.soOngLapDuoc().getOrDefault(id, 0), t.getSoOngLapDuoc(), "soOngLapDuoc của " + id);
            }
            case "ong" -> {
                OngKinh o = assertInstanceOf(OngKinh.class, sp);
                assertEquals(Boolean.parseBoolean(dong.get("ngamKhongChac")), o.isNgamKhongChac());
                assertEquals(DuLieuCsv.soThuc(dong.get("tieuCuNhoNhat")), o.getTieuCuNhoNhat());
                assertEquals(DuLieuCsv.soThuc(dong.get("tieuCuLonNhat")), o.getTieuCuLonNhat());
                assertEquals(DuLieuCsv.soThuc(dong.get("khauDoTaiTieuCuNhoNhat")), o.getKhauDoTaiTieuCuNhoNhat());
                assertEquals(DuLieuCsv.soThuc(dong.get("khauDoTaiTieuCuLonNhat")), o.getKhauDoTaiTieuCuLonNhat());
                List<String> mong = new ArrayList<>();
                for (Map<String, String> p : csv.loc("tblPhuHopMucDich", DuLieuCsv.cot("idOngKinh", id))) {
                    Map<String, String> m = csv.mot("tblMucDichChup", DuLieuCsv.cot("id", p.get("idMucDichChup")));
                    mong.add(m.get("id") + "|" + m.get("ma") + "|" + m.get("ten"));
                }
                List<String> thuc = new ArrayList<>();
                for (MucDichChup m : o.getDanhSachMucDich()) {
                    thuc.add(m.getId() + "|" + m.getMa() + "|" + m.getTen());
                }
                assertEquals(mong, thuc, "danhSachMucDich của " + id);
            }
            default -> assertEquals(SanPham.class, sp.getClass());
        }
    }
}
