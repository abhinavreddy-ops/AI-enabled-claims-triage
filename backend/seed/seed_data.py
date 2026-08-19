"""
Seed script — populates Supabase database with initial sample data for claims, policies,
settlements, documents, and vector knowledge_chunks.
Run: python -m seed.seed_data
"""

import os
import sys
from pathlib import Path

# Add backend directory to path
backend_path = Path(__file__).resolve().parent.parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from database.supabase_client import get_supabase, is_connected
from services.embedding_service import generate_embedding

# Sample Policies
SAMPLE_POLICIES = [
    {
        "policy_number": "POL-MV-2025-4421",
        "policy_type": "Motor",
        "holder_name": "Rajesh Kumar",
        "sum_insured": 800000,
        "premium": 18000,
        "start_date": "2025-01-01",
        "end_date": "2026-12-31",
        "status": "Active",
        "terms_summary": "Comprehensive motor insurance covering third-party liability, personal accident, and vehicle damage. FIR required for theft or severe collision.",
        "exclusions": ["Drunk driving", "Unlicensed driver", "Wear and tear"],
    },
    {
        "policy_number": "POL-HL-2025-7892",
        "policy_type": "Health",
        "holder_name": "Priya Sharma",
        "sum_insured": 500000,
        "premium": 15000,
        "start_date": "2025-03-15",
        "end_date": "2026-03-14",
        "status": "Active",
        "terms_summary": "Family floater health insurance with cashless ICU and emergency hospitalization coverage.",
        "exclusions": ["Pre-existing conditions within first 2 years", "Cosmetic surgery"],
    },
    {
        "policy_number": "POL-PR-2025-5567",
        "policy_type": "Property",
        "holder_name": "Sunita Reddy",
        "sum_insured": 5000000,
        "premium": 45000,
        "start_date": "2025-05-01",
        "end_date": "2026-04-30",
        "status": "Active",
        "terms_summary": "Commercial property protection covering fire, flood, storm, and burglary.",
        "exclusions": ["Wilful damage", "War risk"],
    },
]

# Sample Settlement Cases
SAMPLE_SETTLEMENTS = [
    {
        "case_id": "SET-2025-001",
        "claim_type": "Motor",
        "claim_amount": 300000,
        "settled_amount": 270000,
        "outcome": "Approved",
        "duration_days": 12,
        "key_factors": ["FIR submitted", "Valid repair estimate", "Inspector verified"],
        "description": "Front collision on highway. Full documentation provided.",
        "settled_at": "2025-11-10",
    },
    {
        "case_id": "SET-2025-002",
        "claim_type": "Health",
        "claim_amount": 400000,
        "settled_amount": 0,
        "outcome": "Rejected",
        "duration_days": 5,
        "key_factors": ["Pre-existing condition undisclosed", "Missing diagnostic test results"],
        "description": "Elective surgery claimed as emergency hospitalization.",
        "settled_at": "2025-12-01",
    },
]


def seed_database():
    """Seed Supabase tables with initial data."""
    if not is_connected():
        print("❌ Cannot seed: Supabase is not connected. Check SUPABASE_URL and SUPABASE_KEY in .env.")
        return

    supabase = get_supabase()
    if not supabase:
        return

    print("🌱 Starting database seed...")

    # 1. Seed Policies
    try:
        supabase.table("policies").upsert(SAMPLE_POLICIES, on_conflict="policy_number").execute()
        print(f"✓ Seeded {len(SAMPLE_POLICIES)} policies")
    except Exception as e:
        print(f"⚠ Failed to seed policies: {e}")

    # 2. Seed Settlement Cases
    try:
        supabase.table("settlement_cases").upsert(SAMPLE_SETTLEMENTS, on_conflict="case_id").execute()
        print(f"✓ Seeded {len(SAMPLE_SETTLEMENTS)} settlement cases")
    except Exception as e:
        print(f"⚠ Failed to seed settlement cases: {e}")

    # 3. Seed Knowledge Chunks with Vector Embeddings
    knowledge_samples = [
        {
            "source_type": "policy",
            "source_id": "POL-MV-2025-4421",
            "chunk_text": "Motor Policy POL-MV-2025-4421: Covers collisions, third party injuries. FIR is mandatory for claims above 50,000 INR or third party injuries.",
            "metadata": {"claim_type": "Motor"},
        },
        {
            "source_type": "settlement",
            "source_id": "SET-2025-002",
            "chunk_text": "Historical Settlement SET-2025-002: Health claim rejected due to missing diagnostic test results and undisclosed pre-existing cardiac condition.",
            "metadata": {"claim_type": "Health", "outcome": "Rejected"},
        },
    ]

    for item in knowledge_samples:
        embedding = generate_embedding(item["chunk_text"])
        data = {
            "source_type": item["source_type"],
            "source_id": item["source_id"],
            "chunk_text": item["chunk_text"],
            "metadata": item["metadata"],
        }
        if embedding:
            data["embedding"] = embedding

        try:
            supabase.table("knowledge_chunks").insert(data).execute()
            print(f"✓ Seeded knowledge chunk for {item['source_id']}")
        except Exception as e:
            print(f"⚠ Failed to insert chunk: {e}")

    print("✅ Database seeding complete!")


if __name__ == "__main__":
    seed_database()
