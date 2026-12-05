package com.camerastore.modules.catalog;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;
import java.math.BigDecimal;

@Entity
@Table(name = "products")
public class Product {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String name;
    private String category;
    private String description;
    private String imageUrl;
    private BigDecimal price;
    private Integer stock;
    private boolean featured;
    private String sku;
    private String asin;
    private String brand;
    private String mount;
    private boolean active = true;
    @Version
    private long version;

    protected Product() {}

    public Product(String name, String category, String description, String imageUrl,
                   BigDecimal price, Integer stock, boolean featured) {
        this.name = name;
        this.category = category;
        this.description = description;
        this.imageUrl = imageUrl;
        this.price = price;
        this.stock = stock;
        this.featured = featured;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getCategory() { return category; }
    public String getDescription() { return description; }
    public String getImageUrl() { return imageUrl; }
    public BigDecimal getPrice() { return price; }
    public Integer getStock() { return stock; }
    public boolean isFeatured() { return featured; }
    public String getSku() { return sku; }
    public String getAsin() { return asin; }
    public String getBrand() { return brand; }
    public String getMount() { return mount; }
    public boolean isActive() { return active; }
    public long getVersion() { return version; }

    static Product sellable(String sku, CatalogEditor.Definition input) {
        var product = new Product(input.name().strip(), input.category().strip(), input.description().strip(), "",
                input.price(), input.stock(), false);
        product.sku = sku;
        product.edit(input);
        return product;
    }

    void edit(CatalogEditor.Definition input) {
        name = input.name().strip();
        brand = input.brand().strip();
        mount = input.mount().strip();
        category = input.category().strip();
        description = input.description().strip();
        price = input.price();
        stock = input.stock();
        active = input.active();
    }

    public void deductStock(int quantity) {
        stock -= quantity;
    }

    public void restoreStock(int quantity) {
        stock += quantity;
    }
}
