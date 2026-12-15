package com.camerastore.common;

import java.util.Map;

/** Nhãn tiếng Việt của loại sản phẩm, giống hệt TYPE_LABEL của Recommendation Service (ai/service/core.py). */
public final class NhanHienThi {
    public static final Map<String, String> LOAI = Map.of(
            "than", "thân máy",
            "ong", "ống kính",
            "phu_kien", "phụ kiện",
            "khac", "khác");

    private NhanHienThi() {
    }

    /** Nhãn của loai; loai lạ thì trả null. */
    public static String loai(String loai) {
        return loai == null ? null : LOAI.get(loai);
    }
}
