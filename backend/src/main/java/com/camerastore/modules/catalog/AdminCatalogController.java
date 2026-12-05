package com.camerastore.modules.catalog;

import com.camerastore.common.ApiResponse;
import jakarta.validation.Valid;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/admin/products")
public class AdminCatalogController {
    private final CatalogEditor catalog;

    public AdminCatalogController(CatalogEditor catalog) {
        this.catalog = catalog;
    }

    @GetMapping
    public ApiResponse<List<CatalogEditor.Entry>> all() {
        return new ApiResponse<>(catalog.all());
    }

    @PostMapping
    public ApiResponse<CatalogEditor.Entry> create(@Valid @RequestBody CatalogEditor.NewProduct input) {
        return new ApiResponse<>(catalog.create(input));
    }

    @PatchMapping("/{id}")
    public ApiResponse<CatalogEditor.Entry> update(@PathVariable long id, @Valid @RequestBody CatalogEditor.ProductEdit input) {
        return new ApiResponse<>(catalog.update(id, input));
    }
}
