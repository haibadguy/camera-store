package com.camerastore.controller;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import com.fasterxml.jackson.databind.JsonNode;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.test.web.servlet.MvcResult;

/**
 * ChuyenTiepDichVuController (/api/users/{id}/bodies, /api/compat, /api/health): chuyển nguyên phản hồi và lỗi của
 * Recommendation Service. Các ca giữ từ test cũ của AdvisorController.
 */
class ChuyenTiepDichVuControllerTest extends KiemThuVoiDichVuGia {

    @ParameterizedTest
    @CsvSource({
        "/api/users/409/bodies,                    users_409_bodies.json,   /users/409/bodies",
        "/api/users/47/bodies,                     users_47_bodies.json,    /users/47/bodies",
        "/api/users/47/bodies?exclude=all_history, users_47_bodies.json,    /users/47/bodies?exclude=all_history",
        "/api/compat?body_id=9022&lens_id=13448,   compat_9022_13448.json,  /compat?body_id=9022&lens_id=13448",
        "/api/compat?body_id=19071&lens_id=9696,   compat_19071_9696.json,  /compat?body_id=19071&lens_id=9696",
        "/api/compat?body_id=9022&lens_id=118,     compat_9022_118.json,    /compat?body_id=9022&lens_id=118",
        "/api/compat?body_id=9022&lens_id=105,     compat_9022_105.json,    /compat?body_id=9022&lens_id=105",
        "/api/health,                              health.json,             /health",
    })
    void trungPhanHoiDichVu(String url, String fixture, String forwarded) throws Exception {
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(200);
        assertThat(r.getResponse().getContentType()).startsWith("application/json");
        assertThat(body(r)).isEqualTo(fixture(fixture));
        assertThat(FAKE.received).contains(forwarded);
    }

    @ParameterizedTest
    @CsvSource({"/api/compat?body_id=9696&lens_id=19071, 400, error_not_a_body.json"})
    void loiDichVuChuyenTiepNguyenDang(String url, int status, String fixture) throws Exception {
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(status);
        assertThat(body(r)).isEqualTo(fixture(fixture));
    }

    @ParameterizedTest
    @CsvSource({"/api/compat?body_id=9022, query, lens_id"})
    void loiThamSoPhiaSpring(String url, String where, String name) throws Exception {
        int before = FAKE.received.size();
        JsonNode e = error(get(url), 422, "INVALID_PARAM");
        assertThat(e.at("/error/details/errors/0/loc")).isEqualTo(json.createArrayNode().add(where).add(name));
        assertThat(FAKE.received).hasSize(before);
    }
}
