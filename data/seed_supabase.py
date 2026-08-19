"""
Supabase Seed Script — AI-Enabled Claims Triage System
======================================================
Reads all JSON data files and inserts them into Supabase via the REST API.

Usage:
    pip install supabase python-dotenv
    Set SUPABASE_URL and SUPABASE_KEY in .env (or environment variables)
    python data/seed_supabase.py

For local testing without Supabase, run:
    python data/seed_supabase.py --dry-run

The script also generates knowledge_chunks with placeholder embeddings
(zero vectors). In production, replace generate_embedding() with a real
call to the OpenAI or sentence-transformers embedding API.
"""

import json
import os
import sys
import argparse
from pathlib import Path

# ── Configuration ──────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent

# ── Argument Parsing ───────────────────────────────────────────────────────────
parser = argparse.ArgumentParser(description="Seed Supabase with claims triage data.")
parser.add_argument("--dry-run", action="store_true",
                    help="Print data that would be inserted without calling Supabase.")
args = parser.parse_args()

DRY_RUN = args.dry_run

# ── Load JSON Data ──────────────────────────────────────────────────────────────
def load_json(filename):
    path = DATA_DIR / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

claims_data       = load_json("claims.json")
policies_data     = load_json("policies.json")
settlements_data  = load_json("settlement_cases.json")
chunks_data       = load_json("knowledge_chunks.json")
test_claims_raw   = load_json("test_claims.json")
test_claims_data  = test_claims_raw.get("test_claims", [])

# ── Embedding Stub ─────────────────────────────────────────────────────────────
EMBEDDING_DIM = 1536  # OpenAI ada-002 dimension

def generate_embedding(text: str) -> list[float]:
    """
    STUB: Returns a zero vector.
    Replace this function with a real embedding call, e.g.:

    OpenAI:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        response = client.embeddings.create(model="text-embedding-ada-002", input=text)
        return response.data[0].embedding

    HuggingFace (sentence-transformers):
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("all-MiniLM-L6-v2")  # dim=384, adjust EMBEDDING_DIM
        return model.encode(text).tolist()
    """
    return [0.0] * EMBEDDING_DIM

# ── Dry Run Helpers ─────────────────────────────────────────────────────────────
def dry_print(table, rows):
    print(f"\n[DRY RUN] Would insert {len(rows)} rows into '{table}':")
    for r in rows[:2]:
        print(f"  {json.dumps({k: str(v)[:60] for k, v in r.items()}, ensure_ascii=False)}")
    if len(rows) > 2:
        print(f"  ... and {len(rows) - 2} more rows.")

# ── Prepare Rows ───────────────────────────────────────────────────────────────

# 1. Claims
claim_rows = []
for c in claims_data:
    row = {
        "record_type":         c.get("record_type", "HISTORICAL_CASE"),
        "claim_id":            c["claim_id"],
        "customer_name":       c["customer_name"],
        "claim_type":          c["claim_type"],
        "policy_id":           c["policy_id"],
        "claim_amount":        c["claim_amount"],
        "policy_coverage":     c["policy_coverage"],
        "date":                c["date"],
        "description":         c["description"],
        "submitted_documents": json.dumps(c["submitted_documents"]),
        "required_documents":  json.dumps(c["required_documents"]),
        "previous_claims":     c["previous_claims"],
        "location":            c.get("location"),
        "status":              c["status"],
        "priority":            c["priority"],
        "priority_score":      c.get("priority_score"),
        "risk_level":          c["risk_level"],
        "risk_score":          c.get("risk_score"),
        "risk_flags":          json.dumps(c.get("risk_flags", [])),
        "resolution":          c.get("resolution"),
        "reasoning":           c.get("reasoning"),
    }
    claim_rows.append(row)

# 2. Policies
policy_rows = []
for p in policies_data:
    row = {
        "document_id":   p["document_id"],
        "claim_type":    p["claim_type"],
        "title":         p["title"],
        "content":       p["content"],
        "category":      p["category"],
        "source":        p["source"],
        "applicable_to": json.dumps(p["applicable_to"]),
    }
    policy_rows.append(row)

# 3. Settlement Cases
settlement_rows = []
for s in settlements_data:
    row = {
        "case_id":          s["case_id"],
        "claim_type":       s["claim_type"],
        "claim_amount":     s["claim_amount"],
        "issue":            s["issue"],
        "evidence":         s["evidence"],
        "outcome":          s["outcome"],
        "settlement_amount": s.get("settlement_amount"),
        "reasoning":        s["reasoning"],
    }
    settlement_rows.append(row)

# 4. Knowledge Chunks (with embeddings)
chunk_rows = []
for ch in chunks_data:
    embedding = generate_embedding(ch["content"])
    row = {
        "chunk_id":    ch["chunk_id"],
        "content":     ch["content"],
        "embedding":   embedding,   # stored as vector in pgvector
        "source":      ch["source"],
        "type":        ch["type"],
        "claim_type":  ch.get("claim_type"),
        "document_id": ch.get("document_id"),
        "category":    ch["category"],
        "metadata":    json.dumps({
            "source":      ch["source"],
            "type":        ch["type"],
            "claim_type":  ch.get("claim_type"),
            "document_id": ch.get("document_id"),
            "category":    ch["category"],
        }),
    }
    chunk_rows.append(row)

# 5. Test Claims (SEPARATE from knowledge base — never in knowledge_chunks)
test_claim_rows = []
for tc in test_claims_data:
    row = {
        "record_type":             tc.get("record_type", "TEST_CLAIM"),
        "claim_id":                tc["claim_id"],
        "customer_name":           tc["customer_name"],
        "claim_type":              tc["claim_type"],
        "policy_id":               tc["policy_id"],
        "claim_amount":            tc["claim_amount"],
        "policy_coverage":         tc["policy_coverage"],
        "date":                    tc["date"],
        "description":             tc["description"],
        "submitted_documents":     json.dumps(tc["submitted_documents"]),
        "required_documents_expected": json.dumps(tc.get("required_documents_expected", [])),
        "previous_claims":         tc.get("previous_claims", 0),
        "location":                tc.get("location"),
        "status":                  tc.get("status", "Submitted"),
        "ai_reasoning_challenge":  tc.get("ai_reasoning_challenge"),
    }
    test_claim_rows.append(row)

# ── Execute Seed ───────────────────────────────────────────────────────────────
if DRY_RUN:
    dry_print("claims",           claim_rows)
    dry_print("policies",         policy_rows)
    dry_print("settlement_cases", settlement_rows)
    dry_print("knowledge_chunks", chunk_rows)
    dry_print("test_claims",      test_claim_rows)
    print(f"\n[DRY RUN] Total rows prepared:")
    print(f"  claims (HISTORICAL):  {len(claim_rows)}")
    print(f"  policies:             {len(policy_rows)}")
    print(f"  settlement_cases:     {len(settlement_rows)}")
    print(f"  knowledge_chunks:     {len(chunk_rows)}")
    print(f"  test_claims (UNSEEN): {len(test_claim_rows)}")
    print(f"\n[DRY RUN] NOTE: test_claims are SEPARATE from the knowledge base.")
    print(f"[DRY RUN] They go into 'test_claims' table, NOT 'claims' or 'knowledge_chunks'.")
    print("\n[DRY RUN] All rows are valid. Ready to seed.")
    sys.exit(0)

# ── Real Supabase Insertion ─────────────────────────────────────────────────────
try:
    from supabase import create_client, Client
    from dotenv import load_dotenv
except ImportError:
    print("ERROR: Required packages not installed.")
    print("Run: pip install supabase python-dotenv")
    sys.exit(1)

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set in .env or environment.")
    sys.exit(1)

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def insert_rows(table: str, rows: list[dict], label: str):
    print(f"Inserting {len(rows)} rows into '{table}' ...", end=" ")
    try:
        result = supabase.table(table).upsert(rows).execute()
        print(f"OK ({len(result.data)} rows)")
    except Exception as e:
        print(f"ERROR: {e}")
        raise

insert_rows("claims",           claim_rows,      "historical claims")
insert_rows("policies",         policy_rows,     "policies")
insert_rows("settlement_cases", settlement_rows, "settlement cases")
insert_rows("knowledge_chunks", chunk_rows,      "knowledge chunks")
insert_rows("test_claims",      test_claim_rows, "test claims (UNSEEN)")

print("\nSeed complete.")
print(f"  claims (HISTORICAL):  {len(claim_rows)}")
print(f"  policies:             {len(policy_rows)}")
print(f"  settlement_cases:     {len(settlement_rows)}")
print(f"  knowledge_chunks:     {len(chunk_rows)}")
print(f"  test_claims (UNSEEN): {len(test_claim_rows)}")
print("\nIMPORTANT:")
print("  1. Embeddings are zero-vectors (stub). Replace generate_embedding() for real search.")
print("  2. test_claims are in their OWN table — NOT in claims or knowledge_chunks.")
print("  3. The AI must use RAG from knowledge_chunks to reason about test_claims, not lookup.")
