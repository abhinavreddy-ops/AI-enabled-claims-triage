-- ============================================
-- AI Claims Triage — Supabase Database Schema
-- ============================================
-- Run this SQL in your Supabase SQL Editor to set up all tables.
-- Requires the pgvector extension (enabled by default on Supabase).

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================
-- 1. CLAIMS — main claims data
-- ============================================
CREATE TABLE IF NOT EXISTS claims (
    id              BIGSERIAL PRIMARY KEY,
    claim_id        TEXT UNIQUE NOT NULL,
    claim_type      TEXT NOT NULL,         -- Motor, Health, Property, Travel
    claimant_name   TEXT NOT NULL,
    policy_number   TEXT NOT NULL,
    claim_amount    NUMERIC(12, 2) NOT NULL,
    date_of_incident DATE NOT NULL,
    date_filed      DATE NOT NULL,
    status          TEXT NOT NULL DEFAULT 'Pending',  -- Pending, Under Review, Approved, Rejected, Settled
    description     TEXT NOT NULL DEFAULT '',
    documents_submitted TEXT[] DEFAULT '{}',
    location        TEXT DEFAULT '',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_claims_claim_id ON claims(claim_id);
CREATE INDEX IF NOT EXISTS idx_claims_type ON claims(claim_type);
CREATE INDEX IF NOT EXISTS idx_claims_status ON claims(status);

-- ============================================
-- 2. POLICIES — policy information
-- ============================================
CREATE TABLE IF NOT EXISTS policies (
    id              BIGSERIAL PRIMARY KEY,
    policy_number   TEXT UNIQUE NOT NULL,
    policy_type     TEXT NOT NULL,         -- Motor, Health, Property, Travel
    holder_name     TEXT NOT NULL,
    sum_insured     NUMERIC(14, 2) NOT NULL,
    premium         NUMERIC(10, 2) NOT NULL,
    start_date      DATE NOT NULL,
    end_date        DATE NOT NULL,
    status          TEXT NOT NULL DEFAULT 'Active',  -- Active, Expired, Cancelled
    terms_summary   TEXT DEFAULT '',
    exclusions      TEXT[] DEFAULT '{}',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_policies_number ON policies(policy_number);
CREATE INDEX IF NOT EXISTS idx_policies_type ON policies(policy_type);

-- ============================================
-- 3. DOCUMENTS — uploaded document metadata
-- ============================================
CREATE TABLE IF NOT EXISTS documents (
    id              BIGSERIAL PRIMARY KEY,
    claim_id        TEXT NOT NULL REFERENCES claims(claim_id) ON DELETE CASCADE,
    document_type   TEXT NOT NULL,         -- Claim Form, FIR, Hospital Bills, etc.
    file_name       TEXT DEFAULT '',
    extracted_text  TEXT DEFAULT '',
    upload_date     TIMESTAMPTZ DEFAULT NOW(),
    status          TEXT DEFAULT 'uploaded'  -- uploaded, processing, processed, failed
);

CREATE INDEX IF NOT EXISTS idx_documents_claim ON documents(claim_id);

-- ============================================
-- 4. KNOWLEDGE_CHUNKS — vector-enabled for RAG
-- ============================================
CREATE TABLE IF NOT EXISTS knowledge_chunks (
    id              BIGSERIAL PRIMARY KEY,
    source_type     TEXT NOT NULL,         -- claim, policy, settlement, guideline
    source_id       TEXT NOT NULL,         -- reference ID (e.g., claim_id, policy_number)
    chunk_text      TEXT NOT NULL,
    metadata        JSONB DEFAULT '{}',    -- flexible metadata (claim_type, amount, etc.)
    embedding       vector(768),           -- text-embedding-004 output dimension
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Vector similarity index (IVFFlat for speed)
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_embedding
    ON knowledge_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 50);

CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_source ON knowledge_chunks(source_type, source_id);

-- ============================================
-- 5. ANALYSIS_RESULTS — stored AI analysis
-- ============================================
CREATE TABLE IF NOT EXISTS analysis_results (
    id                  BIGSERIAL PRIMARY KEY,
    claim_id            TEXT NOT NULL REFERENCES claims(claim_id) ON DELETE CASCADE,
    claim_type          TEXT NOT NULL,
    claim_amount        NUMERIC(12, 2) NOT NULL,
    priority            TEXT NOT NULL,       -- LOW, MEDIUM, HIGH, CRITICAL
    priority_score      INTEGER NOT NULL,
    risk_level          TEXT NOT NULL,        -- LOW, MEDIUM, HIGH
    risk_score          INTEGER NOT NULL,
    missing_documents   TEXT[] DEFAULT '{}',
    recommended_action  TEXT DEFAULT '',
    assigned_team       TEXT DEFAULT '',
    summary             TEXT DEFAULT '',
    reasons             TEXT[] DEFAULT '{}',
    rag_context_used    JSONB DEFAULT '{}',  -- store what RAG context was used
    analysis_source     TEXT DEFAULT 'fallback',  -- 'ai_engine', 'fallback', 'gemini'
    analyzed_at         TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_analysis_claim ON analysis_results(claim_id);

-- ============================================
-- 6. SETTLEMENT_CASES — historical settlements
-- ============================================
CREATE TABLE IF NOT EXISTS settlement_cases (
    id              BIGSERIAL PRIMARY KEY,
    case_id         TEXT UNIQUE NOT NULL,
    claim_type      TEXT NOT NULL,
    claim_amount    NUMERIC(12, 2) NOT NULL,
    settled_amount  NUMERIC(12, 2) NOT NULL,
    settlement_ratio NUMERIC(5, 4) GENERATED ALWAYS AS (
        CASE WHEN claim_amount > 0 THEN settled_amount / claim_amount ELSE 0 END
    ) STORED,
    outcome         TEXT NOT NULL,          -- Approved, Partially Approved, Rejected
    duration_days   INTEGER DEFAULT 0,
    key_factors     TEXT[] DEFAULT '{}',
    description     TEXT DEFAULT '',
    settled_at      DATE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_settlements_type ON settlement_cases(claim_type);
CREATE INDEX IF NOT EXISTS idx_settlements_outcome ON settlement_cases(outcome);

-- ============================================
-- Updated-at trigger (auto-update)
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER claims_updated_at
    BEFORE UPDATE ON claims
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at();
