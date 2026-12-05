package com.camerastore.modules.orders;

import com.camerastore.common.ApiResponse;
import com.camerastore.modules.accounts.StoreAccounts;
import jakarta.validation.Valid;
import java.security.Principal;
import java.util.List;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/orders")
public class CheckoutController {
    private final CheckoutService checkout;
    private final StoreAccounts accounts;

    public CheckoutController(CheckoutService checkout, StoreAccounts accounts) {
        this.checkout = checkout;
        this.accounts = accounts;
    }

    @PostMapping
    public ApiResponse<CheckoutService.Receipt> place(@Valid @RequestBody CheckoutRequest request, Principal user) {
        return new ApiResponse<>(checkout.place(request, accounts.profile(user.getName()).id()));
    }

    @GetMapping
    public ApiResponse<List<CheckoutService.OrderSummary>> history(Principal user) {
        return new ApiResponse<>(checkout.history(accounts.profile(user.getName()).id()));
    }

    @GetMapping("/{id}")
    public ApiResponse<CheckoutService.OrderDetail> detail(@PathVariable UUID id, Principal user) {
        return new ApiResponse<>(checkout.detail(id, accounts.profile(user.getName()).id()));
    }
}
