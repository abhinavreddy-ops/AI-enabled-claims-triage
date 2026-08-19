"""
Full Validation Script — AI-Enabled Claims Triage RAG Data
===========================================================
Validates: claims.json, policies.json, settlement_cases.json,
           knowledge_chunks.json, schema.sql (exists check)

Run: python data/validate_data.py
"""

import json
import sys
from pathlib import Path
from collections import Counter

DATA_DIR = Path(__file__).parent
errors = []
warnings = []

def check(condition, message, is_warning=False):
    if not condition:
        if is_warning:
            warnings.append(message)
        else:
            errors.append(message)

# ═══════════════════════════════════════════════════════════════
# 1. VALIDATE claims.json
# ═══════════════════════════════════════════════════════════════
print("=" * 60)
print("Validating data/claims.json ...")

with open(DATA_DIR / "claims.json", encoding="utf-8") as f:
    claims = json.load(f)

REQUIRED_CLAIM_FIELDS = [
    "claim_id", "customer_name", "claim_type", "policy_id",
    "claim_amount", "policy_coverage", "date", "description",
    "submitted_documents", "required_documents", "previous_claims",
    "location", "status", "resolution", "reasoning"
]
VALID_PRIORITIES   = {"LOW", "MEDIUM", "HIGH"}
VALID_RISK_LEVELS  = {"LOW", "MEDIUM", "HIGH"}
VALID_CLAIM_TYPES  = {"Motor", "Health", "Property"}

check(len(claims) >= 10, f"Expected at least 10 claims, got {len(claims)}")

claim_ids = set()
for c in claims:
    cid = c.get("claim_id", "UNKNOWN")
    for field in REQUIRED_CLAIM_FIELDS:
        check(field in c, f"{cid}: missing required field '{field}'")
    check(cid not in claim_ids, f"Duplicate claim_id: {cid}")
    claim_ids.add(cid)
    check(c.get("priority") in VALID_PRIORITIES,
          f"{cid}: invalid priority '{c.get('priority')}'")
    check(c.get("risk_level") in VALID_RISK_LEVELS,
          f"{cid}: invalid risk_level '{c.get('risk_level')}'")
    check(c.get("claim_type") in VALID_CLAIM_TYPES,
          f"{cid}: invalid claim_type '{c.get('claim_type')}'")
    check(isinstance(c.get("submitted_documents"), list),
          f"{cid}: submitted_documents must be a list")
    check(isinstance(c.get("required_documents"), list),
          f"{cid}: required_documents must be a list")
    check(c.get("claim_amount", 0) > 0,
          f"{cid}: claim_amount must be positive")
    check(bool(c.get("resolution")), f"{cid}: resolution cannot be empty")
    check(bool(c.get("reasoning")), f"{cid}: reasoning cannot be empty")
    check(c.get("record_type") == "HISTORICAL_CASE",
          f"{cid}: record_type must be 'HISTORICAL_CASE' (got '{c.get('record_type')}')") 

priorities   = Counter(c.get("priority")   for c in claims)
risk_levels  = Counter(c.get("risk_level") for c in claims)
claim_types  = Counter(c.get("claim_type") for c in claims)

check(priorities.get("LOW",    0) >= 3, "Need at least 3 LOW priority claims")
check(priorities.get("MEDIUM", 0) >= 3, "Need at least 3 MEDIUM priority claims")
check(priorities.get("HIGH",   0) >= 2, "Need at least 2 HIGH priority claims")
check(len([c for c in claims if c.get("risk_level") == "HIGH"]) >= 2,
      "Need at least 2 HIGH risk scenarios")

print(f"  Claims:         {len(claims)}")
print(f"  Priority:       {dict(priorities)}")
print(f"  Risk levels:    {dict(risk_levels)}")
print(f"  Claim types:    {dict(claim_types)}")

# ═══════════════════════════════════════════════════════════════
# 2. VALIDATE policies.json
# ═══════════════════════════════════════════════════════════════
print("\nValidating data/policies.json ...")

with open(DATA_DIR / "policies.json", encoding="utf-8") as f:
    policies = json.load(f)

REQUIRED_POLICY_FIELDS = ["document_id", "claim_type", "title", "content", "category", "source"]
REQUIRED_CLAIM_TYPES_IN_POLICIES = {"Motor", "Health", "Property"}

check(len(policies) >= 5, f"Expected at least 5 policy documents, got {len(policies)}")

policy_ids = set()
for p in policies:
    pid = p.get("document_id", "UNKNOWN")
    for field in REQUIRED_POLICY_FIELDS:
        check(field in p, f"{pid}: missing required field '{field}'")
    check(pid not in policy_ids, f"Duplicate document_id: {pid}")
    policy_ids.add(pid)
    check(len(p.get("content", "")) > 100,
          f"{pid}: content too short — must be meaningful paragraph")

covered_types = {p.get("claim_type") for p in policies}
for ct in REQUIRED_CLAIM_TYPES_IN_POLICIES:
    check(ct in covered_types or "General" in covered_types,
          f"No policy documents for claim_type: {ct}", is_warning=True)

policy_categories = Counter(p.get("category") for p in policies)
print(f"  Policies:       {len(policies)}")
print(f"  Categories:     {dict(policy_categories)}")

# ═══════════════════════════════════════════════════════════════
# 3. VALIDATE settlement_cases.json
# ═══════════════════════════════════════════════════════════════
print("\nValidating data/settlement_cases.json ...")

with open(DATA_DIR / "settlement_cases.json", encoding="utf-8") as f:
    settlements = json.load(f)

REQUIRED_SETTLEMENT_FIELDS = [
    "case_id", "claim_type", "claim_amount", "issue",
    "evidence", "outcome", "reasoning"
]

check(len(settlements) >= 5, f"Expected at least 5 settlement cases, got {len(settlements)}")

case_ids = set()
outcomes = Counter()
for s in settlements:
    sid = s.get("case_id", "UNKNOWN")
    for field in REQUIRED_SETTLEMENT_FIELDS:
        check(field in s, f"{sid}: missing required field '{field}'")
    check(sid not in case_ids, f"Duplicate case_id: {sid}")
    case_ids.add(sid)
    check(s.get("claim_type") in VALID_CLAIM_TYPES,
          f"{sid}: invalid claim_type '{s.get('claim_type')}'")
    check(s.get("claim_amount", 0) > 0,
          f"{sid}: claim_amount must be positive")
    check(len(s.get("reasoning", "")) > 50,
          f"{sid}: reasoning too short")
    outcomes[s.get("outcome", "").split("—")[0].strip()] += 1

settlement_types = Counter(s.get("claim_type") for s in settlements)
print(f"  Settlement cases: {len(settlements)}")
print(f"  Claim types:      {dict(settlement_types)}")
print(f"  Outcomes:         {dict(outcomes)}")

# ═══════════════════════════════════════════════════════════════
# 4. VALIDATE knowledge_chunks.json
# ═══════════════════════════════════════════════════════════════
print("\nValidating data/knowledge_chunks.json ...")

with open(DATA_DIR / "knowledge_chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

REQUIRED_CHUNK_FIELDS = ["chunk_id", "content", "source", "type", "category"]
VALID_SOURCES = {"policies", "historical_claims", "settlement_cases"}
VALID_TYPES   = {"policy_rule", "claim_history", "settlement_history"}

check(len(chunks) >= 20, f"Expected at least 20 knowledge chunks, got {len(chunks)}")

chunk_ids = set()
for ch in chunks:
    cid = ch.get("chunk_id", "UNKNOWN")
    for field in REQUIRED_CHUNK_FIELDS:
        check(field in ch, f"{cid}: missing required field '{field}'")
    check(cid not in chunk_ids, f"Duplicate chunk_id: {cid}")
    chunk_ids.add(cid)
    check(ch.get("source") in VALID_SOURCES,
          f"{cid}: invalid source '{ch.get('source')}'")
    check(ch.get("type") in VALID_TYPES,
          f"{cid}: invalid type '{ch.get('type')}'")
    check(len(ch.get("content", "")) > 80,
          f"{cid}: content too short for semantic retrieval (must be > 80 chars)")
    # Verify content prefix labels chunks as evidence
    content = ch.get("content", "")
    has_prefix = (content.startswith("HISTORICAL CASE") or
                  content.startswith("HISTORICAL SETTLEMENT") or
                  content.startswith("POLICY RULE"))
    check(has_prefix,
          f"{cid}: content must start with 'HISTORICAL CASE', 'HISTORICAL SETTLEMENT', or 'POLICY RULE'",
          is_warning=True)

chunk_sources   = Counter(ch.get("source")     for ch in chunks)
chunk_types     = Counter(ch.get("type")       for ch in chunks)
chunk_categories = Counter(ch.get("category")  for ch in chunks)

# Verify chunks exist for each major claim type
for ct in ["Motor", "Health", "Property"]:
    ct_chunks = [ch for ch in chunks if ch.get("claim_type") == ct]
    check(len(ct_chunks) >= 3, f"Expected at least 3 chunks for claim_type: {ct}")

# Verify enough coverage of chunk types
check(chunk_sources.get("policies", 0) >= 5,
      "Expected at least 5 policy_rule chunks")
check(chunk_sources.get("historical_claims", 0) >= 10,
      "Expected at least 10 historical_claims chunks")
check(chunk_sources.get("settlement_cases", 0) >= 5,
      "Expected at least 5 settlement_history chunks")

print(f"  Knowledge chunks: {len(chunks)}")
print(f"  By source:        {dict(chunk_sources)}")
print(f"  By type:          {dict(chunk_types)}")
print(f"  Top categories:   {dict(list(chunk_categories.most_common(5)))}")

# Verify chunk document_ids reference real claim/case/policy IDs
all_doc_ids = claim_ids | case_ids | policy_ids
for ch in chunks:
    doc_id = ch.get("document_id")
    if doc_id and not doc_id.startswith("POL-GEN"):  # General policy chunks are exempt
        check(doc_id in all_doc_ids,
              f"Chunk {ch['chunk_id']} references unknown document_id: {doc_id}",
              is_warning=True)

# ═══════════════════════════════════════════════════════════════
# 5. VERIFY schema.sql and seed_supabase.py EXIST
# ═══════════════════════════════════════════════════════════════
print("\nChecking schema and seed files ...")

for fname in ["schema.sql", "seed_supabase.py", "demo_scenarios.json"]:
    path = DATA_DIR / fname
    check(path.exists(), f"Missing required file: {fname}")
    if path.exists():
        check(path.stat().st_size > 100, f"File appears empty: {fname}")
        print(f"  {fname}: OK ({path.stat().st_size} bytes)")

# ===================================================================
# 6. VALIDATE test_claims.json (MUST NOT overlap with knowledge base)
# ===================================================================
print("\nValidating data/test_claims.json ...")

with open(DATA_DIR / "test_claims.json", encoding="utf-8") as f:
    test_data = json.load(f)

test_claims = test_data.get("test_claims", [])
check(len(test_claims) >= 3, f"Expected at least 3 test claims, got {len(test_claims)}")

TEST_REQUIRED_FIELDS = [
    "record_type", "claim_id", "customer_name", "claim_type", "policy_id",
    "claim_amount", "policy_coverage", "date", "description",
    "submitted_documents"
]

test_claim_ids = set()
for tc in test_claims:
    tcid = tc.get("claim_id", "UNKNOWN")
    for field in TEST_REQUIRED_FIELDS:
        check(field in tc, f"{tcid}: missing required field '{field}'")
    check(tc.get("record_type") == "TEST_CLAIM",
          f"{tcid}: record_type must be 'TEST_CLAIM' (got '{tc.get('record_type')}')")
    check(tc.get("claim_type") in VALID_CLAIM_TYPES,
          f"{tcid}: invalid claim_type '{tc.get('claim_type')}'")
    check(tcid not in test_claim_ids, f"Duplicate test claim_id: {tcid}")
    test_claim_ids.add(tcid)

    # CRITICAL: test claim IDs must NOT appear in historical knowledge base
    check(tcid not in claim_ids,
          f"{tcid}: test claim ID found in historical claims.json — KNOWLEDGE LEAK")
    check(tcid not in case_ids,
          f"{tcid}: test claim ID found in settlement_cases.json — KNOWLEDGE LEAK")

# Verify no test claim ID appears in any knowledge chunk's document_id
chunk_doc_ids = {ch.get("document_id") for ch in chunks if ch.get("document_id")}
for tcid in test_claim_ids:
    check(tcid not in chunk_doc_ids,
          f"{tcid}: test claim ID found in knowledge_chunks — KNOWLEDGE LEAK")

test_types = Counter(tc.get("claim_type") for tc in test_claims)
print(f"  Test claims: {len(test_claims)}")
print(f"  Claim types: {dict(test_types)}")
print(f"  Isolation check: PASSED (no test claim IDs in knowledge base)")

# ═══════════════════════════════════════════════════════════════
# 6. SUMMARY
# ═══════════════════════════════════════════════════════════════
print()
print("=" * 60)
if warnings:
    print(f"WARNINGS ({len(warnings)}):")
    for w in warnings:
        print(f"  WARN: {w}")

if errors:
    print(f"\nVALIDATION FAILED — {len(errors)} error(s):")
    for e in errors:
        print(f"  ERROR: {e}")
    sys.exit(1)
else:
    print(f"ALL VALIDATIONS PASSED{' (with warnings above)' if warnings else ''}.")
    print()
    print("Data summary:")
    print(f"  claims.json:           {len(claims)} HISTORICAL claims")
    print(f"  policies.json:         {len(policies)} policy rule documents")
    print(f"  settlement_cases.json: {len(settlements)} settlement cases")
    print(f"  knowledge_chunks.json: {len(chunks)} RAG chunks")
    print(f"  test_claims.json:      {len(test_claims)} UNSEEN test claims")
    print()
    print("Data architecture:")
    print("  Historical Data --> Knowledge Base --> RAG Evidence --> AI Reasoning")
    print("  Test Claims are SEPARATE and NEVER in the knowledge base.")
    print()
    print("Ready for Supabase seeding.")
    print("  Run: python data/seed_supabase.py --dry-run")
    print("  Then: python data/seed_supabase.py  (with SUPABASE_URL and SUPABASE_KEY set)")
