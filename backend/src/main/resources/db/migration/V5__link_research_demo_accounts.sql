CREATE TABLE store_research_profiles (
    account_id BIGINT NOT NULL REFERENCES store_accounts(id),
    contract_version VARCHAR(16) NOT NULL,
    embeddings_sha256 CHAR(64) NOT NULL CHECK (embeddings_sha256 ~ '^[a-f0-9]{64}$'),
    model_user_id INTEGER NOT NULL CHECK (model_user_id >= 0),
    PRIMARY KEY (account_id, contract_version, embeddings_sha256)
);
