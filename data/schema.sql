-- ============================================================
-- AI-Enabled Claims Triage System — Supabase / PostgreSQL Schema
-- Compatible with: PostgreSQL 14+ with pgvector extension
--
-- DATA ARCHITECTURE:
--   claims             → HISTORICAL knowledge base (record_type = 'HISTORICAL_CASE')
--                        Used as RAG evidence only. NOT for direct claim lookup.
--   knowledge_chunks   → Pre-processed text chunks for pgvector semantic search
--   policies           → Policy rule documents for RAG retrieval
--   settlement_cases   → Historical settlement examples for RAG retrieval
--   test_claims        → UNSEEN test claims (never in knowledge base)
--                        Used to evaluate AI reasoning on new, unseen scenarios.
--   triage_results     → AI triage output + human officer review/override
-- ============================================================

-- Enable pgvector extension (required for semantic embeddings)
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- TABLE: claims
-- Historical and live insurance claims
-- ============================================================
CREATE TABLE IF NOT EXISTS claims (
    id                  SERIAL PRIMARY KEY,
    record_type         TEXT NOT NULL DEFAULT 'HISTORICAL_CASE'
                        CHECK (record_type = 'HISTORICAL_CASE'),
    claim_id            TEXT UNIQUE NOT NULL,
    customer_name       TEXT NOT NULL,
    claim_type          TEXT NOT NULL CHECK (claim_type IN ('Motor', 'Health', 'Property')),
    policy_id           TEXT NOT NULL,
    claim_amount        NUMERIC(12, 2) NOT NULL CHECK (claim_amount > 0),
    policy_coverage     NUMERIC(12, 2) NOT NULL CHECK (policy_coverage > 0),
    date                DATE NOT NULL,
    description         TEXT NOT NULL,
    submitted_documents JSONB NOT NULL DEFAULT '[]',
    required_documents  JSONB NOT NULL DEFAULT '[]',
    previous_claims     INTEGER NOT NULL DEFAULT 0 CHECK (previous_claims >= 0),
    location            TEXT,
    status              TEXT NOT NULL DEFAULT 'Submitted',
    priority            TEXT NOT NULL CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH')),
    priority_score      INTEGER CHECK (priority_score BETWEEN 0 AND 100),
    risk_level          TEXT NOT NULL CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
    risk_score          INTEGER CHECK (risk_score BETWEEN 0 AND 100),
    risk_flags          JSONB DEFAULT '[]',
    resolution          TEXT,
    reasoning           TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_claims_claim_type     ON claims (claim_type);
CREATE INDEX IF NOT EXISTS idx_claims_priority       ON claims (priority);
CREATE INDEX IF NOT EXISTS idx_claims_risk_level     ON claims (risk_level);
CREATE INDEX IF NOT EXISTS idx_claims_status         ON claims (status);
CREATE INDEX IF NOT EXISTS idx_claims_date           ON claims (date);
CREATE INDEX IF NOT EXISTS idx_claims_claim_amount   ON claims (claim_amount);
CREATE INDEX IF NOT EXISTS idx_claims_previous_claims ON claims (previous_claims);

-- ============================================================
-- TABLE: policies
-- Insurance policy rule documents (Motor, Health, Property)
-- ============================================================
CREATE TABLE IF NOT EXISTS policies (
    id          SERIAL PRIMARY KEY,
    document_id TEXT UNIQUE NOT NULL,
    claim_type  TEXT NOT NULL,
    title       TEXT NOT NULL,
    content     TEXT NOT NULL,
    category    TEXT NOT NULL,
    source      TEXT NOT NULL,
    applicable_to JSONB NOT NULL DEFAULT '[]',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_policies_claim_type ON policies (claim_type);
CREATE INDEX IF NOT EXISTS idx_policies_category   ON policies (category);

-- ============================================================
-- TABLE: settlement_cases
-- Historical settlement examples for RAG retrieval
-- ============================================================
CREATE TABLE IF NOT EXISTS settlement_cases (
    id                SERIAL PRIMARY KEY,
    case_id           TEXT UNIQUE NOT NULL,
    claim_type        TEXT NOT NULL CHECK (claim_type IN ('Motor', 'Health', 'Property')),
    claim_amount      NUMERIC(12, 2) NOT NULL,
    issue             TEXT NOT NULL,
    evidence          TEXT NOT NULL,
    outcome           TEXT NOT NULL,
    settlement_amount NUMERIC(12, 2),
    reasoning         TEXT NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_settlement_cases_claim_type ON settlement_cases (claim_type);
CREATE INDEX IF NOT EXISTS idx_settlement_cases_outcome    ON settlement_cases (outcome);

-- ============================================================
-- TABLE: knowledge_chunks
-- Pre-processed text chunks for RAG semantic retrieval
-- Embeddings stored as pgvector vectors (1536 dims for OpenAI ada-002,
-- or 768 dims for sentence-transformers — adjust as needed)
-- ============================================================
CREATE TABLE IF NOT EXISTS knowledge_chunks (
    id          SERIAL PRIMARY KEY,
    chunk_id    TEXT UNIQUE NOT NULL,
    content     TEXT NOT NULL,
    -- Embedding vector: 1536 dimensions for OpenAI text-embedding-ada-002
    -- Change to 768 for sentence-transformers/all-MiniLM-L6-v2
    -- Change to 3072 for text-embedding-3-large
    embedding   vector(1536),
    -- Metadata fields (also stored in flat columns for fast filtering)
    source      TEXT NOT NULL,          -- 'policies' | 'historical_claims' | 'settlement_cases'
    type        TEXT NOT NULL,          -- 'policy_rule' | 'claim_history' | 'settlement_history'
    claim_type  TEXT,                   -- 'Motor' | 'Health' | 'Property' | 'General'
    document_id TEXT,                   -- references claim_id, case_id, or document_id
    category    TEXT NOT NULL,          -- e.g. 'documentation_requirements', 'high_value_claim'
    -- Full metadata as JSONB for extensibility
    metadata    JSONB NOT NULL DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Standard B-tree indexes for metadata filtering
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_source     ON knowledge_chunks (source);
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_type       ON knowledge_chunks (type);
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_claim_type ON knowledge_chunks (claim_type);
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_category   ON knowledge_chunks (category);
CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_document_id ON knowledge_chunks (document_id);

-- IVFFlat index for approximate nearest-neighbour vector search (cosine distance)
-- For production, use HNSW for better recall: CREATE INDEX ... USING hnsw (embedding vector_cosine_ops)
-- IVFFlat requires the table to have data before building; run after seeding.
-- CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_embedding
--     ON knowledge_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 20);

-- ============================================================
-- TABLE: triage_results
-- Stores AI triage output for each claim analysis run
-- Follows the shared claim output contract
-- ============================================================
CREATE TABLE IF NOT EXISTS triage_results (
    id                  SERIAL PRIMARY KEY,
    claim_id            TEXT NOT NULL,          -- references claims.claim_id or test_claims.claim_id
    claim_type          TEXT NOT NULL,
    claim_amount        NUMERIC(12, 2) NOT NULL,
    priority            TEXT NOT NULL,
    priority_score      INTEGER,
    risk_level          TEXT NOT NULL,
    risk_score          INTEGER,
    missing_documents   JSONB NOT NULL DEFAULT '[]',
    recommended_action  TEXT NOT NULL,
    assigned_team       TEXT NOT NULL,
    summary             TEXT NOT NULL,
    reasons             JSONB NOT NULL DEFAULT '[]',
    similar_cases       JSONB NOT NULL DEFAULT '[]',   -- RAG-retrieved similar case IDs
    officer_id          TEXT,                          -- claims officer who reviewed
    officer_override    BOOLEAN NOT NULL DEFAULT FALSE,
    officer_notes       TEXT,
    final_decision      TEXT,                          -- officer's final decision if different
    analysed_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reviewed_at         TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_triage_results_claim_id  ON triage_results (claim_id);
CREATE INDEX IF NOT EXISTS idx_triage_results_priority  ON triage_results (priority);
CREATE INDEX IF NOT EXISTS idx_triage_results_risk_level ON triage_results (risk_level);

-- ============================================================
-- TABLE: test_claims
-- UNSEEN test claims — NOT in the knowledge base.
-- Used to evaluate whether the AI can reason from RAG evidence
-- about claims it has never seen before.
-- These must NEVER be inserted into knowledge_chunks.
-- ============================================================
CREATE TABLE IF NOT EXISTS test_claims (
    id                      SERIAL PRIMARY KEY,
    record_type             TEXT NOT NULL DEFAULT 'TEST_CLAIM'
                            CHECK (record_type = 'TEST_CLAIM'),
    claim_id                TEXT UNIQUE NOT NULL,
    customer_name           TEXT NOT NULL,
    claim_type              TEXT NOT NULL CHECK (claim_type IN ('Motor', 'Health', 'Property')),
    policy_id               TEXT NOT NULL,
    claim_amount            NUMERIC(12, 2) NOT NULL CHECK (claim_amount > 0),
    policy_coverage         NUMERIC(12, 2) NOT NULL CHECK (policy_coverage > 0),
    date                    DATE NOT NULL,
    description             TEXT NOT NULL,
    submitted_documents     JSONB NOT NULL DEFAULT '[]',
    required_documents_expected JSONB NOT NULL DEFAULT '[]',
    previous_claims         INTEGER NOT NULL DEFAULT 0,
    location                TEXT,
    status                  TEXT NOT NULL DEFAULT 'Submitted',
    ai_reasoning_challenge  TEXT,               -- describes what the AI must reason about
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_test_claims_claim_type ON test_claims (claim_type);

-- ============================================================
-- FUNCTION: updated_at trigger
-- Auto-updates updated_at timestamp on row modification
-- ============================================================
CREATE OR REPLACE FUNCTION trigger_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_claims_updated_at
    BEFORE UPDATE ON claims
    FOR EACH ROW EXECUTE FUNCTION trigger_set_updated_at();

-- ============================================================
-- VIEW: claim_dashboard
-- Convenience view for the dashboard — joins claims with latest triage result
-- ============================================================
CREATE OR REPLACE VIEW claim_dashboard AS
SELECT
    c.claim_id,
    c.customer_name,
    c.claim_type,
    c.claim_amount,
    c.policy_coverage,
    c.date,
    c.status,
    c.priority,
    c.priority_score,
    c.risk_level,
    c.risk_score,
    c.location,
    c.previous_claims,
    t.recommended_action,
    t.assigned_team,
    t.summary,
    t.missing_documents,
    t.reasons,
    t.officer_override,
    t.final_decision,
    t.analysed_at
FROM
    claims c
    LEFT JOIN LATERAL (
        SELECT *
        FROM triage_results
        WHERE claim_id = c.claim_id
        ORDER BY analysed_at DESC
        LIMIT 1
    ) t ON TRUE;

-- ============================================================
-- FUNCTION: semantic_search
-- Performs pgvector cosine similarity search on knowledge_chunks
-- Usage: SELECT * FROM semantic_search('[0.1, 0.2, ...]'::vector, 'Motor', 5);
-- ============================================================
CREATE OR REPLACE FUNCTION semantic_search(
    query_embedding vector(1536),
    filter_claim_type TEXT DEFAULT NULL,
    top_k INTEGER DEFAULT 5
)
RETURNS TABLE (
    chunk_id    TEXT,
    content     TEXT,
    source      TEXT,
    type        TEXT,
    claim_type  TEXT,
    document_id TEXT,
    category    TEXT,
    similarity  FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        kc.chunk_id,
        kc.content,
        kc.source,
        kc.type,
        kc.claim_type,
        kc.document_id,
        kc.category,
        1 - (kc.embedding <=> query_embedding) AS similarity
    FROM knowledge_chunks kc
    WHERE
        kc.embedding IS NOT NULL
        AND (filter_claim_type IS NULL OR kc.claim_type = filter_claim_type OR kc.claim_type = 'General')
    ORDER BY kc.embedding <=> query_embedding
    LIMIT top_k;
END;
$$ LANGUAGE plpgsql;
