package com.camerastore.controller;

import com.camerastore.dao.KetQuaTuVanDAO;
import com.camerastore.model.KetQuaTuVan;
import java.math.BigInteger;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Xem sản phẩm được tư vấn (UC2). GET /api/recommend?user_id=409&k=10: JSON đúng như /recommend của hợp đồng 1.3,
 * thêm trường bodies (hợp đồng 1.4).
 *
 * <p>user_id, k nhận kiểu BigInteger: số nguyên bao nhiêu chữ số cũng chuyển nguyên cho Recommendation Service, nên lỗi
 * trùng gọi thẳng dịch vụ (vd user_id=99999999999999999999 -> 404 USER_NOT_FOUND, không phải 422 vì tràn kiểu long).
 * Không phải số nguyên (abc, 1.5) thì Spring trả 422 INVALID_PARAM, không gọi dịch vụ.
 */
@RestController
@RequestMapping("/api")
public class TuVanController {
    private final KetQuaTuVanDAO ketQuaTuVanDAO;

    public TuVanController(KetQuaTuVanDAO ketQuaTuVanDAO) {
        this.ketQuaTuVanDAO = ketQuaTuVanDAO;
    }

    /** k, exclude không gửi thì dịch vụ dùng mặc định (10, all_history). */
    @GetMapping("/recommend")
    public KetQuaTuVan layKetQuaTuVan(@RequestParam("user_id") BigInteger idThanhVien,
                                      @RequestParam(value = "k", required = false) BigInteger k,
                                      @RequestParam(value = "exclude", required = false) String exclude) {
        return ketQuaTuVanDAO.layKetQuaTuVan(idThanhVien, k, exclude);
    }
}
