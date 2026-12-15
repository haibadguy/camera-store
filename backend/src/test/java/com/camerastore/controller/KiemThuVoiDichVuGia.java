package com.camerastore.controller;

import static org.assertj.core.api.Assertions.assertThat;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.HashSet;
import java.util.Set;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.RequestBuilder;

/**
 * Nền chung của các test controller: Spring Boot đầy đủ (CSDL H2 thật, chỉ đọc) + Recommendation Service giả lập
 * (DichVuMoHinhGia.CHUNG). Các lớp con dùng chung một ngữ cảnh Spring.
 */
@SpringBootTest(properties = "model-service.read-timeout=500ms")
@AutoConfigureMockMvc
abstract class KiemThuVoiDichVuGia {
    static final DichVuMoHinhGia FAKE = DichVuMoHinhGia.CHUNG;

    @DynamicPropertySource
    static void dichVuMoHinh(DynamicPropertyRegistry r) {
        r.add("model-service.base-url", FAKE::baseUrl);
    }

    @Autowired MockMvc mvc;
    @Autowired ObjectMapper json;

    JsonNode body(MvcResult r) throws Exception {
        return json.readTree(r.getResponse().getContentAsByteArray());
    }

    JsonNode fixture(String file) throws Exception {
        return json.readTree(DichVuMoHinhGia.fixture(file));
    }

    /** Kiểm mã HTTP, mã lỗi và đúng định dạng lỗi chung {"error": {"code", "message", "details"}}. */
    JsonNode error(RequestBuilder req, int status, String code) throws Exception {
        MvcResult r = mvc.perform(req).andReturn();
        assertThat(r.getResponse().getStatus()).isEqualTo(status);
        JsonNode e = body(r);
        assertThat(fieldNames(e)).isEqualTo(Set.of("error"));
        assertThat(fieldNames(e.get("error"))).isEqualTo(Set.of("code", "message", "details"));
        assertThat(e.at("/error/code").asText()).isEqualTo(code);
        assertThat(e.at("/error/details").isObject()).isTrue();
        return e;
    }

    static Set<String> fieldNames(JsonNode n) {
        Set<String> s = new HashSet<>();
        n.fieldNames().forEachRemaining(s::add);
        return s;
    }
}
