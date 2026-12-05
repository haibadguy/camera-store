package com.camerastore.modules.orders;

import com.camerastore.common.ApiResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import java.util.List;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/admin/orders")
public class AdminOrderController {
    private final CheckoutService orders;

    public AdminOrderController(CheckoutService orders) {
        this.orders = orders;
    }

    @GetMapping
    public ApiResponse<List<CheckoutService.AdminOrder>> orders() {
        return new ApiResponse<>(orders.adminOrders());
    }

    @PatchMapping("/{id}")
    public ApiResponse<CheckoutService.OrderState> update(@PathVariable UUID id, @Valid @RequestBody StatusChange change) {
        return new ApiResponse<>(orders.updateStatus(id, change.status()));
    }

    public record StatusChange(@NotNull CheckoutService.OrderStatus status) {}
}
