# 📄 Member 4: Data & RAG Knowledge Base — Comprehensive Summary

**Project:** AI-Enabled Claims Triage and Settlement Support System  
**Role:** Member 4 — Data & RAG Knowledge Base Engineer  
**Assigned Area:** `/data`  
**Branch:** `sai` (`feature/data`)  
**Status:** Completed & Fully Validated ✅  

---

## 🎯 1. Overview & Goal

The goal of Member 4 is to build a realistic synthetic dataset and prepare a **RAG Knowledge Base** for vector similarity search in Supabase (`pgvector`). 

### Core Architectural Principle
- **Historical Data = RAG Evidence**, NOT a direct lookup table.
- The historical dataset provides contextual evidence (policy rules, past settlements, resolution rationale).
- When analyzing a claim, the AI engine retrieves relevant chunks and performs reasoning over them—it does **NOT** simply copy historical risk scores.
- **Unseen Test Claims** are stored separately to evaluate AI reasoning without knowledge leaks.

```
┌───────────────────────────────────────────────────────────┐
│                      HISTORICAL DATA                      │
│  • 15 Historical Claims    (record_type: HISTORICAL_CASE) │
│  • 13 Policy Rules         (Motor, Health, Property)      │
│  • 15 Settlement Cases     (Approved, Partial, Rejected)  │
└─────────────────────────────┬─────────────────────────────┘
                              │
                              ▼
┌───────────────────────────────────────────────────────────┐
│                    KNOWLEDGE CHUNKS                       │
│  43 Pre-processed Chunks with Vector Embeddings &         │
│  "Evidence for:" Metadata Guidance Tags                   │
└─────────────────────────────┬─────────────────────────────┘
                              │
                              ▼ (Semantic Search via pgvector)
┌───────────────────────────────────────────────────────────┐
│                   AI REASONING ENGINE                     │
└─────────────────────────────▲─────────────────────────────┘
                              │ (Evaluates Unseen Scenarios)
┌─────────────────────────────┴─────────────────────────────┐
│                    UNSEEN TEST CLAIMS                     │
│  3 Test Claims (record_type: TEST_CLAIM)                  │
│  *ISOLATED from Knowledge Base*                           │
└───────────────────────────────────────────────────────────┘
```

---

## 📦 2. Delivered Artifacts & Files

All files are located in the [`/data`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data) directory:

| File Name | Purpose & Contents | Record Count |
| :--- | :--- | :--- |
| [`claims.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/claims.json) | Historical insurance claims (`HISTORICAL_CASE`) across Motor, Health, and Property. Each contains `claim_id`, `customer_name`, `claim_type`, `policy_id`, `claim_amount`, `policy_coverage`, `date`, `description`, `submitted_documents`, `required_documents`, `previous_claims`, `location`, `status`, `priority`, `risk_level`, `resolution`, `reasoning`. | 15 claims |
| [`policies.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/policies.json) | Comprehensive policy documents covering documentation rules, escalation thresholds, total loss rules, risk triggers, network hospital rules, and AI human-governance rules. | 13 policy docs |
| [`settlement_cases.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/settlement_cases.json) | Historical settlement cases detailing the claim issue, evidence evaluated, outcome (Full, Partial, Rejected, Emergency Waiver), settlement amount, and rationale. | 15 settlement cases |
| [`knowledge_chunks.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/knowledge_chunks.json) | Semantic text chunks designed for `pgvector` embedding. Each chunk is prefixed with `POLICY RULE`, `HISTORICAL CASE`, or `HISTORICAL SETTLEMENT` and tagged with `"Evidence for:"` statements. | 43 chunks |
| [`test_claims.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/test_claims.json) | **Unseen Test Claims** (`TEST_CLAIM`). Isolated from the knowledge base to test multi-source AI reasoning on brand-new scenarios. | 3 test claims |
| [`demo_scenarios.json`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/demo_scenarios.json) | Curated demo cases matching the shared JSON output contract for UI/presentation walkthroughs. | 5 scenarios |
| [`schema.sql`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/schema.sql) | Production SQL schema for PostgreSQL + `pgvector` in Supabase. Contains 6 tables, B-tree/IVFFlat indexes, triggers, `claim_dashboard` view, and `semantic_search()` RPC. | SQL Schema |
| [`seed_supabase.py`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/seed_supabase.py) | Python seeding script. Parses all JSON files and upserts into Supabase. Includes `--dry-run` mode for offline verification. | Python Script |
| [`validate_data.py`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/validate_data.py) | Comprehensive validation tool verifying schemas, enum validity, document completeness, and strict zero-knowledge-leak rules. | Python Script |
| [`README.md`](file:///c:/Users/SRI%20SAI%20CHARAN/OneDrive/Desktop/ai%20claims/AI-enabled-claims-triage/data/README.md) | Technical integration documentation for AI Engine, Backend, and Frontend teammates. | Markdown Guide |

---

## 📊 3. Detailed Data Breakdown

### A. Historical Claims (`claims.json`)
- **Motor Claims (6):** Scratches/dents, windshield crack, side-collision, highway total loss, severe accident with personal injuries, vehicle theft scenario.
- **Health Claims (5):** Appendectomy, dental root canal, knee replacement, emergency cardiac surgery, rare spinal condition at non-network hospital.
- **Property Claims (4):** Burst pipe water damage, short circuit fire, cyclone roof damage, major civic flood inundation.
- **Priority Breakdown:** 5 LOW, 5 MEDIUM, 5 HIGH (2 High-Risk scenarios).

### B. Unseen Test Claims (`test_claims.json`)
1. **`TCLAIM-001` (Motor):** Two-wheeler collision with stationary vehicle. Involves non-empanelled mechanic estimate, pillion passenger injury, and missing third-party statement.
2. **`TCLAIM-002` (Health):** Planned bariatric surgery with co-morbidities. Involves special procedure endorsement checks and second medical opinion requirements.
3. **`TCLAIM-003` (Property):** Monsoon rain-leak ceiling collapse affecting home office equipment. Involves rain-leak vs flood distinction, electronics sub-limits, and non-covered co-working space rental requests.

---

## 🗄️ 4. Supabase Database Schema (`schema.sql`)

```sql
-- Core Tables Created
1. claims           (HISTORICAL_CASE records)
2. policies         (Policy rule documents)
3. settlement_cases (Historical settlement examples)
4. knowledge_chunks (Vector search table with vector(1536) embedding column)
5. test_claims      (Isolated UNSEEN test claims)
6. triage_results   (AI analysis outputs & officer review overrides)

-- Key Stored Procedure
semantic_search(query_embedding, filter_claim_type, top_k)
-- Performs cosine similarity search over vector(1536) embeddings
```

---

## 🧪 5. Validation & Execution

### Run Validation:
```powershell
python data/validate_data.py
```
**Output:** `ALL VALIDATIONS PASSED` ✅  
- Checked 15 claims, 13 policies, 15 settlements, 43 knowledge chunks, 3 test claims.
- **Isolation Check:** Passed (0 test claim IDs present in knowledge base).

### Test Seeding (Dry-Run):
```powershell
python data/seed_supabase.py --dry-run
```
**Output:** `[DRY RUN] All rows are valid. Ready to seed.` ✅

---

## 🛡️ 6. Ethical & Responsible AI Compliance
- 100% synthetic data—no real PII.
- No customer is declared fraudulent. High-risk scenarios use neutral terminology: *"Potential risk indicators detected; manual investigation recommended."*
- Mandatory human officer review rules built into policy documents (`POL-GEN-RULES-001`).
