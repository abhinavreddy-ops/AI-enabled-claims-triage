"""
AI Service — integrates with the AI engine (../ai) with rule-based fallback.
Pure JSON architecture — zero database dependencies.
"""

import sys
from pathlib import Path
from typing import Optional, Any

from models.schemas import Claim, ClaimAnalysis, PriorityLevel, RiskLevel

_REQUIRED_DOCS: dict[str, list[str]] = {
    "Motor": ["Claim Form", "Driving License", "RC Book", "Photos", "FIR", "Repair Estimate"],
    "Health": ["Claim Form", "Hospital Bills", "Discharge Summary", "Doctor Prescription", "Diagnostic Reports"],
    "Property": ["Claim Form", "Photos", "Property Documents", "FIR", "Damage Assessment Report", "Inventory List"],
    "Travel": ["Claim Form", "Boarding Pass", "Airline Correspondence", "Baggage Claim Report", "Travel Itinerary"],
}

_TEAM_ASSIGNMENT: dict[str, dict[str, str]] = {
    "Motor": {"default": "Motor Claims Team", "high": "Motor Senior Claims"},
    "Health": {"default": "Health Claims Team", "high": "Health Senior Claims"},
    "Property": {"default": "Property Claims Team", "high": "Property Senior Claims"},
    "Travel": {"default": "Travel Claims Team", "high": "Travel Senior Claims"},
}


def _try_ai_engine(claim: Claim) -> Optional[ClaimAnalysis]:
    """
    Attempt to call external AI engine in ../ai.
    Supports multiple module/function signatures for maximum compatibility.
    """
    try:
        ai_path = Path(__file__).resolve().parent.parent.parent / "ai"
        if ai_path.exists() and str(ai_path) not in sys.path:
            sys.path.insert(0, str(ai_path))

        analyze_fn = None
        
        # Check analyzer.py -> analyze() or analyze_claim()
        try:
            import analyzer  # type: ignore
            analyze_fn = getattr(analyzer, "analyze", getattr(analyzer, "analyze_claim", None))
        except ImportError:
            pass

        # Check engine.py -> analyze() or run_analysis()
        if not analyze_fn:
            try:
                import engine  # type: ignore
                analyze_fn = getattr(engine, "analyze", getattr(engine, "run_analysis", None))
            except ImportError:
                pass

        # Check main.py inside /ai -> analyze()
        if not analyze_fn:
            try:
                import main as ai_main  # type: ignore
                analyze_fn = getattr(ai_main, "analyze", getattr(ai_main, "analyze_claim", None))
            except ImportError:
                pass

        if not analyze_fn:
            print("ℹ AI engine module not found in ../ai. Using fallback.")
            return None

        result = analyze_fn(claim.model_dump())

        if isinstance(result, dict):
            return ClaimAnalysis(**result)
        elif hasattr(result, "model_dump"):
            return ClaimAnalysis(**result.model_dump())
            
        return None

    except Exception as e:
        print(f"⚠ AI engine call failed: {e}. Using fallback.")
        return None


def _calculate_priority(claim: Claim) -> tuple[PriorityLevel, int]:
    score = 0
    if claim.claim_amount >= 1_000_000:
        score += 40
    elif claim.claim_amount >= 500_000:
        score += 30
    elif claim.claim_amount >= 200_000:
        score += 20
    elif claim.claim_amount >= 100_000:
        score += 10

    desc_lower = claim.description.lower()
    if any(kw in desc_lower for kw in ["injury", "death", "fatality", "icu", "emergency", "total loss", "fire"]):
        score += 25

    if claim.claim_type == "Motor" and claim.claim_amount > 500_000:
        score += 10
    if claim.claim_type == "Health" and claim.claim_amount > 300_000:
        score += 10

    if claim.status == "Pending":
        score += 5

    score = min(score, 100)

    if score >= 80:
        level = PriorityLevel.CRITICAL
    elif score >= 60:
        level = PriorityLevel.HIGH
    elif score >= 35:
        level = PriorityLevel.MEDIUM
    else:
        level = PriorityLevel.LOW

    return level, score


def _calculate_risk(claim: Claim, missing_docs: list[str]) -> tuple[RiskLevel, int]:
    score = 0
    score += len(missing_docs) * 12

    if claim.claim_amount >= 1_000_000:
        score += 20
    elif claim.claim_amount >= 500_000:
        score += 10

    desc_lower = claim.description.lower()
    if any(kw in desc_lower for kw in ["exceeded", "fire", "total loss", "destroyed"]):
        score += 15

    score = min(score, 100)

    if score >= 65:
        level = RiskLevel.HIGH
    elif score >= 35:
        level = RiskLevel.MEDIUM
    else:
        level = RiskLevel.LOW

    return level, score


def _find_missing_documents(claim: Claim) -> list[str]:
    required = _REQUIRED_DOCS.get(claim.claim_type, _REQUIRED_DOCS["Motor"])
    submitted = set(claim.documents_submitted)
    return [doc for doc in required if doc not in submitted]


def _get_assigned_team(claim_type: str, priority: PriorityLevel) -> str:
    teams = _TEAM_ASSIGNMENT.get(claim_type, {"default": "General Claims Team", "high": "Senior Claims Team"})
    if priority in (PriorityLevel.HIGH, PriorityLevel.CRITICAL):
        return teams["high"]
    return teams["default"]


def fallback_analyze(claim: Claim) -> ClaimAnalysis:
    """Rule-based fallback analyzer."""
    missing_docs = _find_missing_documents(claim)
    priority, priority_score = _calculate_priority(claim)
    risk_level, risk_score = _calculate_risk(claim, missing_docs)
    assigned_team = _get_assigned_team(claim.claim_type, priority)

    reasons = []
    if claim.claim_amount >= 500_000:
        reasons.append(f"High claim amount (₹{claim.claim_amount:,.0f})")
    elif claim.claim_amount >= 200_000:
        reasons.append(f"Significant claim amount (₹{claim.claim_amount:,.0f})")

    for doc in missing_docs:
        reasons.append(f"{doc} missing")

    if not reasons:
        reasons.append("Standard claim within normal parameters")

    recommendation = "Proceed with standard review process"
    if missing_docs:
        recommendation = f"Request missing documents: {', '.join(missing_docs)}"
    elif risk_level == RiskLevel.HIGH:
        recommendation = "Potential risk indicators detected; manual investigation recommended."
    elif priority in (PriorityLevel.HIGH, PriorityLevel.CRITICAL):
        recommendation = "Expedite review — high priority claim"

    summary = f"{priority.value}-priority {claim.claim_type.lower()} claim for ₹{claim.claim_amount:,.0f}."

    return ClaimAnalysis(
        claim_id=claim.claim_id,
        claim_type=claim.claim_type,
        claim_amount=claim.claim_amount,
        priority=priority,
        priority_score=priority_score,
        risk_level=risk_level,
        risk_score=risk_score,
        missing_documents=missing_docs,
        recommended_action=recommendation,
        assigned_team=assigned_team,
        summary=summary,
        reasons=reasons,
    )


def analyze_claim(claim: Claim) -> ClaimAnalysis:
    """Calls AI engine or falls back to rules."""
    result = _try_ai_engine(claim)
    if result is None:
        result = fallback_analyze(claim)
    return result
