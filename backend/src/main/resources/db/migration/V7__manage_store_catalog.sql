ALTER TABLE products
    ADD COLUMN active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN version BIGINT NOT NULL DEFAULT 0,
    ADD CONSTRAINT published_store_stock CHECK (sku IS NULL OR stock >= 0),
    ADD CONSTRAINT published_store_price CHECK (sku IS NULL OR price >= 0);
