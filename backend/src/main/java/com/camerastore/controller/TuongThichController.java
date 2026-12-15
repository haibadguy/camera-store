package com.camerastore.controller;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.LoiThamSo;
import com.camerastore.dao.SanPhamDAO;
import com.camerastore.dao.TuongThichDAO;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.TuongThich;
import java.math.BigInteger;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Kiểm tra ống kính lắp được với thân máy (UC5). GET /api/compatibility?body_id=&lens_id= trả một ô của ma trận M
 * (TuongThich). Cặp không có trong M thì báo lỗi theo lý do, kiểm theo thứ tự như /compat của Recommendation Service:
 * mã không có (404 ITEM_NOT_FOUND), không phải thân / ống (400 NOT_A_BODY, NOT_A_LENS), thân hoặc ống không có trong M
 * (404 PAIR_NOT_IN_MATRIX, vd ống "không chắc" ngàm).
 */
@RestController
@RequestMapping("/api")
public class TuongThichController {
    private final TuongThichDAO tuongThichDAO;
    private final SanPhamDAO sanPhamDAO;

    public TuongThichController(TuongThichDAO tuongThichDAO, SanPhamDAO sanPhamDAO) {
        this.tuongThichDAO = tuongThichDAO;
        this.sanPhamDAO = sanPhamDAO;
    }

    @GetMapping("/compatibility")
    public TuongThich kiemTra(@RequestParam("body_id") BigInteger idThanMay,
                              @RequestParam("lens_id") BigInteger idOngKinh) {
        SanPham than = layHoacBao(idThanMay, "body_id");
        SanPham ong = layHoacBao(idOngKinh, "lens_id");
        if (!"than".equals(than.getLoai())) {
            throw new ApiException(HttpStatus.BAD_REQUEST, ApiErrorResponse.of("NOT_A_BODY",
                    "Sản phẩm " + idThanMay + " không phải thân máy.", chiTiet("body_id", idThanMay, "type", than.getLoai())));
        }
        if (!"ong".equals(ong.getLoai())) {
            throw new ApiException(HttpStatus.BAD_REQUEST, ApiErrorResponse.of("NOT_A_LENS",
                    "Sản phẩm " + idOngKinh + " không phải ống kính.", chiTiet("lens_id", idOngKinh, "type", ong.getLoai())));
        }
        TuongThich tt = tuongThichDAO.kiemTra(than.getId(), ong.getId());
        if (tt == null) {
            Map<String, Object> d = chiTiet("body_id", idThanMay, "lens_id", idOngKinh);
            d.put("body_in_matrix", than.isTrongMaTran());
            d.put("lens_in_matrix", ong.isTrongMaTran());
            d.put("lens_uncertain", ((OngKinh) ong).isNgamKhongChac());
            throw new ApiException(HttpStatus.NOT_FOUND, ApiErrorResponse.of("PAIR_NOT_IN_MATRIX",
                    "Cặp thân máy " + idThanMay + " và ống kính " + idOngKinh
                            + " không có trong ma trận tương thích M, hệ thống không xếp mức.", d));
        }
        return tt;
    }

    private SanPham layHoacBao(BigInteger id, String tenThamSo) {
        SanPham sp = LoiThamSo.trongKhoangInt(id) ? sanPhamDAO.layChiTiet(id.intValue()) : null;
        if (sp == null) {
            throw new ApiException(HttpStatus.NOT_FOUND, ApiErrorResponse.of("ITEM_NOT_FOUND",
                    "Không có sản phẩm " + id + " (item_id 0.." + (sanPhamDAO.demSanPham() - 1) + ").",
                    chiTiet(tenThamSo, id)));
        }
        return sp;
    }

    private static Map<String, Object> chiTiet(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) {
            m.put((String) kv[i], kv[i + 1]);
        }
        return m;
    }
}
