package com.camerastore.controller;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.net.ServerSocket;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

/**
 * Recommendation Service không chạy (cổng không ai nghe): Spring vẫn khởi động được; các điểm cuối cần dịch vụ trả 503
 * MODEL_SERVICE_UNAVAILABLE, các điểm cuối đọc CSDL vẫn trả 200.
 */
@SpringBootTest
@AutoConfigureMockMvc
class DichVuMoHinhTatTest {

    @DynamicPropertySource
    static void dichVuMoHinh(DynamicPropertyRegistry r) throws IOException {
        int port;
        try (ServerSocket s = new ServerSocket(0)) {      // lấy một cổng trống rồi đóng lại
            port = s.getLocalPort();
        }
        String url = "http://127.0.0.1:" + port;
        r.add("model-service.base-url", () -> url);
    }

    @Autowired MockMvc mvc;
    @Autowired ObjectMapper json;

    @ParameterizedTest
    @ValueSource(strings = {"/api/health", "/api/recommend?user_id=409&k=10", "/api/users/47/bodies",
                            "/api/compat?body_id=9022&lens_id=13448"})
    void tra503KhiDichVuTat(String url) throws Exception {
        MvcResult r = mvc.perform(get(url)).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(503);
        JsonNode e = json.readTree(r.getResponse().getContentAsByteArray());
        assertThat(e.at("/error/code").asText()).isEqualTo("MODEL_SERVICE_UNAVAILABLE");
        assertThat(e.at("/error/message").asText()).contains("Không kết nối được dịch vụ gợi ý (FastAPI)");
        assertThat(e.at("/error/details/model_service").asText()).startsWith("http://127.0.0.1:");
    }

    @ParameterizedTest
    @ValueSource(strings = {"/api/items/9022", "/api/products?keyword=d3100&type=than",
                            "/api/compatibility?body_id=9022&lens_id=13212", "/api/users/409/reviews"})
    void csdlVanChayKhiDichVuTat(String url) throws Exception {
        assertThat(mvc.perform(get(url)).andReturn().getResponse().getStatus()).isEqualTo(200);
    }

    @Test
    void dangNhapVanChayKhiDichVuTat() throws Exception {
        MvcResult r = mvc.perform(post("/api/login").contentType(MediaType.APPLICATION_JSON)
                .content("{\"ten_dang_nhap\":\"tv409\",\"mat_khau\":\"camera2026\"}")).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(200);
    }
}
