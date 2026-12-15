package com.camerastore.controller;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.options;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.test.web.servlet.MvcResult;

/**
 * TuVanController (GET /api/recommend) với Recommendation Service giả lập. Kiểm: (1) phản hồi thành công đi qua Spring
 * (KetQuaTuVanDAO dựng thực thể KetQuaTuVan rồi ghi lại JSON) trùng phản hồi thật của dịch vụ, thêm trường bodies
 * trùng /users/{id}/bodies; (2) Spring gửi đúng tham số; (3) lỗi của dịch vụ chuyển tiếp nguyên dạng; (4) dịch vụ lỗi
 * 5xx / hết giờ / dữ liệu hỏng / dữ liệu lạ thành lỗi rõ ràng cùng định dạng lỗi chung; (5) lỗi tham số phía Spring;
 * (6) CORS cho Vite.
 */
class TuVanControllerTest extends KiemThuVoiDichVuGia {

    // -- (1), (2) phản hồi thành công trùng phản hồi thật của dịch vụ -------------------------------------------
    @ParameterizedTest
    @CsvSource({
        "/api/recommend?user_id=409&k=10, recommend_409.json, users_409_bodies.json, /recommend?user_id=409&k=10, /users/409/bodies",
        "/api/recommend?user_id=47&k=10,  recommend_47.json,  users_47_bodies.json,  /recommend?user_id=47&k=10,  /users/47/bodies",
        "/api/recommend?user_id=409&k=10&exclude=all_history, recommend_409.json, users_409_bodies.json, /recommend?user_id=409&k=10&exclude=all_history, /users/409/bodies?exclude=all_history",
    })
    void ketQuaTrungDichVuVaThemBodies(String url, String fixRecommend, String fixBodies, String guiRecommend,
                                       String guiBodies) throws Exception {
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(200);
        assertThat(r.getResponse().getContentType()).startsWith("application/json");
        ObjectNode mongDoi = (ObjectNode) fixture(fixRecommend);
        mongDoi.set("bodies", fixture(fixBodies).get("bodies"));
        assertThat(body(r)).isEqualTo(mongDoi);
        assertThat(FAKE.received).contains(guiRecommend, guiBodies);
    }

    @Test
    void giuGiaiThichNullVaUtf8() throws Exception {
        JsonNode j = body(mvc.perform(get("/api/recommend?user_id=409&k=10")).andReturn());
        assertThat(j.at("/items/0").has("explanation")).isTrue();            // có trường, giá trị null
        assertThat(j.at("/items/0/explanation").isNull()).isTrue();
        assertThat(j.at("/items/1/explanation/text").asText()).contains("bạn đã đánh giá");
        assertThat(j.at("/items/1/explanation/path/0")).isEqualTo(json.readTree("{\"kind\":\"user\",\"id\":409}"));
        assertThat(j.at("/mask/blocked_in_topk_before_mask/0/item_id").asInt()).isEqualTo(13448);
        assertThat(j.at("/bodies/0/item_id").asInt()).isEqualTo(9022);
    }

    // -- (3) lỗi của dịch vụ chuyển tiếp nguyên dạng ----------------------------------------------------------
    @ParameterizedTest
    @CsvSource({
        "/api/recommend?user_id=99999,                404, error_user_not_found.json",
        "/api/recommend?user_id=409&k=0,              422, error_invalid_k.json",
        "/api/recommend?user_id=99999999999999999999, 404, error_user_not_found_huge.json",
        "/api/recommend?user_id=409&k=999999999999,   422, error_invalid_k_huge.json",
    })
    void loiDichVuChuyenTiepNguyenDang(String url, int status, String fixture) throws Exception {
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(status);
        assertThat(body(r)).isEqualTo(fixture(fixture));
    }

    // -- (4) dịch vụ lỗi 5xx / hết giờ / dữ liệu hỏng / dữ liệu lạ ----------------------------------------------
    @ParameterizedTest
    @CsvSource({
        "/api/recommend?user_id=1,      502, MODEL_SERVICE_ERROR",
        "/api/recommend?user_id=2,      504, MODEL_SERVICE_TIMEOUT",
        "/api/recommend?user_id=3,      502, MODEL_SERVICE_BAD_RESPONSE",
        "/api/recommend?user_id=409&k=5, 502, MODEL_SERVICE_BAD_RESPONSE",
    })
    void dichVuTroThanhLoiRoRang(String url, int status, String code) throws Exception {
        long t = System.nanoTime();
        JsonNode e = error(get(url), status, code);
        if (code.equals("MODEL_SERVICE_TIMEOUT")) {
            assertThat((System.nanoTime() - t) / 1e6).isLessThan(1500);      // dừng theo read-timeout, không chờ 2 s
            assertThat(e.at("/error/details/read_timeout_ms").asInt()).isEqualTo(500);
        }
        if (code.equals("MODEL_SERVICE_ERROR")) {
            assertThat(e.at("/error/message").asText()).isEqualTo("Dịch vụ gợi ý tạm lỗi.");
            assertThat(e.at("/error/details/upstream_code").asText()).isEqualTo("INTERNAL_ERROR");
            assertThat(e.toString()).doesNotContain("KeyError");             // không lộ chi tiết lỗi bên trong
        }
        if (url.endsWith("k=5")) {                                            // trường lạ bị phát hiện, không trả sai
            assertThat(e.at("/error/details/reason").asText()).contains("khác phản hồi gốc");
        }
    }

    // -- (5) lỗi tham số / đường dẫn phía Spring --------------------------------------------------------------
    @ParameterizedTest
    @CsvSource({
        "/api/recommend,                  query, user_id",
        "/api/recommend?user_id=abc,      query, user_id",
        "/api/recommend?user_id=1.5,      query, user_id",
        "/api/recommend?user_id=409&k=x,  query, k",
    })
    void loiThamSoPhiaSpring(String url, String where, String name) throws Exception {
        int before = FAKE.received.size();
        JsonNode e = error(get(url), 422, "INVALID_PARAM");
        assertThat(e.at("/error/details/errors/0/loc")).isEqualTo(json.createArrayNode().add(where).add(name));
        assertThat(FAKE.received).hasSize(before);                            // không gọi dịch vụ
    }

    @Test
    void duongDanVaPhuongThucKhongCo() throws Exception {
        error(get("/api/khong-co"), 404, "NOT_FOUND");
        error(post("/api/recommend?user_id=409"), 405, "HTTP_ERROR");
    }

    // -- (6) CORS cho cổng dev của Vite -----------------------------------------------------------------------
    @Test
    void corsChiChoViteDev() throws Exception {
        MvcResult ok = mvc.perform(options("/api/recommend").header("Origin", "http://localhost:5173")
                .header("Access-Control-Request-Method", "GET")).andReturn();
        assertThat(ok.getResponse().getStatus()).isEqualTo(200);
        assertThat(ok.getResponse().getHeader("Access-Control-Allow-Origin")).isEqualTo("http://localhost:5173");

        MvcResult dangNhap = mvc.perform(options("/api/login").header("Origin", "http://localhost:5173")
                .header("Access-Control-Request-Method", "POST")).andReturn();
        assertThat(dangNhap.getResponse().getStatus()).isEqualTo(200);

        MvcResult no = mvc.perform(options("/api/recommend").header("Origin", "http://evil.example")
                .header("Access-Control-Request-Method", "GET")).andReturn();
        assertThat(no.getResponse().getStatus()).isEqualTo(403);
    }
}
