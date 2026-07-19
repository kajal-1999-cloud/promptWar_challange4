-- Enable UUID extension if not already enabled in Supabase PostgreSQL
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Create Incident Status Enum Type
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'incident_status') THEN
        CREATE TYPE incident_status AS ENUM ('Open', 'Assigned', 'Resolved');
    END IF;
END $$;

-- 2. Create Incidents Table
CREATE TABLE IF NOT EXISTS incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_text TEXT NOT NULL,
    language_detected VARCHAR(10),
    incident_type VARCHAR(100),
    priority VARCHAR(20),
    severity_score INTEGER CHECK (severity_score >= 1 AND severity_score <= 10),
    recommended_team VARCHAR(100),
    assigned_team VARCHAR(100),
    recommended_action TEXT,
    translated_text TEXT,
    operational_summary TEXT,
    status incident_status NOT NULL DEFAULT 'Open',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Create Automated updated_at Timestamp Trigger Function
CREATE OR REPLACE FUNCTION update_incidents_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Drop existing trigger if re-running script
DROP TRIGGER IF EXISTS set_incidents_updated_at ON incidents;

-- Attach trigger to incidents table
CREATE TRIGGER set_incidents_updated_at
    BEFORE UPDATE ON incidents
    FOR EACH ROW
    EXECUTE FUNCTION update_incidents_updated_at_column();

-- 4. Create Performance Indexes for Operational Queries
CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
CREATE INDEX IF NOT EXISTS idx_incidents_incident_type ON incidents(incident_type);
CREATE INDEX IF NOT EXISTS idx_incidents_priority ON incidents(priority);
CREATE INDEX IF NOT EXISTS idx_incidents_created_at ON incidents(created_at DESC);
