"""
Pydantic models for the Claims API.
Includes dynamic document upload analysis models and legacy claims models.
"""

from pydantic import BaseModel, Field
from typing import Optional, Any
from enum import Enum


# ---------- Enums ----------

class PriorityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


# ---------- Dynamic Analysis Models (New Pipeline) ----------

class RiskInfo(BaseModel):
    level: str = "LOW"
    score: int = 0


class PriorityInfo(BaseModel):
    level: str = "LOW"
    score: int = 0


class DynamicClaimAnalysis(BaseModel):
    """
    Dynamic analysis response format for newly uploaded claim documents.
    """
    claim_id: str
    extracted_claim: dict[str, Any] = Field(default_factory=dict)
    risk: RiskInfo
    priority: PriorityInfo
    missing_documents: list[str] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    recommended_action: str = "Proceed with standard review process"
    retrieved_evidence: list[dict[str, Any]] = Field(default_factory=list)


# ---------- Legacy Request & Claim Models ----------

class AnalyzeRequest(BaseModel):
    """Request body for POST /api/claims/analyze."""
    claim_id: str = Field(..., description="The ID of the claim to analyze", examples=["CLM-1001"])


class ClaimCreateRequest(BaseModel):
    """Request body for creating a claim via JSON."""
    claim_id: str
    claim_type: str
    claimant_name: str
    policy_number: str
    claim_amount: float
    date_of_incident: str
    date_filed: str
    status: str = "Pending"
    description: str
    documents_submitted: list[str] = []
    location: str = ""


class Claim(BaseModel):
    """Raw claim data as stored in claims.json."""
    claim_id: str
    claim_type: str
    claimant_name: str
    policy_number: str
    claim_amount: float
    date_of_incident: str
    date_filed: str
    status: str
    description: str
    documents_submitted: list[str] = []
    location: str = ""


class ClaimAnalysis(BaseModel):
    """
    Standard analysis output matching the shared hackathon contract.
    """
    claim_id: str
    claim_type: str
    claim_amount: float
    priority: PriorityLevel
    priority_score: int = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    risk_score: int = Field(..., ge=0, le=100)
    missing_documents: list[str] = []
    recommended_action: str
    assigned_team: str
    summary: str
    reasons: list[str] = []
    rag_context: Optional[dict[str, Any]] = None


class DashboardStats(BaseModel):
    """Aggregated stats for the dashboard endpoint."""
    total_claims: int
    total_amount: float
    average_amount: float
    by_status: dict[str, int]
    by_type: dict[str, int]
    by_priority: dict[str, int] = {}
    recent_claims: list[Claim] = []


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str
