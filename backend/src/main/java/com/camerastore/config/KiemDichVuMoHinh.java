package com.camerastore.config;

import com.camerastore.common.ApiException;
import com.camerastore.dao.KetNoiDichVuMoHinh;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

/**
 * Gọi /health của Recommendation Service một lần lúc Spring khởi động xong (hợp đồng mục 3, 8) và ghi log. Không dừng
 * Spring nếu dịch vụ chưa chạy: dịch vụ cần ~12 s để lên, các yêu cầu sau đó sẽ gọi được; trong lúc chờ, /api/recommend
 * trả 503. Các điểm cuối đọc CSDL (/api/login, /api/products, /api/items, /api/compatibility, /api/users/{id}/reviews)
 * không cần dịch vụ.
 */
@Component
public class KiemDichVuMoHinh {
    private static final Logger log = LoggerFactory.getLogger(KiemDichVuMoHinh.class);
    /** Bản hợp đồng của Recommendation Service mà backend viết theo (backend thêm phần riêng thành bản 1.4). */
    static final String HOP_DONG_DICH_VU = "1.3";
    private final KetNoiDichVuMoHinh dichVu;

    public KiemDichVuMoHinh(KetNoiDichVuMoHinh dichVu) {
        this.dichVu = dichVu;
    }

    @EventListener(ApplicationReadyEvent.class)
    public void kiem() {
        try {
            JsonNode h = dichVu.get("/health", Map.of(), JsonNode.class);
            log.info("Dịch vụ mô hình sẵn sàng: status={}, seed={}, hợp đồng {}, best.pt sha256 {}",
                    h.path("status").asText(), h.path("seed").asText(), h.path("contract_version").asText(),
                    h.path("best_pt_sha256").asText());
            if (!HOP_DONG_DICH_VU.equals(h.path("contract_version").asText())) {
                log.warn("Backend viết theo hợp đồng dịch vụ {}, dịch vụ mô hình báo {}", HOP_DONG_DICH_VU,
                        h.path("contract_version").asText());
            }
        } catch (ApiException e) {
            log.warn("Chưa gọi được dịch vụ mô hình lúc khởi động ({}). /api/recommend sẽ trả lỗi tới khi FastAPI chạy.",
                    e.getMessage());
        }
    }
}
