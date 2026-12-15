package com.camerastore.controller;

import com.camerastore.dao.KetNoiDichVuMoHinh;
import com.fasterxml.jackson.databind.JsonNode;
import java.math.BigInteger;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Các điểm cuối cũ chỉ chuyển tiếp sang Recommendation Service, giữ nguyên JSON để các script đối chiếu cũ
 * (check_backend, check_demo) còn chạy: /api/users/{id}/bodies, /api/compat, /api/health. Không thuộc use case nào
 * (giao diện mới dùng /api/compatibility và trường bodies của /api/recommend).
 */
@RestController
@RequestMapping("/api")
public class ChuyenTiepDichVuController {
    private final KetNoiDichVuMoHinh dichVu;

    public ChuyenTiepDichVuController(KetNoiDichVuMoHinh dichVu) {
        this.dichVu = dichVu;
    }

    @GetMapping("/users/{id}/bodies")
    public JsonNode thanMayCuaNguoiDung(@PathVariable("id") BigInteger idNguoiDung,
                                        @RequestParam(value = "exclude", required = false) String exclude) {
        Map<String, Object> p = new LinkedHashMap<>();
        p.put("exclude", exclude);
        return dichVu.get("/users/" + idNguoiDung + "/bodies", p, JsonNode.class);
    }

    @GetMapping("/compat")
    public JsonNode compat(@RequestParam("body_id") BigInteger idThan, @RequestParam("lens_id") BigInteger idOng) {
        Map<String, Object> p = new LinkedHashMap<>();
        p.put("body_id", idThan);
        p.put("lens_id", idOng);
        return dichVu.get("/compat", p, JsonNode.class);
    }

    /** /health của dịch vụ nguyên dạng nếu dịch vụ chạy; không chạy thì 503 MODEL_SERVICE_UNAVAILABLE. */
    @GetMapping("/health")
    public JsonNode health() {
        return dichVu.get("/health", Map.of(), JsonNode.class);
    }
}
