CREATE TABLE user_behaviors (
    event_id UUID PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES store_accounts(id),
    product_id BIGINT NOT NULL REFERENCES products(id),
    event_type VARCHAR(20) NOT NULL CHECK (event_type IN ('VIEW', 'ADD_TO_CART')),
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX user_behaviors_by_user_time ON user_behaviors (user_id, occurred_at DESC);
