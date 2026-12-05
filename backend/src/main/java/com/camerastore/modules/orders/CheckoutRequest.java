package com.camerastore.modules.orders;

import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.fasterxml.jackson.databind.annotation.JsonNaming;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.UUID;

@JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
public record CheckoutRequest(@NotNull UUID requestId, @NotBlank @Size(max = 120) String buyerName,
                              @NotBlank @Size(max = 300) String deliveryAddress,
                              @NotNull @Size(min = 1, max = 20) List<@NotNull @Valid Line> items) {
    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record Line(@NotNull @Positive Long productId, @NotNull @Positive @Max(10) Integer quantity) {}
}
