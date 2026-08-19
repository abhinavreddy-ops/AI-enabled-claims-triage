"""
Optional LLM Client for Enhanced Claim Analysis.
Supports zero external dependencies (uses standard library urllib).
Fails gracefully to None whenever API keys are missing, network is down, or LLM output is malformed.
"""

import os
import json
import urllib.request
import urllib.error
from typing import Optional, Dict, Any
from .models import ClaimInput, ClaimOutput

SHARED_SCHEMA_PROMPT = """
Analyze the following insurance claim. You are a decision-support system for a human claims officer.
Do NOT declare a customer fraudulent. Use neutral, explainable language like "Potential risk indicators detected; manual investigation recommended."

Return a STRICT JSON object with these EXACT keys:
{
  "claim_id": string,
  "claim_type": string,
  "claim_amount": number,
  "priority": "LOW" | "MEDIUM" | "HIGH" | "CRITICAL",
  "priority_score": integer between 0 and 100,
  "risk_level": "LOW" | "MEDIUM" | "HIGH",
  "risk_score": integer between 0 and 100,
  "missing_documents": array of strings (required documents that were not submitted),
  "recommended_action": string,
  "assigned_team": string,
  "summary": string,
  "reasons": array of strings (explainable reasons for the priority and risk score)
}
"""


class LLMClient:
    """Safe, optional LLM caller with strict schema validation and graceful fallback."""

    @classmethod
    def is_available(cls) -> bool:
        """Check if any supported LLM API key is present in the environment."""
        return bool(
            os.getenv("OPENAI_API_KEY") or
            os.getenv("GEMINI_API_KEY") or
            os.getenv("ANTHROPIC_API_KEY")
        )

    @classmethod
    def analyze_with_llm(cls, claim: ClaimInput) -> Optional[ClaimOutput]:
        """
        Attempt LLM-based analysis. Returns None if LLM is unavailable or fails,
        allowing the caller to immediately fallback to deterministic rules.
        """
        openai_key = os.getenv("OPENAI_API_KEY")
        gemini_key = os.getenv("GEMINI_API_KEY")

        try:
            if openai_key:
                return cls._call_openai(claim, openai_key)
            elif gemini_key:
                return cls._call_gemini(claim, gemini_key)
        except Exception:
            # Silently fallback on any error (network, timeout, rate limit, parse error)
            return None

        return None

    @classmethod
    def _call_openai(cls, claim: ClaimInput, api_key: str) -> Optional[ClaimOutput]:
        """Call OpenAI Chat Completions API via standard library urllib."""
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        user_content = json.dumps({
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
        })

        payload = {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [
                {"role": "system", "content": SHARED_SCHEMA_PROMPT},
                {"role": "user", "content": f"Claim Data:\n{user_content}"}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status != 200:
                return None
            res_body = json.loads(response.read().decode("utf-8"))
            content = res_body["choices"][0]["message"]["content"]
            parsed_data = json.loads(content)
            return cls._validate_and_build(parsed_data, claim)

    @classmethod
    def _call_gemini(cls, claim: ClaimInput, api_key: str) -> Optional[ClaimOutput]:
        """Call Gemini REST API via standard library urllib."""
        model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}

        user_content = json.dumps({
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
        })

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": f"{SHARED_SCHEMA_PROMPT}\n\nClaim Data:\n{user_content}"}
                    ]
                }
            ],
            "generationConfig": {
                "response_mime_type": "application/json"
            }
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status != 200:
                return None
            res_body = json.loads(response.read().decode("utf-8"))
            content = res_body["candidates"][0]["content"]["parts"][0]["text"]
            parsed_data = json.loads(content)
            return cls._validate_and_build(parsed_data, claim)

    @classmethod
    def _validate_and_build(cls, data: Dict[str, Any], fallback_input: ClaimInput) -> Optional[ClaimOutput]:
        """Validate that LLM output adheres strictly to the required shared contract."""
        required_keys = [
            "claim_id", "claim_type", "claim_amount", "priority", "priority_score",
            "risk_level", "risk_score", "missing_documents", "recommended_action",
            "assigned_team", "summary", "reasons"
        ]

        if not all(k in data for k in required_keys):
            return None

        # Sanitize safety words
        summary = str(data["summary"])
        reasons = [str(r) for r in data["reasons"] if isinstance(r, (str, int, float))]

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
            summary=summary,
            reasons=reasons
        )
