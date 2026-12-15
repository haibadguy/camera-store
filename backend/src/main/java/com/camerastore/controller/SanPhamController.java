package com.camerastore.controller;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.LoiThamSo;
import com.camerastore.common.NhanHienThi;
import com.camerastore.dao.SanPhamDAO;
import com.camerastore.model.MucDichChup;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import java.math.BigInteger;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** Tìm kiếm sản phẩm (UC4) và xem chi tiết sản phẩm (UC6), đọc CSDL qua SanPhamDAO. */
@RestController
@RequestMapping("/api")
public class SanPhamController {
    private final SanPhamDAO sanPhamDAO;

    public SanPhamController(SanPhamDAO sanPhamDAO) {
        this.sanPhamDAO = sanPhamDAO;
    }

    /** Vd /api/products?keyword=d3100&type=than. type bỏ trống: mọi loại. Tối đa SanPhamDAO.SO_KET_QUA_TOI_DA dòng. */
    @GetMapping("/products")
    public List<SanPham> timKiem(@RequestParam(value = "keyword", required = false) String tuKhoa,
                                 @RequestParam(value = "type", required = false) String loai) {
        if (loai != null && !loai.isEmpty() && !NhanHienThi.LOAI.containsKey(loai)) {
            throw LoiThamSo.of("query", "type", "Phải là một trong than, ong, phu_kien, khac.");
        }
        return sanPhamDAO.timKiem(tuKhoa, loai);
    }

    /**
     * Chi tiết sản phẩm, giữ đúng JSON của /items/{id} trong hợp đồng 1.3 (mục 5) mà trước đây lấy từ Recommendation
     * Service: item_id, asin, title, type, type_label, mount, khung, may_phim, mount_uncertain, mount_source,
     * categories, in_matrix, focal_mm, max_aperture_f, usecases, usecases_label, và n_lenses_m1 (chỉ thân máy). Không
     * có sản phẩm: 404 ITEM_NOT_FOUND cùng câu báo với dịch vụ.
     */
    @GetMapping("/items/{id}")
    public Map<String, Object> layChiTiet(@PathVariable("id") BigInteger id) {
        SanPham sp = LoiThamSo.trongKhoangInt(id) ? sanPhamDAO.layChiTiet(id.intValue()) : null;
        if (sp == null) {
            Map<String, Object> details = new LinkedHashMap<>();
            details.put("item_id", id);
            throw new ApiException(HttpStatus.NOT_FOUND, ApiErrorResponse.of("ITEM_NOT_FOUND",
                    "Không có sản phẩm " + id + " (item_id 0.." + (sanPhamDAO.demSanPham() - 1) + ").", details));
        }
        Map<String, Object> d = new LinkedHashMap<>();
        d.put("item_id", sp.getId());
        d.put("asin", sp.getAsin());
        d.put("title", sp.getTen());
        d.put("type", sp.getLoai());
        d.put("type_label", NhanHienThi.loai(sp.getLoai()));
        d.put("mount", sp.getNgam());
        d.put("khung", sp.getKhoCamBien());
        d.put("may_phim", sp instanceof ThanMay t && t.isLaMayPhim());
        d.put("mount_uncertain", sp instanceof OngKinh o && o.isNgamKhongChac());
        d.put("mount_source", sp.getNguonNgam());
        d.put("categories", sp.getDanhMuc());
        d.put("in_matrix", sp.isTrongMaTran());
        OngKinh ong = sp instanceof OngKinh o ? o : null;
        d.put("focal_mm", ong == null || ong.getTieuCuNhoNhat() == null ? null
                : khoang("min", ong.getTieuCuNhoNhat(), "max", ong.getTieuCuLonNhat()));
        d.put("max_aperture_f", ong == null || ong.getKhauDoTaiTieuCuNhoNhat() == null ? null
                : khoang("at_min_focal", ong.getKhauDoTaiTieuCuNhoNhat(), "at_max_focal",
                        ong.getKhauDoTaiTieuCuLonNhat()));
        List<MucDichChup> md = ong == null ? List.of() : ong.getDanhSachMucDich();
        d.put("usecases", md.stream().map(MucDichChup::getMa).toList());
        d.put("usecases_label", md.stream().map(MucDichChup::getTen).toList());
        if (sp instanceof ThanMay t) {
            d.put("n_lenses_m1", t.getSoOngLapDuoc());
        }
        return d;
    }

    private static Map<String, Object> khoang(String k1, Double v1, String k2, Double v2) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put(k1, v1);
        m.put(k2, v2);
        return m;
    }
}
