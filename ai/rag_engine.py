"""
RAG Retrieval Engine for Insurance Claims Intelligence.
Provides semantic retrieval over historical claims, policy guidelines,
and settlement precedents to supply supporting evidence for dynamic new claims.
"""

import re
import math
from typing import List, Dict, Any, Optional, Tuple
from .models import ClaimInput, EvidenceItem
from .knowledge_base import HISTORICAL_CLAIMS, POLICY_RULES, SETTLEMENT_CASES


class RAGRetrievalEngine:
    """
    RAG Retrieval Engine for grounding claim reasoning in domain evidence.
    Historical claims are retrieved strictly as supporting evidence/references.
    """

    def __init__(self, use_db: bool = False, db_connection_string: Optional[str] = None):
        self.use_db = use_db
        self.db_connection_string = db_connection_string

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Normalize and tokenize text into keywords."""
        words = re.findall(r"[a-z0-9]+", str(text).lower())
        stopwords = {
            "a", "an", "the", "in", "on", "at", "for", "with", "and", "or", "to",
            "from", "of", "by", "is", "was", "were", "are", "be", "been", "this",
            "that", "it", "as", "into", "if", "after", "before", "during", "under"
        }
        return [w for w in words if len(w) > 1 and w not in stopwords]

    @classmethod
    def _compute_cosine_similarity(cls, query_tokens: List[str], doc_tokens: List[str], extra_tags: List[str] = None) -> float:
        """Calculate cosine similarity with domain tag boost."""
        if not query_tokens or not doc_tokens:
            return 0.0

        q_counts: Dict[str, int] = {}
        for t in query_tokens:
            q_counts[t] = q_counts.get(t, 0) + 1

        d_counts: Dict[str, int] = {}
        for t in doc_tokens:
            d_counts[t] = d_counts.get(t, 0) + 1

        if extra_tags:
            for tag in extra_tags:
                for tt in cls._tokenize(tag):
                    d_counts[tt] = d_counts.get(tt, 0) + 2

        dot_product = 0.0
        for term, q_val in q_counts.items():
            if term in d_counts:
                dot_product += q_val * d_counts[term]

        q_norm = math.sqrt(sum(v * v for v in q_counts.values()))
        d_norm = math.sqrt(sum(v * v for v in d_counts.values()))

        if q_norm == 0 or d_norm == 0:
            return 0.0

        return dot_product / (q_norm * d_norm)

    def retrieve_evidence(
        self,
        claim: ClaimInput,
        top_k_claims: int = 3,
        top_k_policies: int = 2,
        top_k_cases: int = 1
    ) -> List[EvidenceItem]:
        """
        Retrieve grounded evidence from historical claims, policy rules, and settlement cases.
        """
        query_text = f"{claim.claim_type} {claim.description} {' '.join(claim.submitted_documents)}"
        query_tokens = self._tokenize(query_text)
        evidence_list: List[EvidenceItem] = []

        # 1. Retrieve Historical Claims
        scored_claims: List[Tuple[float, str, Dict[str, Any]]] = []
        for hc in HISTORICAL_CLAIMS:
            type_match = hc["claim_type"].lower() == claim.claim_type.lower()
            if not type_match:
                continue

            doc_text = f"{hc['claim_type']} {hc.get('incident', '')} {hc['description']} {hc['outcome']} {' '.join(hc.get('tags', []))}"
            doc_tokens = self._tokenize(doc_text)
            
            # Base semantic similarity
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, hc.get("tags", []))

            # Factor in amount proximity (e.g. within 30% of claim amount)
            amount_diff_ratio = abs(claim.claim_amount - hc["claim_amount"]) / max(1.0, max(claim.claim_amount, hc["claim_amount"]))
            if amount_diff_ratio < 0.25:
                sim += 0.35
            elif amount_diff_ratio < 0.50:
                sim += 0.20

            # Factor in previous claims similarity
            claim_prev = claim.previous_claims if isinstance(claim.previous_claims, int) else 0
            if claim_prev > 0 and hc.get("previous_claims", 0) > 0:
                sim += 0.20

            # Normalize to realistic similarity bracket (0.60 to 0.95)
            normalized_sim = min(0.95, max(0.40, round(sim * 0.7 + 0.35, 2)))

            # Generate descriptive reason for relevance
            relevance_reason = self._generate_claim_relevance_reason(claim, hc)

            scored_claims.append((normalized_sim, relevance_reason, hc))

        scored_claims.sort(key=lambda x: x[0], reverse=True)

        for sim, reason, hc in scored_claims[:top_k_claims]:
            content = f"Historical Claim {hc['claim_id']} ({hc['claim_type']}, Amount: INR {hc['claim_amount']:,}, Previous Claims: {hc.get('previous_claims', 0)}): {hc['description']} -> Outcome: {hc['outcome']}"
            evidence_list.append(EvidenceItem(
                type="historical_claim",
                source=hc["claim_id"],
                content=content,
                similarity=sim,
                relevance_reason=reason
            ))

        # 2. Retrieve Policy Guidelines
        scored_policies: List[Tuple[float, Dict[str, Any]]] = []
        for pr in POLICY_RULES:
            is_match = pr["claim_type"].lower() in [claim.claim_type.lower(), "general"]
            if not is_match:
                continue

            doc_tokens = self._tokenize(f"{pr['source']} {pr['content']} {' '.join(pr.get('tags', []))}")
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, pr.get("tags", []))
            
            # Boost if policy relates to missing documents
            if "repair estimate" in pr["content"].lower() and "repair estimate" not in [d.lower() for d in claim.submitted_documents]:
                sim += 0.30
            if "fir" in pr["content"].lower() and "fir" not in [d.lower() for d in claim.submitted_documents]:
                sim += 0.25

            normalized_sim = min(0.95, max(0.50, round(sim * 0.6 + 0.40, 2)))
            scored_policies.append((normalized_sim, pr))

        scored_policies.sort(key=lambda x: x[0], reverse=True)

        for sim, pr in scored_policies[:top_k_policies]:
            evidence_list.append(EvidenceItem(
                type="policy",
                source=pr["source"],
                content=pr["content"],
                similarity=sim,
                relevance_reason=f"Policy requirement for {claim.claim_type.lower()} claims"
            ))

        # 3. Retrieve Settlement Precedents
        scored_cases: List[Tuple[float, Dict[str, Any]]] = []
        for sc in SETTLEMENT_CASES:
            if sc["claim_type"].lower() not in [claim.claim_type.lower(), "general"]:
                continue

            doc_tokens = self._tokenize(f"{sc['source']} {sc['content']}")
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, sc.get("tags", []))
            normalized_sim = min(0.92, max(0.50, round(sim * 0.6 + 0.38, 2)))
            scored_cases.append((normalized_sim, sc))

        scored_cases.sort(key=lambda x: x[0], reverse=True)

        for sim, sc in scored_cases[:top_k_cases]:
            evidence_list.append(EvidenceItem(
                type="settlement_case",
                source=sc["source"],
                content=sc["content"],
                similarity=sim,
                relevance_reason="Comparable resolution precedent"
            ))

        return evidence_list

    @staticmethod
    def _generate_claim_relevance_reason(claim: ClaimInput, hc: Dict[str, Any]) -> str:
        """Generate human-readable justification for why historical claim is relevant evidence."""
        reasons = []
        
        # Incident comparison
        incident_type = hc.get("incident", "")
        if incident_type:
            reasons.append(f"Similar {incident_type.lower()}")
        else:
            reasons.append(f"Similar {hc['claim_type'].lower()} claim")

        # Amount comparison
        if abs(claim.claim_amount - hc["claim_amount"]) <= 150000:
            reasons.append(f"comparable claim amount (INR {hc['claim_amount']:,})")
        elif hc["claim_amount"] >= 600000 and claim.claim_amount >= 600000:
            reasons.append("high claim amount range")

        # Previous claims comparison
        claim_prev = claim.previous_claims if isinstance(claim.previous_claims, int) else 0
        if claim_prev >= 2 and hc.get("previous_claims", 0) >= 2:
            reasons.append("repeated previous claims history")
        elif hc.get("missing_documents") and any(d not in claim.submitted_documents for d in hc["missing_documents"]):
            reasons.append("similar missing documentation profile")

        return " and ".join(reasons).capitalize()


# Singleton instance
_default_rag = RAGRetrievalEngine()


def retrieve_claim_evidence(claim: ClaimInput) -> List[Dict[str, Any]]:
    """Convenience function returning serializable retrieved evidence."""
    items = _default_rag.retrieve_evidence(claim)
    return [item.to_dict() for item in items]
