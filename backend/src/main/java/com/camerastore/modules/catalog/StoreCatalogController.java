package com.camerastore.modules.catalog;

import com.camerastore.common.ApiResponse;
import com.fasterxml.jackson.databind.PropertyNamingStrategies;
import com.fasterxml.jackson.databind.annotation.JsonNaming;
import java.math.BigDecimal;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/catalog")
public class StoreCatalogController {
    private final ProductRepository products;

    public StoreCatalogController(ProductRepository products) {
        this.products = products;
    }

    @GetMapping
    public ApiResponse<List<CatalogItem>> catalog() {
        return new ApiResponse<>(products.findBySkuIsNotNullAndActiveTrueOrderByIdAsc().stream().map(CatalogItem::from).toList());
    }

    @JsonNaming(PropertyNamingStrategies.SnakeCaseStrategy.class)
    public record CatalogItem(long id, String sku, String asin, String brand, String mount, String name,
                              String category, String description, String imageUrl, BigDecimal price, int stock) {
        private static CatalogItem from(Product product) {
            return new CatalogItem(product.getId(), product.getSku(), product.getAsin(), product.getBrand(),
                    product.getMount(), product.getName(), product.getCategory(), product.getDescription(),
                    product.getImageUrl(), product.getPrice(), product.getStock());
        }
    }
}
