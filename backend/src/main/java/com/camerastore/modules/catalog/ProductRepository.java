package com.camerastore.modules.catalog;

import java.math.BigDecimal;
import java.util.List;
import java.util.Collection;
import java.util.Optional;
import jakarta.persistence.LockModeType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;

public interface ProductRepository extends JpaRepository<Product, Long> {
    List<Product> findByStockGreaterThanAndPriceLessThanEqualOrderByFeaturedDescPriceAsc(
            Integer stock, BigDecimal price);

    long countBySkuIsNull();

    List<Product> findBySkuIsNotNullOrderByIdAsc();

    List<Product> findBySkuIsNotNullAndActiveTrueOrderByIdAsc();

    List<Product> findByAsinInAndSkuIsNotNullAndActiveTrue(Collection<String> asins);

    Optional<Product> findByIdAndSkuIsNotNull(Long id);

    boolean existsByIdAndSkuIsNotNull(Long id);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    List<Product> findByIdInAndSkuIsNotNullAndActiveTrueOrderByIdAsc(Collection<Long> ids);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    List<Product> findByIdInOrderByIdAsc(Collection<Long> ids);
}
