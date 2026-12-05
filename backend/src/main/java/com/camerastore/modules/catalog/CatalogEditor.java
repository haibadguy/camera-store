package com.camerastore.modules.catalog;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Digits;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Profile("db")
public class CatalogEditor {
    private final ProductRepository products;

    public CatalogEditor(ProductRepository products) {
        this.products = products;
    }

    public List<Entry> all() {
        return products.findBySkuIsNotNullOrderByIdAsc().stream().map(Entry::from).toList();
    }

    public Entry create(NewProduct input) {
        try {
            return Entry.from(products.saveAndFlush(Product.sellable(input.sku(), input.definition())));
        } catch (DataIntegrityViolationException e) {
            throw failure(HttpStatus.CONFLICT, "SKU_CONFLICT", "SKU đã tồn tại.");
        }
    }

    @Transactional
    public Entry update(long id, ProductEdit input) {
        Product product = products.findByIdAndSkuIsNotNull(id).orElseThrow(() ->
                failure(HttpStatus.NOT_FOUND, "PRODUCT_NOT_FOUND", "Không tìm thấy sản phẩm."));
        if (product.getVersion() != input.version()) throw staleProduct();
        product.edit(input.definition());
        try {
            products.flush();
            return Entry.from(product);
        } catch (OptimisticLockingFailureException e) {
            throw staleProduct();
        }
    }

    private static ApiException staleProduct() {
        return failure(HttpStatus.CONFLICT, "PRODUCT_CHANGED", "Sản phẩm đã thay đổi. Tải lại trước khi cập nhật.");
    }

    private static ApiException failure(HttpStatus status, String code, String message) {
        return new ApiException(status, ApiErrorResponse.of(code, message, null));
    }

    public record Definition(@NotBlank @Size(max = 160) String name,
                             @NotBlank @Size(max = 80) String brand,
                             @NotBlank @Size(max = 80) String category,
                             @NotBlank @Size(max = 80) String mount,
                             @NotBlank @Size(max = 2000) String description,
                             @NotNull @PositiveOrZero @Digits(integer = 10, fraction = 0) BigDecimal price,
                             @NotNull @Min(0) Integer stock,
                             @NotNull Boolean active) {}

    public record NewProduct(@NotBlank @Pattern(regexp = "[A-Z0-9][A-Z0-9-]{0,39}") String sku,
                             @NotNull @Valid Definition definition) {}

    public record ProductEdit(@NotNull @PositiveOrZero Long version, @NotNull @Valid Definition definition) {}

    public record Entry(long id, String sku, String asin, long version, Definition definition) {
        static Entry from(Product product) {
            return new Entry(product.getId(), product.getSku(), product.getAsin(), product.getVersion(),
                    new Definition(product.getName(), product.getBrand(), product.getCategory(), product.getMount(),
                            product.getDescription(), product.getPrice(), product.getStock(), product.isActive()));
        }
    }
}
