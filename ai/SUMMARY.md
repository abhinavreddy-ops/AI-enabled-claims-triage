# AI/RAG Claims Intelligence Engine — Executive Summary

**Project**: AI-Enabled Claims Triage and Settlement Support System  
**Module**: `/ai` (AI / RAG Engine)  
**Branch**: `feature/ai-engine`  
**Status**: Completed & Verified (9/9 Tests Passing)

---

## 1. System Architecture Overview

The engine transforms raw unstructured insurance claim documents (PDFs, scans, images, or incident text) into structured, explainable, evidence-grounded triage decisions for human claims adjusters.

```
Arbitrary Claim Document (PDF / Scan / Image / Text)
                     │
                     ▼
  [1] Gemini Multimodal Document Understanding
      • Extracts: Type, Amount, Description, Date, Previous Claims, Docs, Vehicle/Entity info
                     │
                     ▼
       Structured Claim Intermediate JSON
                     │
                     ▼
  [2] Semantic & Vector RAG Knowledge Retrieval
      • Historical Claims (Similar past cases & outcomes)
      • Policy Guidelines (Mandatory clauses, required docs, limits)
      • Settlement Precedents (Resolved payouts & adjustments)
                     │
                     ▼
  [3] Grounded Gemini / Deterministic Reasoning Engine
      • Priority Assessment (0-100 Score + LOW / MEDIUM / HIGH / CRITICAL)
      • Risk Assessment (0-100 Score + LOW / MEDIUM / HIGH)
      • Missing Document Detection (Fuzzy matching + contextual rules)
      • Explainable Reasons (Grounded in claim factors & RAG precedents)
      • Action Recommendation & Specialized Team Routing
                     │
                     ▼
  [4] Safety Guardrails & Contract Formatting
      • Non-accusatory tone (Human-in-the-loop decision support)
      • Strict JSON output with retrieved_evidence array
```

---

## 2. Dynamic Document Understanding Schema

When an arbitrary new document is uploaded, it is dynamically extracted into this schema:

```json
{
  "claim_type": "Motor",
  "claim_amount": 750000,
  "incident_description": "Frontal collision with stationary vehicle on highway...",
  "incident_date": "2026-08-14",
  "previous_claims": 2,
  "submitted_documents": [
    "Claim Form",
    "Driving License",
    "Vehicle RC"
  ],
  "vehicle_information": {
    "make_model": "Sedan",
    "registration_number": "KA01AB1234",
    "damage_area": "Frontal impact & mechanical damage"
  },
  "other_relevant_information": {
    "policy_number": "POL-MOTOR-9921448",
    "claimant_name": "Rajesh Kumar",
    "police_station_or_fir": "FIR/2026/8821"
  }
}
```

---

## 3. Shared Output Contract (With RAG Grounded Evidence)

```json
{
  "claim_id": "CLM-1001",
  "claim_type": "Motor",
  "claim_amount": 350000.0,
  "priority": "HIGH",
  "priority_score": 87,
  "risk_level": "MEDIUM",
  "risk_score": 64,
  "missing_documents": [
    "Repair Estimate",
    "FIR"
  ],
  "recommended_action": "Request missing documents",
  "assigned_team": "Motor Senior Claims",
  "summary": "High-priority motor claim requiring additional documentation: Repair Estimate, FIR.",
  "reasons": [
    "High claim amount",
    "FIR missing",
    "Repair estimate missing",
    "Grounded against precedent CLM-1021: Benchmark comparison noted for motor claims",
    "Policy Rule Grounding (Motor Comprehensive Policy Guidelines (Sec 4.2 - Major Collisions)): Mandates submission of all required documentation before settlement"
  ],
  "retrieved_evidence": [
    {
      "type": "historical_claim",
      "source": "CLM-1021",
      "content": "Historical Claim CLM-1021 (Motor, Amount: INR 320,000, Risk: MEDIUM): Highway collision with heavy truck. Severe frontal damage and bumper destruction. -> Outcome: Settled at INR 295,000 after repair estimate verification and FIR validation.",
      "relevance_score": 0.732
    },
    {
      "type": "policy",
      "source": "Motor Comprehensive Policy Guidelines (Sec 4.2 - Major Collisions)",
      "content": "For motor collision claims exceeding INR 100,000 or involving highway towing, an official Police FIR/GD entry and an itemized authorized workshop repair estimate are mandatory before settlement approval.",
      "relevance_score": 0.532
    },
    {
      "type": "settlement_case",
      "source": "Settlement Precedent SETTLE-881 (Motor Major Crash)",
      "content": "Highway collision claim of INR 350,000 with missing FIR initially flagged. Claimant subsequently provided FIR and surveyor estimate, resulting in full approval of INR 335,000.",
      "relevance_score": 0.577
    }
  ]
}
```

---

## 4. Key Module Files in `/ai`

| File | Purpose |
|---|---|
| [`ai/__init__.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/__init__.py) | Package exports (`analyze_claim`, `analyze_document`, `extract_document`, `retrieve_claim_evidence`) |
| [`ai/models.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/models.py) | Data contracts (`ClaimInput`, `ClaimOutput`, `EvidenceItem`, `DocumentExtractionResult`) |
| [`ai/document_extractor.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/document_extractor.py) | Multimodal Gemini Document Understanding + Deterministic fallback |
| [`ai/rag_engine.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/rag_engine.py) | Semantic & cosine vector retrieval engine with pgvector compatibility |
| [`ai/knowledge_base.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/knowledge_base.py) | Domain knowledge base (Historical claims, Policy clauses, Settlement precedents) |
| [`ai/reasoning.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/reasoning.py) | Gemini RAG reasoning engine synthesizing claim data + retrieved evidence |
| [`ai/rules_engine.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/rules_engine.py) | Deterministic scoring rules, threshold calibrations, and fuzzy document matcher |
| [`ai/analyzer.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/analyzer.py) | End-to-end pipeline orchestrator & non-accusatory safety guardrail filter |
| [`ai/sample_claims.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/sample_claims.py) | Multi-scenario test claims (Normal, High-value, Missing docs, Repeated claims, Raw scan) |
| [`ai/test_ai.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/test_ai.py) | Automated test suite verifying all 9 criteria |
| [`ai/demo.py`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/demo.py) | Interactive multi-scenario live CLI demonstration |
| [`ai/README.md`](file:///c:/Users/abhin/OneDrive/Desktop/tcs/AI-enabled-claims-triage/ai/README.md) | Integration guide and documentation for teammate modules |

---

## 5. How Teammates Can Call the AI Engine

### Direct Python Integration:
```python
from ai import analyze_document, analyze_claim, extract_document

# 1. From an uploaded file (PDF / Image / Scan / Text):
result = analyze_document("uploaded_claim.pdf", claim_id="CLM-1001")

# 2. Or from a pre-parsed dictionary:
result = analyze_claim({
    "claim_id": "CLM-1001",
    "claim_type": "Motor",
    "claim_amount": 350000,
    "policy_coverage": 500000,
    "description": "Highway accident with major front-end collision. Towed to workshop.",
    "submitted_documents": ["Claim Form", "Driving License", "Vehicle RC"],
    "previous_claims": 0
})
```

---

## 6. Testing & Validation Status

All 9 automated unit tests are passing:
- **Command**: `python -m unittest ai.test_ai`
- **Output**: `Ran 9 tests in 0.019s -> OK`
- **Scenarios Tested**:
  1. Dynamic document understanding schema extraction
  2. RAG domain evidence retrieval
  3. Evidence presence in shared contract output
  4. Normal / Fast-track claim scenario (`CLM-4004`)
  5. High-value emergency surgery claim scenario (`CLM-2002`)
  6. Missing mandatory documents detection (`CLM-1001`)
  7. Repeated-claim / high-risk anomaly scenario (`CLM-3003`)
  8. Human-in-the-loop safety & non-accusatory language
  9. End-to-end arbitrary document intake pipeline
