CREATE OR REFRESH MATERIALIZED VIEW amana.gold.fact_transactions AS
SELECT
    transaction_id,
    bank_id,
    NULLIF(wallet_id, 0) AS wallet_id,
    status_id,
    type_id,
    currency_id,
    amount,
    transaction_timestamp
FROM amana.bronze.silver_obt;
