"""
Claim Intelligence Data Models & Contracts.
Strictly conforms to the Hackathon Shared Claim Output Contract and Dynamic RAG specifications.
"""

from typing import List, Optional, Dict, Any, Union
from dataclasses import dataclass, field
import json


@dataclass
class EvidenceItem:
    """Individual retrieved evidence item from RAG knowledge store."""
    type: str       # "historical_claim" | "policy" | "settlement_case"
    source: str     # e.g. "CLM-1021", "Motor Policy Guidelines"
    content: str
    similarity: Optional[float] = None
    relevance_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "type": self.type,
            "source": self.source,
            "content": self.content
        }
        if self.similarity is not None:
            d["similarity"] = round(self.similarity, 2)
        if self.relevance_reason is not None:
            d["relevance_reason"] = self.relevance_reason
        return d


@dataclass
class DocumentExtractionResult:
    """
    Structured claim dynamically extracted from an arbitrary new document
    (PDF, scanned document, image, or raw text intake).
    """
    claim_type: str
    claim_amount: float
    incident_description: str
    incident_date: str
    previous_claims: int
    submitted_documents: List[str]
    vehicle_information: Dict[str, Any] = field(default_factory=dict)
    other_relevant_information: Dict[str, Any] = field(default_factory=dict)
    raw_extraction: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "claim_type": self.claim_type,
            "claim_amount": self.claim_amount,
            "incident_description": self.incident_description,
            "incident_date": self.incident_date,
            "previous_claims": self.previous_claims,
            "submitted_documents": list(self.submitted_documents),
            "vehicle_information": dict(self.vehicle_information),
            "other_relevant_information": dict(self.other_relevant_information)
        }

    def to_claim_input(self, claim_id: str = "CLM-NEW-001") -> "ClaimInput":
        """Convert extracted document data directly into a ClaimInput for RAG analysis."""
        policy_cov = 0.0
        if "policy_coverage" in self.other_relevant_information:
            try:
                policy_cov = float(self.other_relevant_information["policy_coverage"])
            except (ValueError, TypeError):
                policy_cov = 0.0

        policy_tenure = None
        if "policy_tenure_months" in self.other_relevant_information:
            try:
                policy_tenure = int(self.other_relevant_information["policy_tenure_months"])
            except (ValueError, TypeError):
                policy_tenure = None

        return ClaimInput(
            claim_id=claim_id,
            claim_type=self.claim_type,
            claim_amount=self.claim_amount,
            policy_coverage=policy_cov,
            description=self.incident_description,
            submitted_documents=self.submitted_documents,
            previous_claims=self.previous_claims,
            incident_date=self.incident_date,
            policy_tenure_months=policy_tenure,
            metadata={
                "vehicle_information": self.vehicle_information,
                "other_relevant_information": self.other_relevant_information
            }
        )


@dataclass
class ClaimInput:
    """Input structure for insurance claim analysis."""
    claim_id: str
    claim_type: str  # e.g., "Motor", "Health", "Property", "Life", "Travel"
    claim_amount: float
    policy_coverage: float = 0.0
    description: str = ""
    submitted_documents: List[str] = field(default_factory=list)
    required_documents: Optional[List[str]] = None
    previous_claims: Union[int, List[Dict[str, Any]]] = 0
    customer_history: Optional[Dict[str, Any]] = None
    policy_tenure_months: Optional[int] = None
    incident_date: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ClaimInput":
        """Safe constructor from arbitrary dictionary."""
        claim_id = str(data.get("claim_id") or data.get("id") or "CLM-NEW-001")
        claim_type = str(data.get("claim_type") or data.get("type") or "General")
        
        try:
            claim_amount = float(data.get("claim_amount") or data.get("amount") or 0.0)
        except (ValueError, TypeError):
            claim_amount = 0.0

        try:
            policy_coverage = float(data.get("policy_coverage") or data.get("coverage_amount") or data.get("sum_insured") or 0.0)
        except (ValueError, TypeError):
            policy_coverage = 0.0

        description = str(
            data.get("incident_description") or
            data.get("incident") or
            data.get("description") or
            data.get("details") or
            ""
        )
        
        submitted_documents = data.get("submitted_documents") or data.get("documents") or []
        if isinstance(submitted_documents, str):
            submitted_documents = [d.strip() for d in submitted_documents.split(",") if d.strip()]
        elif not isinstance(submitted_documents, list):
            submitted_documents = []

        required_documents = data.get("required_documents")
        if isinstance(required_documents, str):
            required_documents = [d.strip() for d in required_documents.split(",") if d.strip()]
        elif required_documents is not None and not isinstance(required_documents, list):
            required_documents = None

        previous_claims = data.get("previous_claims", 0)
        customer_history = data.get("customer_history")
        if not isinstance(customer_history, dict):
            customer_history = {}

        policy_tenure_months = data.get("policy_tenure_months")
        if policy_tenure_months is not None:
            try:
                policy_tenure_months = int(policy_tenure_months)
            except (ValueError, TypeError):
                policy_tenure_months = None

        incident_date = data.get("incident_date") or data.get("accident_date")

        return cls(
            claim_id=claim_id,
            claim_type=claim_type,
            claim_amount=claim_amount,
            policy_coverage=policy_coverage,
            description=description,
            submitted_documents=list(submitted_documents),
            required_documents=list(required_documents) if required_documents is not None else None,
            previous_claims=previous_claims,
            customer_history=customer_history,
            policy_tenure_months=policy_tenure_months,
            incident_date=incident_date,
            metadata=data
        )


@dataclass
class ClaimOutput:
    """
    SHARED CLAIM OUTPUT CONTRACT (with RAG Grounded Evidence)
    Must match exact shared schema across all agent teammates.
    """
    claim_id: str
    claim_type: str
    claim_amount: float
    priority: str          # "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
    priority_score: int    # 0 to 100
    risk_level: str        # "LOW" | "MEDIUM" | "HIGH"
    risk_score: int        # 0 to 100
    missing_documents: List[str]
    recommended_action: str
    assigned_team: str
    summary: str
    reasons: List[str]
    retrieved_evidence: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary matching the shared JSON contract exactly."""
        return {
            "claim_id": self.claim_id,
            "claim_type": self.claim_type,
            "claim_amount": self.claim_amount,
            "priority": self.priority,
            "priority_score": int(self.priority_score),
            "risk_level": self.risk_level,
            "risk_score": int(self.risk_score),
            "missing_documents": list(self.missing_documents),
            "recommended_action": self.recommended_action,
            "assigned_team": self.assigned_team,
            "summary": self.summary,
            "reasons": list(self.reasons),
            "retrieved_evidence": list(self.retrieved_evidence)
        }

    def to_json(self, indent: int = 2) -> str:
        """Serialize to JSON string."""
        return json.dumps(self.to_dict(), indent=indent)
