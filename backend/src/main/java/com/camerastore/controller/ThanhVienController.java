package com.camerastore.controller;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.LoiThamSo;
import com.camerastore.dao.ThanhVienDAO;
import com.camerastore.model.ThanhVien;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Đăng nhập (UC1). POST /api/login, thân {"ten_dang_nhap": "tv409", "mat_khau": "..."}; đúng thì trả thành viên
 * {"id": 409, "ten_dang_nhap": "tv409"} (không có mật khẩu), sai thì 401 LOGIN_FAILED.
 *
 * <p>Không có phiên đăng nhập phía máy chủ: React giữ đối tượng thành viên và gửi id ở các yêu cầu sau; máy chủ không
 * kiểm lại quyền (hạn chế của bản demo, ghi trong hợp đồng 1.4).
 */
@RestController
@RequestMapping("/api")
public class ThanhVienController {
    private final ThanhVienDAO thanhVienDAO;

    public ThanhVienController(ThanhVienDAO thanhVienDAO) {
        this.thanhVienDAO = thanhVienDAO;
    }

    @PostMapping("/login")
    public ThanhVien dangNhap(@RequestBody ThanhVien tv) {
        if (tv.getTenDangNhap() == null || tv.getTenDangNhap().isBlank()) {
            throw LoiThamSo.of("body", "ten_dang_nhap", "Thiếu tên đăng nhập.");
        }
        if (tv.getMatKhau() == null || tv.getMatKhau().isEmpty()) {
            throw LoiThamSo.of("body", "mat_khau", "Thiếu mật khẩu.");
        }
        if (!thanhVienDAO.kiemTraDangNhap(tv)) {
            throw new ApiException(HttpStatus.UNAUTHORIZED,
                    ApiErrorResponse.of("LOGIN_FAILED", "Tên đăng nhập hoặc mật khẩu không đúng.", null));
        }
        return tv;
    }
}
