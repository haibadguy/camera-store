package com.camerastore.common;

import java.math.BigInteger;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;

/** Lỗi 422 INVALID_PARAM cùng dạng details với Recommendation Service: {"errors": [{"loc": [...], "msg": "..."}]}. */
public final class LoiThamSo {
    private static final BigInteger INT_MAX = BigInteger.valueOf(Integer.MAX_VALUE);

    private LoiThamSo() {
    }

    /** where: "query", "path" hoặc "body"; name: tên tham số; msg: lý do. */
    public static ApiException of(String where, String name, String msg) {
        Map<String, Object> details = Map.of("errors", List.of(Map.of("loc", List.of(where, name), "msg", msg)));
        return new ApiException(HttpStatus.UNPROCESSABLE_ENTITY,
                ApiErrorResponse.of("INVALID_PARAM", "Tham số không hợp lệ.", details));
    }

    /** id nằm trong 0..Integer.MAX_VALUE (mã trong CSDL là INT không âm); ngoài khoảng thì chắc chắn không có. */
    public static boolean trongKhoangInt(BigInteger id) {
        return id.signum() >= 0 && id.compareTo(INT_MAX) <= 0;
    }
}
