-- 1. Bank Dimension
CREATE OR REFRESH MATERIALIZED VIEW amana.gold.dim_bank AS
SELECT DISTINCT
    bank_id,
    bank_name
FROM amana.bronze.map_banks
WHERE bank_id IS NOT NULL;


-- 2. Wallet Dimension
CREATE OR REFRESH MATERIALIZED VIEW amana.gold.dim_wallet AS
SELECT DISTINCT
    wallet_id,
    wallet_name,
    provider
FROM amana.bronze.map_wallets
WHERE wallet_id IS NOT NULL;


-- 3. Currency Dimension
CREATE OR REFRESH MATERIALIZED VIEW amana.gold.dim_currency AS
SELECT DISTINCT
    currency_id,
    currency_name
FROM amana.bronze.map_currencies
WHERE currency_id IS NOT NULL;


-- 4. Status Dimension
CREATE OR REFRESH MATERIALIZED VIEW amana.gold.dim_status AS
SELECT DISTINCT
    status_id,
    status_name
FROM amana.bronze.map_transaction_status
WHERE status_id IS NOT NULL;


-- 5. Transaction Type Dimension
CREATE OR REFRESH MATERIALIZED VIEW amana.gold.dim_transaction_type AS
SELECT DISTINCT
    type_id,
    type_name
FROM amana.bronze.map_transaction_types
WHERE type_id IS NOT NULL;
