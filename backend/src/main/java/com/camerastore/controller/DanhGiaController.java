package com.camerastore.controller;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.LoiThamSo;
import com.camerastore.dao.DanhGiaDAO;
import com.camerastore.model.DanhGia;
import java.math.BigInteger;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Xem lịch sử đánh giá (UC3). GET /api/users/{id}/reviews: mọi đánh giá của thành viên, sắp theo thời gian. Thành viên
 * nào trong dữ liệu cũng có ít nhất 5 đánh giá, nên danh sách rỗng nghĩa là không có thành viên đó: 404 USER_NOT_FOUND.
 */
@RestController
@RequestMapping("/api")
public class DanhGiaController {
    private final DanhGiaDAO danhGiaDAO;

    public DanhGiaController(DanhGiaDAO danhGiaDAO) {
        this.danhGiaDAO = danhGiaDAO;
    }

    @GetMapping("/users/{id}/reviews")
    public List<DanhGia> layDanhGiaCuaThanhVien(@PathVariable("id") BigInteger id) {
        List<DanhGia> ds = LoiThamSo.trongKhoangInt(id) ? danhGiaDAO.layDanhGiaCuaThanhVien(id.intValue()) : List.of();
        if (ds.isEmpty()) {
            Map<String, Object> details = new LinkedHashMap<>();
            details.put("user_id", id);
            throw new ApiException(HttpStatus.NOT_FOUND,
                    ApiErrorResponse.of("USER_NOT_FOUND", "Không có thành viên " + id + ".", details));
        }
        return ds;
    }
}
