package com.camerastore.modules.advisor;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.modules.advisor.dto.RecommendResponse.RecommendedItem;
import com.camerastore.modules.advisor.dto.UserBodiesResponse.OwnedBody;
import com.camerastore.modules.catalog.Product;
import com.camerastore.modules.catalog.ProductRepository;
import java.math.BigDecimal;
import java.math.BigInteger;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;

@Service
@Profile("db")
public class StoreRecommendations {
    static final String CONTRACT = "1.3";
    static final String SEED_ONE_EMBEDDINGS = "fbda48a1f84c9fd0047d2a8d06319e1e816dcf20cbe51817f5f86241f97200b4";
    private final JdbcClient sql;
    private final AdvisorService advisor;
    private final ProductRepository products;

    public StoreRecommendations(JdbcClient sql, AdvisorService advisor, ProductRepository products) {
        this.sql = sql;
        this.advisor = advisor;
        this.products = products;
    }

    public StoreResult find(long accountId, int k, Integer bodyId) {
        if (k < 1 || k > 20 || (bodyId != null && bodyId < 0)) {
            throw failure(HttpStatus.UNPROCESSABLE_ENTITY, "INVALID_RECOMMENDATION_CONTEXT", "Thông tin tư vấn không hợp lệ.");
        }
        var mapping = sql.sql("SELECT model_user_id FROM store_research_profiles WHERE account_id = :id AND contract_version = :version AND embeddings_sha256 = :hash")
                .param("id", accountId).param("version", CONTRACT).param("hash", SEED_ONE_EMBEDDINGS)
                .query(Integer.class).optional();
        if (mapping.isEmpty()) return new StoreResult("NO_RESEARCH_PROFILE", null, null, k, 0, List.of(), List.of());

        var health = advisor.health();
        if (!CONTRACT.equals(health.contractVersion()) || health.seed() != 1
                || !SEED_ONE_EMBEDDINGS.equals(health.embeddingsSha256())) {
            throw failure(HttpStatus.SERVICE_UNAVAILABLE, "MODEL_VERSION_MISMATCH", "Phiên bản gợi ý chưa khớp hồ sơ demo.");
        }
        BigInteger user = BigInteger.valueOf(mapping.get());
        var bodiesResponse = advisor.userBodies(user, "all_history");
        var ranked = advisor.recommend(user, BigInteger.valueOf(k), "all_history");
        if (bodiesResponse.userId() != user.intValueExact() || bodiesResponse.bodies() == null
                || ranked.userId() != user.intValueExact() || ranked.items() == null || ranked.items().size() > k
                || !"all_history".equals(ranked.exclude())) {
            throw failure(HttpStatus.BAD_GATEWAY, "MODEL_SERVICE_BAD_RESPONSE", "Dữ liệu gợi ý trả về chưa hợp lệ.");
        }
        var bodies = bodiesResponse.bodies();
        if (bodyId != null && bodies.stream().noneMatch(body -> body.itemId() == bodyId)) {
            throw failure(HttpStatus.UNPROCESSABLE_ENTITY, "BODY_OUTSIDE_PROFILE", "Hãy chọn một thân máy trong hồ sơ.");
        }
        var asins = ranked.items().stream().map(RecommendedItem::asin).filter(asin -> asin != null && !asin.isBlank()).distinct().toList();
        Map<String, Product> catalog = new HashMap<>();
        if (!asins.isEmpty()) {
            products.findByAsinInAndSkuIsNotNullAndActiveTrue(asins).forEach(product -> catalog.put(product.getAsin(), product));
        }

        var results = new ArrayList<StoreItem>();
        var seen = new HashSet<String>();
        for (RecommendedItem item : ranked.items()) {
            Product product = catalog.get(item.asin());
            if (product == null || product.getStock() <= 0 || !seen.add(item.asin())) continue;
            if (bodyId != null && !confirmed(bodyId, item)) continue;
            var explanation = item.explanation();
            String reason = explanation != null && explanation.verified()
                    && (bodyId == null || explanation.bStar() == bodyId) && explanation.path() != null
                    && explanation.path().stream().anyMatch(node -> "lens".equals(node.role())
                            && Integer.valueOf(item.itemId()).equals(node.itemId()) && item.asin().equals(node.asin()))
                    ? explanation.text() : null;
            results.add(new StoreItem(item.rank(), item.itemId(), item.asin(), product.getId(), product.getSku(),
                    product.getName(), product.getPrice(), product.getStock(), bodyId != null, reason));
        }
        return new StoreResult(bodyId == null ? "MODEL" : "MODEL_COMPATIBLE_TOP_K", health.contractVersion(),
                health.seed(), k, ranked.items().size(), bodies, results);
    }

    private boolean confirmed(int bodyId, RecommendedItem item) {
        if (!"ong".equals(item.type())) return false;
        var compatibility = advisor.compat(BigInteger.valueOf(bodyId), BigInteger.valueOf(item.itemId()));
        return compatibility.body() != null && compatibility.body().itemId() == bodyId
                && compatibility.lens() != null && compatibility.lens().itemId() == item.itemId()
                && item.asin().equals(compatibility.lens().asin()) && compatibility.inMatrix()
                && Integer.valueOf(1).equals(compatibility.m());
    }

    private static ApiException failure(HttpStatus status, String code, String message) {
        return new ApiException(status, ApiErrorResponse.of(code, message, null));
    }

    public record StoreResult(String source, String contractVersion, Integer seed, int requestedK, int returnedK,
                              List<OwnedBody> bodies, List<StoreItem> items) {}

    public record StoreItem(int rank, int itemId, String asin, long productId, String sku, String name,
                            BigDecimal price, int stock, boolean compatibilityVerified, String explanation) {}
}
