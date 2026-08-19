# AI / RAG Claims Intelligence Engine (`/ai`)

RAG-grounded Claims Intelligence Engine with Multimodal Document Understanding for the **AI-Enabled Claims Triage and Settlement Support System**.

---

## 🏛️ Core Architecture

```
Claim / Document (PDF, Scan, Image, Text)
      ↓
Gemini Document Understanding
      ↓
Structured Claim JSON
      ↓
Embedding / Semantic Retrieval Query
      ↓
pgvector / Vector Knowledge Store
      ↓
Retrieved Evidence (Similar Claims + Policy Rules + Settlement Precedents)
      ↓
Gemini / Deterministic Grounded Reasoning
      ↓
Priority + Risk + Explainability + Decision Support
```

---

## 🚀 Quick Start for Teammates

### 1. Direct Claim Analysis (with RAG Grounding)
```python
from ai import analyze_claim

claim_data = {
    "claim_id": "CLM-1001",
    "claim_type": "Motor",
    "claim_amount": 350000,
    "policy_coverage": 500000,
    "description": "High-value highway accident with major front-end collision. Vehicle towed to workshop.",
    "submitted_documents": ["Claim Form", "Driving License", "Vehicle RC"],
    "required_documents": ["Claim Form", "Driving License", "Vehicle RC", "Repair Estimate", "FIR"],
    "previous_claims": 0
}

result = analyze_claim(claim_data)
print(result["priority"], result["risk_level"])
print(result["retrieved_evidence"])
```

### 2. Multimodal Document Intake (Scans, PDFs, Images, Incident Text)
```python
from ai import extract_document, analyze_claim

# Step 1: Extract structured JSON from unstructured document
raw_doc_text = """
FIRST INTIMATION OF MOTOR VEHICLE ACCIDENT & LOSS ASSESSMENT
Policy Number: POL-MOTOR-9921448
Date of Loss: 2026-08-14
Description of Incident: Frontal collision on highway, vehicle towed.
Estimated Repair Cost: INR 350,000
Enclosed Documents: Signed Claim Form, Driver's License, RC Copy.
"""

extracted = extract_document(raw_doc_text)

# Step 2: Analyze directly
result = analyze_claim(raw_document_content=raw_doc_text)
```

---

## 📦 Output Structure (Contract + Grounded Evidence)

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

## 🛡️ Key System Properties

1. **Human-in-the-Loop Decision Support**:
   - The AI is strictly an advisor.
   - Built-in safety filters guarantee non-accusatory language: never states *"customer is fraudulent"*; outputs *"Potential risk indicators detected; manual investigation recommended."*

2. **100% Offline Deterministic Fallback**:
   - Works fully without external API keys or internet connection.
   - In-memory semantic cosine vector store retrieves domain evidence instantly.

3. **Gemini Multimodal + RAG Grounded**:
   - When `GEMINI_API_KEY` is configured, utilizes multimodal document parsing and grounded prompt synthesis (`Current Claim + Retrieved Evidence -> Gemini Reasoning`).

---

## 🧪 Testing & Demos

```bash
# Run unit tests
python -m unittest ai.test_ai

# Run live demo showcasing extraction, retrieval, and 4 core claim scenarios
python -m ai.demo
```
