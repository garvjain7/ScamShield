-- Run once after first docker-compose up:
-- docker-compose exec postgres psql -U scamshield -d scamshield -f /app/db/migrations/001_init.sql

CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE INDEX IF NOT EXISTS idx_company_name_trgm
  ON companies USING GIN (name_normalized gin_trgm_ops);

CREATE INDEX IF NOT EXISTS idx_company_phone ON companies (contact_phone);
CREATE INDEX IF NOT EXISTS idx_company_email ON companies (contact_email);
CREATE INDEX IF NOT EXISTS idx_reports_company ON reports (company_name);
CREATE INDEX IF NOT EXISTS idx_feedback_company ON user_feedback (company_name);
