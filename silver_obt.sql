CREATE OR REFRESH STREAMING TABLE silver_obt
AS
SELECT
    s.transaction_id,
    s.sender_name,
    CASE
        WHEN s.transaction_id LIKE 'HIST-%'
            AND LENGTH(s.sender_phone) < 11
        THEN LPAD(s.sender_phone, 11, '0')
        ELSE s.sender_phone
    END AS sender_phone,
    s.receiver_name,
    CASE
        WHEN s.transaction_id LIKE 'HIST-%'
            AND LENGTH(s.receiver_phone) < 11
        THEN LPAD(s.receiver_phone, 11, '0')
        ELSE s.receiver_phone
    END AS receiver_phone,
    s.bank_id,
    s.wallet_id,
    s.status_id,
    s.type_id,
    s.currency_id,
    CAST(s.amount AS DECIMAL(18,4)) AS amount,
    s.transaction_timestamp,
    s.reference_number,
    b.bank_name,
    b.bank_code,
    w.wallet_name,
    w.provider,
    c.currency_name,
    c.currency_code,
    st.status_name,
    t.type_name
FROM STREAM(amana.bronze.staging_payments_v2) s
LEFT JOIN amana.bronze.map_banks b
    ON s.bank_id = b.bank_id
LEFT JOIN amana.bronze.map_wallets w
    ON s.wallet_id = w.wallet_id
LEFT JOIN amana.bronze.map_currencies c
    ON s.currency_id = c.currency_id
LEFT JOIN amana.bronze.map_transaction_status st
    ON s.status_id = st.status_id
LEFT JOIN amana.bronze.map_transaction_types t
    ON s.type_id = t.type_id;
