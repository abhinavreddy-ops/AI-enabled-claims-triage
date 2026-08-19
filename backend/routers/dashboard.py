"""
Dashboard router — aggregated statistics.
"""

from collections import Counter
from fastapi import APIRouter

from models.schemas import DashboardStats
from services import claims_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Return aggregated claims statistics for the dashboard."""
    claims = claims_service.get_all_claims()

    total = len(claims)
    amounts = [c.claim_amount for c in claims]
    total_amount = sum(amounts)
    avg_amount = total_amount / total if total > 0 else 0

    by_status = dict(Counter(c.status for c in claims))
    by_type = dict(Counter(c.claim_type for c in claims))

    recent = sorted(claims, key=lambda c: c.date_filed, reverse=True)[:5]

    return DashboardStats(
        total_claims=total,
        total_amount=total_amount,
        average_amount=round(avg_amount, 2),
        by_status=by_status,
        by_type=by_type,
        by_priority={},
        recent_claims=recent,
    )
