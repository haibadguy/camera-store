package com.camerastore.controller;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import com.fasterxml.jackson.databind.JsonNode;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.test.web.servlet.MvcResult;

/**
 * SanPhamController GET /api/items/{id}: nay đọc CSDL nhưng JSON (và lỗi) phải trùng phản hồi thật của
 * Recommendation Service /items/{id} đã lưu trong src/test/resources/fastapi/ (các ca giữ từ test cũ, khi điểm cuối
 * này còn chuyển tiếp). Không gọi dịch vụ.
 */
class SanPhamControllerTest extends KiemThuVoiDichVuGia {

    @ParameterizedTest
    @CsvSource({
        "/api/items/9022,  200, item_9022.json",
        "/api/items/15485, 200, item_15485.json",
        "/api/items/1154,  200, item_1154.json",
        "/api/items/99999999999999999999, 404, error_item_not_found_huge.json",
    })
    void chiTietTuCsdlTrungDichVu(String url, int status, String fixture) throws Exception {
        int before = FAKE.received.size();
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(status);
        assertThat(body(r)).isEqualTo(fixture(fixture));
        assertThat(FAKE.received).hasSize(before);                            // đọc CSDL, không gọi dịch vụ
    }

    @ParameterizedTest
    @CsvSource({"/api/items/abc, path, id"})
    void loiThamSoPhiaSpring(String url, String where, String name) throws Exception {
        JsonNode e = error(get(url), 422, "INVALID_PARAM");
        assertThat(e.at("/error/details/errors/0/loc")).isEqualTo(json.createArrayNode().add(where).add(name));
    }
}
