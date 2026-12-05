package com.camerastore.modules.orders;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.modules.catalog.Product;
import com.camerastore.modules.catalog.ProductRepository;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.fasterxml.jackson.databind.annotation.JsonNaming;
import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Profile("db")
public class CheckoutService {
    private final ProductRepository products;
    private final JdbcClient sql;

    public CheckoutService(ProductRepository products, JdbcClient sql) {
        this.products = products;
        this.sql = sql;
    }

    @Transactional
    public Receipt place(CheckoutRequest request, long accountId) {
        UUID id = request.requestId();
        String name = request.buyerName().strip();
        String address = request.deliveryAddress().strip();
        Map<Long, Integer> quantities = new TreeMap<>();
        for (CheckoutRequest.Line line : request.items()) {
            if (quantities.putIfAbsent(line.productId(), line.quantity()) != null) {
                throw new ApiException(HttpStatus.UNPROCESSABLE_ENTITY,
                        ApiErrorResponse.of("DUPLICATE_PRODUCT", "Mỗi sản phẩm chỉ được gửi một lần.", null));
            }
        }

        // Khóa duy nhất trên mã yêu cầu phân xử hai lần gửi đồng thời trong PostgreSQL.
        int inserted = sql.sql("""
                INSERT INTO store_orders (id, account_id, buyer_name, delivery_address)
                VALUES (:id, :account, :name, :address) ON CONFLICT (id) DO NOTHING
                """).param("id", id).param("account", accountId).param("name", name).param("address", address).update();
        if (inserted == 0) {
            return existingReceipt(id, accountId, name, address, quantities);
        }

        var selected = products.findByIdInAndSkuIsNotNullAndActiveTrueOrderByIdAsc(quantities.keySet());
        if (selected.size() != quantities.size()) {
            throw conflict("PRODUCT_UNAVAILABLE", "Một sản phẩm đã ngừng bán. Vui lòng kiểm tra lại giỏ hàng.");
        }

        BigDecimal total = BigDecimal.ZERO;
        for (Product product : selected) {
            int quantity = quantities.get(product.getId());
            if (product.getStock() < quantity) {
                throw conflict("OUT_OF_STOCK", "Số lượng trong giỏ vượt tồn kho hiện tại. Vui lòng kiểm tra lại giỏ hàng.");
            }
            sql.sql("""
                    INSERT INTO store_order_items (order_id, product_id, sku, name, quantity, unit_price)
                    VALUES (:order, :product, :sku, :name, :quantity, :price)
                    """).param("order", id).param("product", product.getId()).param("sku", product.getSku())
                    .param("name", product.getName()).param("quantity", quantity).param("price", product.getPrice())
                    .update();
            product.deductStock(quantity);
            total = total.add(product.getPrice().multiply(BigDecimal.valueOf(quantity)));
        }
        sql.sql("UPDATE store_orders SET total = :total WHERE id = :id").param("id", id).param("total", total).update();
        return new Receipt(id, total, "COD_DEMO");
    }

    private Receipt existingReceipt(UUID id, long accountId, String name, String address, Map<Long, Integer> quantities) {
        var existing = sql.sql("SELECT buyer_name, delivery_address, total FROM store_orders WHERE id = :id AND account_id = :account")
                .param("id", id).param("account", accountId).query((row, index) -> new StoredOrder(row.getString("buyer_name"),
                        row.getString("delivery_address"), row.getBigDecimal("total"))).optional()
                .orElseThrow(() -> conflict("REQUEST_ID_CONFLICT", "Mã gửi đơn đã được sử dụng."));
        Map<Long, Integer> previousItems = new TreeMap<>();
        sql.sql("SELECT product_id, quantity FROM store_order_items WHERE order_id = :id").param("id", id)
                .query((row, index) -> Map.entry(row.getLong("product_id"), row.getInt("quantity")))
                .list().forEach(line -> previousItems.put(line.getKey(), line.getValue()));
        if (!existing.name().equals(name) || !existing.address().equals(address) || !previousItems.equals(quantities)) {
            throw conflict("REQUEST_ID_CONFLICT", "Mã gửi đơn đã được dùng với nội dung khác.");
        }
        return new Receipt(id, existing.total(), "COD_DEMO");
    }

    public List<OrderSummary> history(long accountId) {
        return sql.sql("""
                SELECT id, status, total, created_at FROM store_orders WHERE account_id = :account
                ORDER BY created_at DESC, id DESC LIMIT 50
                """).param("account", accountId).query((row, index) -> new OrderSummary(row.getObject("id", UUID.class),
                row.getString("status"), row.getBigDecimal("total"), row.getObject("created_at", OffsetDateTime.class))).list();
    }

    public OrderDetail detail(UUID id, long accountId) {
        OrderSummary summary = sql.sql("""
                SELECT id, status, total, created_at FROM store_orders WHERE id = :id AND account_id = :account
                """).param("id", id).param("account", accountId)
                .query((row, index) -> new OrderSummary(row.getObject("id", UUID.class), row.getString("status"),
                        row.getBigDecimal("total"), row.getObject("created_at", OffsetDateTime.class)))
                .optional().orElseThrow(() -> new ApiException(HttpStatus.NOT_FOUND,
                        ApiErrorResponse.of("ORDER_NOT_FOUND", "Không tìm thấy đơn hàng.", null)));
        var items = sql.sql("""
                SELECT sku, name, quantity, unit_price FROM store_order_items WHERE order_id = :id ORDER BY product_id
                """).param("id", id).query((row, index) -> new OrderItem(row.getString("sku"), row.getString("name"),
                row.getInt("quantity"), row.getBigDecimal("unit_price"))).list();
        return new OrderDetail(summary, items);
    }

    public List<AdminOrder> adminOrders() {
        return sql.sql("""
                SELECT id, status, total, created_at, buyer_name, delivery_address FROM store_orders
                ORDER BY created_at DESC, id DESC LIMIT 100
                """).query((row, index) -> new AdminOrder(row.getObject("id", UUID.class), row.getString("status"),
                row.getBigDecimal("total"), row.getObject("created_at", OffsetDateTime.class),
                row.getString("buyer_name"), row.getString("delivery_address"))).list();
    }

    @Transactional
    public OrderState updateStatus(UUID id, OrderStatus target) {
        String status = sql.sql("SELECT status FROM store_orders WHERE id = :id FOR UPDATE").param("id", id)
                .query(String.class).optional().orElseThrow(() -> new ApiException(HttpStatus.NOT_FOUND,
                        ApiErrorResponse.of("ORDER_NOT_FOUND", "Không tìm thấy đơn hàng.", null)));
        OrderStatus current = OrderStatus.valueOf(status);
        if (current == target) return new OrderState(id, status);
        if (!current.allows(target)) {
            throw conflict("INVALID_ORDER_STATUS", "Không thể chuyển đơn hàng sang trạng thái này.");
        }
        if (target == OrderStatus.CANCELLED) {
            Map<Long, Integer> quantities = new TreeMap<>();
            sql.sql("SELECT product_id, quantity FROM store_order_items WHERE order_id = :id").param("id", id)
                    .query((row, index) -> Map.entry(row.getLong("product_id"), row.getInt("quantity")))
                    .list().forEach(line -> quantities.put(line.getKey(), line.getValue()));
            var orderedProducts = products.findByIdInOrderByIdAsc(quantities.keySet());
            for (Product product : orderedProducts) product.restoreStock(quantities.get(product.getId()));
        }
        sql.sql("UPDATE store_orders SET status = :status WHERE id = :id")
                .param("id", id).param("status", target.name()).update();
        return new OrderState(id, target.name());
    }

    private static ApiException conflict(String code, String message) {
        return new ApiException(HttpStatus.CONFLICT, ApiErrorResponse.of(code, message, null));
    }

    private record StoredOrder(String name, String address, BigDecimal total) {}

    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record Receipt(UUID orderId, BigDecimal total, String paymentMethod) {}

    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record OrderSummary(UUID id, String status, BigDecimal total, OffsetDateTime createdAt) {}

    public record OrderDetail(OrderSummary order, List<OrderItem> items) {}

    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record OrderItem(String sku, String name, int quantity, BigDecimal unitPrice) {}

    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record AdminOrder(UUID id, String status, BigDecimal total, OffsetDateTime createdAt,
                             String buyerName, String deliveryAddress) {}

    public record OrderState(UUID id, String status) {}

    public enum OrderStatus {
        PENDING, CONFIRMED, SHIPPED, DELIVERED, CANCELLED;

        boolean allows(OrderStatus target) {
            return switch (this) {
                case PENDING -> target == CONFIRMED || target == CANCELLED;
                case CONFIRMED -> target == SHIPPED || target == CANCELLED;
                case SHIPPED -> target == DELIVERED;
                case DELIVERED, CANCELLED -> false;
            };
        }
    }
}
