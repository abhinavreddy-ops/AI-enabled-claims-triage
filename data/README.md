# 📦 Data & RAG Knowledge Base

> **Owner:** Member 4 — Data Agent  
> **Branch:** `sai` → `feature/data`  
> **Scope:** `/data` directory only

Synthetic insurance claims data and RAG knowledge base for the **AI-Enabled Claims Triage and Settlement Support System**.

---

## 🏗️ Architecture

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  claims.json     │    │  policies.json   │    │ settlement_cases │
│  15 HISTORICAL   │    │  13 policy rules │    │  15 settlements  │
│  CASES           │    │                  │    │                  │
└────────┬─────────┘    └────────┬─────────┘    └────────┬─────────┘
         │                       │                       │
         └───────────┬───────────┴───────────────────────┘
                     ▼
        ┌────────────────────────┐
        │  knowledge_chunks.json │
        │  43 RAG-ready chunks   │
        │  with metadata         │
        └────────────┬───────────┘
                     ▼
        ┌────────────────────────┐
        │  Supabase + pgvector   │
        │  Semantic Search       │
        └────────────┬───────────┘
                     ▼
        ┌────────────────────────┐
        │  AI Reasoning Engine   │◄──── Retrieves evidence, reasons
        └────────────┬───────────┘      over it — does NOT copy answers
                     ▲
                     │
        ┌────────────────────────┐
        │  test_claims.json      │
        │  3 UNSEEN test claims  │  ◄── NEVER in knowledge base
        └────────────────────────┘
```

> ⚠️ **The historical data is evidence for RAG — not a lookup table.**  
> The AI must reason from retrieved chunks, not find a matching claim and copy its risk score.

---

## 📁 Files

| File | Records | Description |
|------|---------|-------------|
| `claims.json` | 15 | Historical claims (`record_type: HISTORICAL_CASE`) with outcomes, resolution, and reasoning |
| `policies.json` | 13 | Policy rule documents for Motor, Health, Property, and General AI governance |
| `settlement_cases.json` | 15 | Historical settlement cases with outcomes (approved, partial, rejected, investigated) |
| `knowledge_chunks.json` | 43 | Pre-processed RAG text chunks with metadata for pgvector semantic search |
| `test_claims.json` | 3 | Unseen test claims (`record_type: TEST_CLAIM`) — NOT in the knowledge base |
| `demo_scenarios.json` | 5 | Curated demo walkthrough scenarios for the hackathon presentation |
| `schema.sql` | 6 tables | PostgreSQL + pgvector schema for Supabase |
| `seed_supabase.py` | — | Seed script with `--dry-run` mode |
| `validate_data.py` | — | Full validation suite with knowledge-leak isolation checks |

---

## 🔧 Quick Start

### Validate all data
```bash
python data/validate_data.py
```

### Test seed (no Supabase needed)
```bash
python data/seed_supabase.py --dry-run
```

### Seed into Supabase
```bash
pip install supabase python-dotenv

# Create .env file with:
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_KEY=your-anon-key

# First run schema.sql in the Supabase SQL editor, then:
python data/seed_supabase.py
```

---

## 📊 Data Distribution

### Claims (`claims.json`)

| Priority | Count | Risk Levels |
|----------|-------|-------------|
| LOW | 5 | All LOW risk |
| MEDIUM | 5 | LOW / MEDIUM risk |
| HIGH | 3 | MEDIUM / LOW risk |
| HIGH + HIGH risk | 2 | HIGH risk — potential risk indicators |

**Claim Types:** Motor (6), Health (5), Property (4)

### Settlements (`settlement_cases.json`)

| Outcome | Count |
|---------|-------|
| Approved — Full | 6 |
| Approved — Partial | 4 |
| Approved — After Investigation | 2 |
| Rejected | 2 |
| Emergency Waiver | 1 |

### Knowledge Chunks (`knowledge_chunks.json`)

| Source | Count | Content Prefix |
|--------|-------|----------------|
| Policy rules | 13 | `POLICY RULE — ...` |
| Historical claims | 15 | `HISTORICAL CASE CLM-XXXX — ...` |
| Settlement cases | 15 | `HISTORICAL SETTLEMENT SETTLE-XXX — ...` |

Each chunk includes an **"Evidence for:"** statement at the end, guiding the AI on what principle the chunk demonstrates.

---

## 🧪 Test Claims (`test_claims.json`)

Three claims designed to require **multi-source reasoning** — no single historical case is an exact match:

| ID | Type | Scenario | Reasoning Challenge |
|----|------|----------|---------------------|
| `TCLAIM-001` | Motor | Motorcycle accident, pillion injury, non-authorised mechanic | Non-empanelled rate + injury escalation + medical certificate rule + third-party statement |
| `TCLAIM-002` | Health | Planned bariatric surgery, special procedure | Special procedure endorsement + second opinion rule + scope mismatch with pre-auth |
| `TCLAIM-003` | Property | Rain-leak roof damage + electronics + co-working request | Rain ≠ flood (different docs) + electronics sub-limit + co-working NOT covered |

> ⚠️ **These must NEVER be inserted into `claims`, `knowledge_chunks`, or any RAG table.**

---

## 🗄️ Database Schema (`schema.sql`)

| Table | Purpose |
|-------|---------|
| `claims` | Historical cases (`CHECK: record_type = 'HISTORICAL_CASE'`) |
| `policies` | Policy rule documents |
| `settlement_cases` | Historical settlement outcomes |
| `knowledge_chunks` | RAG chunks with `vector(1536)` for pgvector cosine search |
| `triage_results` | AI triage output + human officer review/override |
| `test_claims` | Unseen test claims (`CHECK: record_type = 'TEST_CLAIM'`) |

**Key features:**
- `semantic_search()` — pgvector cosine similarity function with optional claim_type filter
- `claim_dashboard` — view joining claims with their latest triage result
- Auto `updated_at` trigger on claims
- IVFFlat index stub (enable after seeding)

---

## 🔌 Integration Notes for Other Agents

### For the AI Engine agent:
- Load `knowledge_chunks.json` → embed `content` field → store in `knowledge_chunks` table
- Call `semantic_search(embedding, 'Motor', 5)` to retrieve top-5 relevant chunks
- Each chunk's metadata (`source`, `type`, `claim_type`, `category`) enables filtered retrieval
- Example queries the system should support:
  - *"Find similar high-value motor claims"* → filter `claim_type=Motor`
  - *"What documents are required for a motor accident?"* → filter `category=documentation_requirements`
  - *"Find historical cases with risk indicators"* → filter `category=potential_risk_indicators`

### For the Backend agent:
- Run `schema.sql` in Supabase SQL editor first
- Then run `python data/seed_supabase.py` to populate all tables
- Test claims go into `test_claims` table (separate from `claims`)

### For the Frontend agent:
- Demo scenarios in `demo_scenarios.json` include `expected_ai_output` following the shared JSON contract
- Can be used to build demo walkthrough UI

### Embeddings:
- Current: zero-vector stubs (dim=1536 for OpenAI `text-embedding-ada-002`)
- Replace `generate_embedding()` in `seed_supabase.py` with real embedding call
- If using `sentence-transformers/all-MiniLM-L6-v2` (dim=384), update `vector(1536)` → `vector(384)` in `schema.sql`

---

## ⚖️ Ethical Design

- All data is **synthetic** — no real people's information
- No person is labelled as fraudulent or criminal
- Risk scenarios use: *"Potential risk indicators detected; manual investigation recommended"*
- AI recommendations are **advisory only** — human officer makes the final decision
- All AI overrides must be documented

---

## ✅ Validation Status

```
python data/validate_data.py        → ALL VALIDATIONS PASSED ✅
python data/seed_supabase.py --dry-run → All rows valid ✅
Knowledge-leak isolation check       → PASSED ✅
```

---

## 📦 Dependencies

| Package | Required For | Install |
|---------|-------------|---------|
| Python 3.10+ | Validation & seeding | — |
| `supabase` | Real Supabase seeding only | `pip install supabase` |
| `python-dotenv` | Loading .env credentials | `pip install python-dotenv` |

No dependencies for the JSON data files themselves.
