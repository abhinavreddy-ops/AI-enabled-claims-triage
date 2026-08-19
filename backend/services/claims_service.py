"""
Claims Service — pure JSON & in-memory architecture.
Reads/writes directly to ../data/claims.json with embedded fallback safety.
"""

import json
from pathlib import Path
from typing import Optional

from models.schemas import Claim, ClaimCreateRequest

# Path to the shared claims data file
_DATA_FILE = Path(__file__).resolve().parent.parent.parent / "data" / "claims.json"

# In-memory cache
_claims_cache: list[Claim] = []

_FALLBACK_CLAIMS = [
    {
        "claim_id": "CLM-1001",
        "claim_type": "Motor",
        "claimant_name": "Rajesh Kumar",
        "policy_number": "POL-MV-2025-4421",
        "claim_amount": 350000,
        "date_of_incident": "2026-07-15",
        "date_filed": "2026-07-18",
        "status": "Pending",
        "description": "Multi-vehicle collision on NH-48. Front and side damage. Third party injury reported.",
        "documents_submitted": ["Claim Form", "Driving License", "RC Book", "Photos"],
        "location": "Gurugram, Haryana",
    },
    {
        "claim_id": "CLM-1002",
        "claim_type": "Health",
        "claimant_name": "Priya Sharma",
        "policy_number": "POL-HL-2025-7892",
        "claim_amount": 185000,
        "date_of_incident": "2026-07-20",
        "date_filed": "2026-07-21",
        "status": "Under Review",
        "description": "Emergency hospitalization for cardiac arrhythmia. 5-day ICU stay.",
        "documents_submitted": ["Claim Form", "Hospital Bills", "Discharge Summary", "Doctor Prescription", "Diagnostic Reports"],
        "location": "New Delhi",
    },
    {
        "claim_id": "CLM-1003",
        "claim_type": "Motor",
        "claimant_name": "Amit Patel",
        "policy_number": "POL-MV-2025-3156",
        "claim_amount": 45000,
        "date_of_incident": "2026-08-01",
        "date_filed": "2026-08-02",
        "status": "Pending",
        "description": "Windshield damage due to stone impact on expressway.",
        "documents_submitted": ["Claim Form", "Driving License", "RC Book", "Photos", "Repair Estimate"],
        "location": "Pune, Maharashtra",
    },
]


def load_claims() -> list[Claim]:
    """Load claims from ../data/claims.json or fallback to embedded data."""
    global _claims_cache

    try:
        if _DATA_FILE.exists():
            with open(_DATA_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            _claims_cache = [Claim(**c) for c in raw]
            print(f"✓ Loaded {len(_claims_cache)} claims from {_DATA_FILE}")
        else:
            _claims_cache = [Claim(**c) for c in _FALLBACK_CLAIMS]
            print(f"⚠ Data file not found at {_DATA_FILE}, using fallback claims")
    except Exception as e:
        _claims_cache = [Claim(**c) for c in _FALLBACK_CLAIMS]
        print(f"⚠ Error loading claims: {e}. Using fallback claims")

    return _claims_cache


def get_all_claims() -> list[Claim]:
    """Return all claims from JSON file / memory cache."""
    # Always reload from file to catch external updates from data agent instantly
    return load_claims()


def get_claim_by_id(claim_id: str) -> Optional[Claim]:
    """Return a single claim by ID."""
    claims = get_all_claims()
    for claim in claims:
        if claim.claim_id == claim_id:
            return claim
    return None


def create_claim(claim_data: ClaimCreateRequest) -> Claim:
    """Create a new claim and persist to ../data/claims.json."""
    claims = get_all_claims()
    new_claim = Claim(**claim_data.model_dump())
    claims.append(new_claim)

    try:
        _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([c.model_dump() for c in claims], f, indent=2)
        print(f"✓ Saved new claim {new_claim.claim_id} to {_DATA_FILE}")
    except Exception as e:
        print(f"⚠ Could not persist claim to disk: {e}")

    return new_claim
