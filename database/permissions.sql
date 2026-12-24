-- BizIntel AI
-- Least-privilege MySQL permissions
-- Run after schema.sql on a fresh installation.
-- Replace password placeholders before execution.
-- Never commit actual passwords.

CREATE USER IF NOT EXISTS 'bizintel_reader'@'localhost'
IDENTIFIED BY 'REPLACE_READER_PASSWORD';

CREATE USER IF NOT EXISTS 'bizintel_app'@'localhost'
IDENTIFIED BY 'REPLACE_APP_PASSWORD';

CREATE USER IF NOT EXISTS 'bizintel_history'@'localhost'
IDENTIFIED BY 'REPLACE_HISTORY_PASSWORD';

-- Read-only analytical account

GRANT SELECT ON bizintel_ai.customers
TO 'bizintel_reader'@'localhost';

GRANT SELECT ON bizintel_ai.products
TO 'bizintel_reader'@'localhost';

GRANT SELECT ON bizintel_ai.orders
TO 'bizintel_reader'@'localhost';

GRANT SELECT ON bizintel_ai.order_items
TO 'bizintel_reader'@'localhost';

-- Application authentication and metadata

GRANT SELECT, INSERT, UPDATE, DELETE
ON bizintel_ai.users
TO 'bizintel_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE
ON bizintel_ai.datasets
TO 'bizintel_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE
ON bizintel_ai.query_history
TO 'bizintel_app'@'localhost';

GRANT SELECT, INSERT, UPDATE, DELETE
ON bizintel_ai.password_reset_tokens
TO 'bizintel_app'@'localhost';

-- Human approval workflow

GRANT SELECT, INSERT, UPDATE
ON bizintel_ai.sql_approvals
TO 'bizintel_app'@'localhost';

-- Persistent analytical results

GRANT SELECT, INSERT,
UPDATE (ai_generated_at, ai_insight)
ON bizintel_ai.analysis_results
TO 'bizintel_app'@'localhost';

-- Verified feedback RAG

GRANT SELECT, INSERT,
UPDATE (embedding_json, embedding_model, revoked_at, status)
ON bizintel_ai.verified_feedback
TO 'bizintel_app'@'localhost';

-- Analysis history

GRANT SELECT, INSERT, DELETE
ON bizintel_ai.analysis_history
TO 'bizintel_history'@'localhost';
