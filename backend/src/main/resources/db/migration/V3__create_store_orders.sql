CREATE TABLE store_orders (
    id UUID PRIMARY KEY,
    buyer_name VARCHAR(120) NOT NULL,
    delivery_address VARCHAR(300) NOT NULL,
    total NUMERIC(16, 2) NOT NULL DEFAULT 0 CHECK (total >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE store_order_items (
    order_id UUID NOT NULL REFERENCES store_orders(id),
    product_id BIGINT NOT NULL REFERENCES products(id),
    sku VARCHAR(40) NOT NULL,
    name VARCHAR(160) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 10),
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    PRIMARY KEY (order_id, product_id)
);
