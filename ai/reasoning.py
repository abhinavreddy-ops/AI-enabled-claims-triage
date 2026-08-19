"""
Gemini RAG Reasoning Engine for Arbitrary New Claims.
Synthesizes Current NEW Claim + Retrieved RAG Evidence (used as supporting references only)
to calculate independent priority and risk scores with explainable grounding.
"""

import os
import json
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional
from .models import ClaimInput, ClaimOutput, EvidenceItem
from .rules_engine import RulesEngine


GEMINI_RAG_REASONING_PROMPT = """
You are an advanced AI Decision-Support Claims Intelligence Engine for insurance adjusters.
Analyze the CURRENT NEW CLAIM in combination with the RETRIEVED RAG EVIDENCE (Historical Claims, Policy Rules, and Settlement Precedents).

CRITICAL ARCHITECTURAL RULES:
1. Historical claims are SUPPORTING REFERENCES ONLY, NOT ANSWERS.
2. Do NOT copy the priority, risk score, recommendation, or decision from a historical claim.
3. Calculate the priority and risk independently for the NEW claim based on its own facts and parameters.
4. When explaining risk/priority, compare the new claim against historical references constructively (e.g., "Current claim amount of INR 750,000 is high compared with several retrieved historical motor claims...").
5. NEVER state: "The claim is high risk because CLM-1088 was high risk."
6. NEVER state: "Customer committed fraud" or "Customer is fraudulent." Use: "Potential risk indicators detected; manual investigation recommended."

REQUIRED JSON OUTPUT FORMAT:
Return a STRICT JSON object with these EXACT keys:
{
  "claim_id": string,
  "claim_type": string,
  "claim_amount": number,
  "priority": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL",
  "priority_score": integer (0 to 100),
  "risk_level": "LOW" | "MEDIUM" | "HIGH",
  "risk_score": integer (0 to 100),
  "missing_documents": array of strings (required documents that were NOT submitted),
  "recommended_action": string,
  "assigned_team": string,
  "summary": string (concise executive summary grounded in evidence),
  "reasons": array of strings (specific explainable reasons referencing the claim factors and comparative benchmark observations)
}
"""


class GeminiRAGReasoningEngine:
    """Reasoning engine combining multimodal Gemini with RAG domain evidence."""

    @classmethod
    def reason_with_gemini(
        cls,
        claim: ClaimInput,
        evidence: List[EvidenceItem]
    ) -> Optional[ClaimOutput]:
        """
        Send Current Claim + Retrieved Evidence to Gemini for grounded reasoning.
        """
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return None

        model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}

        # Format evidence for prompt
        evidence_text = "\n".join([
            f"[{e.type.upper()}] Source: {e.source} (Similarity: {e.similarity or 'N/A'})\nContent: {e.content}\nRelevance: {e.relevance_reason or 'Supporting reference'}"
            for e in evidence
        ])

        claim_json = json.dumps({
            "claim_id": claim.claim_id,
            "claim_type": claim.claim_type,
            "claim_amount": claim.claim_amount,
            "policy_coverage": claim.policy_coverage,
            "description": claim.description,
            "submitted_documents": claim.submitted_documents,
            "required_documents": claim.required_documents,
            "previous_claims": claim.previous_claims,
            "customer_history": claim.customer_history,
            "policy_tenure_months": claim.policy_tenure_months
        }, indent=2)

        prompt = f"{GEMINI_RAG_REASONING_PROMPT}\n\n### RETRIEVED RAG REFERENCES (FOR COMPARATIVE BENCHMARKING ONLY):\n{evidence_text}\n\n### CURRENT NEW CLAIM TO EVALUATE:\n{claim_json}"

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.1
            }
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                if response.status != 200:
                    return None
                res_body = json.loads(response.read().decode("utf-8"))
                raw_text = res_body["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(raw_text)
                return cls._validate_and_build(parsed, claim, evidence)
        except Exception:
            return None

    @classmethod
    def reason_with_rules_fallback(
        cls,
        claim: ClaimInput,
        evidence: List[EvidenceItem]
    ) -> ClaimOutput:
        """
        Deterministic RAG reasoning when Gemini is offline.
        Independently assesses the new claim and generates grounded comparative explanations.
        """
        # 1. Calculate independent base output for the NEW claim
        base_output = RulesEngine.analyze(claim)

        # 2. Build rich, independent, evidence-grounded reasons
        grounded_reasons: List[str] = []

        # Claim amount reason
        hist_claims = [e for e in evidence if e.type == "historical_claim"]
        if claim.claim_amount >= 500000:
            if hist_claims:
                sources_str = ", ".join([h.source for h in hist_claims[:2]])
                grounded_reasons.append(f"Current claim amount of INR {claim.claim_amount:,.0f} is high compared with several retrieved historical {claim.claim_type.lower()} claims (such as {sources_str}).")
            else:
                grounded_reasons.append(f"High claim amount of INR {claim.claim_amount:,.0f} warrants senior adjuster review.")
        elif claim.claim_amount <= 50000:
            grounded_reasons.append(f"Low claim amount of INR {claim.claim_amount:,.0f} qualifies for routine/fast-track processing parameters.")

        # Previous claims reason
        num_prev = claim.previous_claims if isinstance(claim.previous_claims, int) else 0
        if num_prev == 1:
            grounded_reasons.append("One previous claim was identified in policyholder history.")
        elif num_prev == 2:
            grounded_reasons.append("Two previous claims were identified in the current claim information.")
        elif num_prev >= 3:
            grounded_reasons.append(f"Multiple previous claims ({num_prev} prior claims) detected in the current claim history.")

        # Missing documents reason
        if base_output.missing_documents:
            for doc in base_output.missing_documents:
                grounded_reasons.append(f"{doc} is required but was not submitted.")

            # Benchmark precedent note without copying
            missing_hist = [h for h in hist_claims if "incomplete" in h.content.lower() or "missing" in h.content.lower() or "fir" in h.content.lower()]
            if missing_hist:
                grounded_reasons.append(f"Similar historical claims with missing documentation (such as {missing_hist[0].source}) also required additional documentation review before settlement.")
        else:
            if not num_prev and claim.claim_amount <= 50000:
                grounded_reasons.append("All mandatory documents submitted and verified with clean policy history.")

        # Policy grounding reason
        policy_items = [e for e in evidence if e.type == "policy"]
        if policy_items and base_output.missing_documents:
            grounded_reasons.append(f"Policy Rule Grounding ({policy_items[0].source}): Mandates submission of all required documentation prior to financial approval.")

        # Fallback to base reasons if empty
        if not grounded_reasons:
            grounded_reasons = list(base_output.reasons)

        # 3. Attach evidence dicts
        evidence_dicts = [e.to_dict() for e in evidence]

        return ClaimOutput(
            claim_id=base_output.claim_id,
            claim_type=base_output.claim_type,
            claim_amount=base_output.claim_amount,
            priority=base_output.priority,
            priority_score=base_output.priority_score,
            risk_level=base_output.risk_level,
            risk_score=base_output.risk_score,
            missing_documents=base_output.missing_documents,
            recommended_action=base_output.recommended_action,
            assigned_team=base_output.assigned_team,
            summary=base_output.summary,
            reasons=grounded_reasons,
            retrieved_evidence=evidence_dicts
        )

    @classmethod
    def _validate_and_build(
        cls,
        data: Dict[str, Any],
        fallback_input: ClaimInput,
        evidence: List[EvidenceItem]
    ) -> Optional[ClaimOutput]:
        """Validate LLM output and attach RAG evidence."""
        required_keys = [
            "claim_id", "claim_type", "claim_amount", "priority", "priority_score",
            "risk_level", "risk_score", "missing_documents", "recommended_action",
            "assigned_team", "summary", "reasons"
        ]

        if not all(k in data for k in required_keys):
            return None

        priority = str(data["priority"]).upper()
        if priority not in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]:
            priority = "MEDIUM"

        risk_level = str(data["risk_level"]).upper()
        if risk_level not in ["LOW", "MEDIUM", "HIGH"]:
            risk_level = "MEDIUM"

        return ClaimOutput(
            claim_id=str(data.get("claim_id") or fallback_input.claim_id),
            claim_type=str(data.get("claim_type") or fallback_input.claim_type),
            claim_amount=float(data.get("claim_amount") or fallback_input.claim_amount),
            priority=priority,
            priority_score=max(0, min(100, int(data.get("priority_score", 50)))),
            risk_level=risk_level,
            risk_score=max(0, min(100, int(data.get("risk_score", 50)))),
            missing_documents=[str(d) for d in data.get("missing_documents", [])],
            recommended_action=str(data["recommended_action"]),
            assigned_team=str(data["assigned_team"]),
            summary=str(data["summary"]),
            reasons=[str(r) for r in data.get("reasons", [])],
            retrieved_evidence=[e.to_dict() for e in evidence]
        )
