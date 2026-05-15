-- Run this ONCE to create your database tables
--
-- On localhost:
--   psql -U postgres -d anchorlex -f backend/src/models/schema.sql
--
-- On Azure (run in Azure Cloud Shell or pgAdmin):
--   Connect to your Azure PostgreSQL then run this file

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       TEXT UNIQUE NOT NULL,
    firm_name   TEXT,
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS uploads (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID REFERENCES users(id) ON DELETE CASCADE,
    file_name   TEXT,
    blob_url    TEXT,
    processed   BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMP DEFAULT NOW()
);

-- If upgrading an existing database, run this once:
-- ALTER TABLE uploads ADD COLUMN IF NOT EXISTS blob_url TEXT;

CREATE TABLE IF NOT EXISTS deadlines (
    id                   UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id              UUID REFERENCES users(id) ON DELETE CASCADE,
    case_name            TEXT,
    description          TEXT NOT NULL,
    due_date             DATE NOT NULL,
    synced_to_calendar   BOOLEAN DEFAULT FALSE,
    calendar_event_id    TEXT,
    created_at           TIMESTAMP DEFAULT NOW()
);
