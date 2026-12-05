package com.camerastore.modules.behavior;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.ApiResponse;
import com.camerastore.modules.accounts.StoreAccounts;
import com.camerastore.modules.catalog.ProductRepository;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import java.security.Principal;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/behaviors")
public class StoreBehaviorController {
    private final StoreAccounts accounts;
    private final ProductRepository products;
    private final JdbcClient sql;

    public StoreBehaviorController(StoreAccounts accounts, ProductRepository products, JdbcClient sql) {
        this.accounts = accounts;
        this.products = products;
        this.sql = sql;
    }

    @PostMapping
    public ApiResponse<Boolean> capture(Principal user, @Valid @RequestBody Event event) {
        var account = accounts.profile(user.getName());
        if (!products.existsByIdAndSkuIsNotNull(event.productId())) {
            throw new ApiException(HttpStatus.NOT_FOUND, ApiErrorResponse.of("PRODUCT_NOT_FOUND", "Không tìm thấy sản phẩm.", null));
        }
        boolean inserted = sql.sql("""
                INSERT INTO user_behaviors (event_id, user_id, product_id, event_type) VALUES (:id, :user, :product, :type)
                ON CONFLICT (event_id) DO NOTHING
                """).param("id", event.eventId()).param("user", account.id()).param("product", event.productId())
                .param("type", event.type().name()).update() == 1;
        return new ApiResponse<>(inserted);
    }

    public record Event(@NotNull UUID eventId, @NotNull @Positive Long productId, @NotNull EventType type) {}

    public enum EventType { VIEW, ADD_TO_CART }
}
