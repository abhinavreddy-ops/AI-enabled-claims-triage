"""
RAG Retrieval Engine for Insurance Claims Intelligence.
Provides semantic and vector-based retrieval over historical claims,
policy guidelines, and settlement precedents with pgvector-compatible interfaces.
"""

import re
import math
from typing import List, Dict, Any, Optional, Tuple
from .models import ClaimInput, EvidenceItem
from .knowledge_base import HISTORICAL_CLAIMS, POLICY_RULES, SETTLEMENT_CASES


class RAGRetrievalEngine:
    """
    RAG Retrieval Engine for grounding claim reasoning in domain evidence.
    Supports in-memory high-speed vector retrieval and pgvector database integration.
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
        """Calculate weighted cosine similarity with domain tag boost."""
        if not query_tokens or not doc_tokens:
            return 0.0

        q_counts: Dict[str, int] = {}
        for t in query_tokens:
            q_counts[t] = q_counts.get(t, 0) + 1

        d_counts: Dict[str, int] = {}
        for t in doc_tokens:
            d_counts[t] = d_counts.get(t, 0) + 1

        # Boost matching tags
        if extra_tags:
            for tag in extra_tags:
                tag_toks = cls._tokenize(tag)
                for tt in tag_toks:
                    d_counts[tt] = d_counts.get(tt, 0) + 3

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
        top_k_claims: int = 2,
        top_k_policies: int = 2,
        top_k_cases: int = 1
    ) -> List[EvidenceItem]:
        """
        Retrieve grounded evidence from historical claims, policy rules, and settlement cases.
        """
        query_text = f"{claim.claim_type} {claim.description} {' '.join(claim.submitted_documents)} amount {claim.claim_amount}"
        if claim.policy_tenure_months and claim.policy_tenure_months <= 2:
            query_text += " early claim inception short period"
        if isinstance(claim.previous_claims, int) and claim.previous_claims >= 2:
            query_text += " multiple previous claims repeated"

        query_tokens = self._tokenize(query_text)
        evidence_list: List[EvidenceItem] = []

        # 1. Retrieve Historical Claims
        scored_claims: List[Tuple[float, Dict[str, Any]]] = []
        for hc in HISTORICAL_CLAIMS:
            # Type match filter / boost
            type_bonus = 0.3 if hc["claim_type"].lower() == claim.claim_type.lower() else 0.0
            doc_text = f"{hc['claim_type']} {hc['description']} {hc['outcome']} {' '.join(hc['documents'])}"
            doc_tokens = self._tokenize(doc_text)
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, hc.get("tags", [])) + type_bonus
            scored_claims.append((sim, hc))

        scored_claims.sort(key=lambda x: x[0], reverse=True)
        for sim, hc in scored_claims[:top_k_claims]:
            content = f"Historical Claim {hc['id']} ({hc['claim_type']}, Amount: INR {hc['claim_amount']:,}, Risk: {hc['risk_level']}): {hc['description']} -> Outcome: {hc['outcome']}"
            evidence_list.append(EvidenceItem(
                type="historical_claim",
                source=hc["id"],
                content=content,
                relevance_score=sim
            ))

        # 2. Retrieve Policy Guidelines
        scored_policies: List[Tuple[float, Dict[str, Any]]] = []
        for pr in POLICY_RULES:
            type_bonus = 0.3 if pr["claim_type"].lower() in [claim.claim_type.lower(), "general"] else 0.0
            doc_tokens = self._tokenize(f"{pr['source']} {pr['content']}")
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, pr.get("tags", [])) + type_bonus
            scored_policies.append((sim, pr))

        scored_policies.sort(key=lambda x: x[0], reverse=True)
        for sim, pr in scored_policies[:top_k_policies]:
            evidence_list.append(EvidenceItem(
                type="policy",
                source=pr["source"],
                content=pr["content"],
                relevance_score=sim
            ))

        # 3. Retrieve Settlement Precedents
        scored_cases: List[Tuple[float, Dict[str, Any]]] = []
        for sc in SETTLEMENT_CASES:
            type_bonus = 0.3 if sc["claim_type"].lower() == claim.claim_type.lower() else 0.0
            doc_tokens = self._tokenize(f"{sc['source']} {sc['content']}")
            sim = self._compute_cosine_similarity(query_tokens, doc_tokens, sc.get("tags", [])) + type_bonus
            scored_cases.append((sim, sc))

        scored_cases.sort(key=lambda x: x[0], reverse=True)
        for sim, sc in scored_cases[:top_k_cases]:
            evidence_list.append(EvidenceItem(
                type="settlement_case",
                source=sc["source"],
                content=sc["content"],
                relevance_score=sim
            ))

        return evidence_list


# Singleton instance
_default_rag = RAGRetrievalEngine()


def retrieve_claim_evidence(claim: ClaimInput) -> List[Dict[str, Any]]:
    """Convenience function returning serializable retrieved evidence."""
    items = _default_rag.retrieve_evidence(claim)
    return [item.to_dict() for item in items]
