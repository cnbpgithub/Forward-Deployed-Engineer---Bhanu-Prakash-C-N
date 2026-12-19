-- One-time setup for fde_db. Run as the postgres superuser:
--   psql -U postgres -p 5432 -f setup.sql
-- Safe to run more than once.

-- 1. Login user (create it, or reset its password)
--    Replace CHANGE_ME with the password in your .env DATABASE_URL before running.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'fde_user') THEN
        CREATE USER fde_user WITH PASSWORD 'CHANGE_ME';
    ELSE
        ALTER USER fde_user WITH PASSWORD 'CHANGE_ME';
    END IF;
END
$$;

-- 2. Database, owned by fde_user
SELECT 'CREATE DATABASE fde_db OWNER fde_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'fde_db')\gexec

-- 3. invoices table, matching the Invoice model in day4/models.py
\connect fde_db

CREATE TABLE IF NOT EXISTS invoices (
    invoice_id  VARCHAR(20)    PRIMARY KEY,
    vendor      VARCHAR(100),
    amount      NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    status      VARCHAR(20)    NOT NULL DEFAULT 'PENDING',
    approval    VARCHAR(30)    NOT NULL
);

ALTER TABLE invoices OWNER TO fde_user;
