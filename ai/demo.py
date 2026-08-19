"""
Demonstration script showing the RAG-Grounded AI Claims Intelligence Engine in action.
Showcases:
1. Multimodal Document Understanding (Raw Document -> Structured Claim)
2. RAG Retrieval (Historical Claims + Policy Guidelines + Settlement Precedents)
3. Explainable Decision Support with Grounded Evidence
4. All 4 Core Claim Scenarios (Normal, High-Value, Missing Docs, Repeated Claims)
"""

import json
from ai import analyze_claim, extract_document, retrieve_claim_evidence
from ai.sample_claims import SAMPLE_CLAIMS, RAW_DOCUMENT_INTAKE_SAMPLE


def run_demo():
    print("=" * 80)
    print(" AI-ENABLED RAG CLAIMS INTELLIGENCE ENGINE -- LIVE DEMONSTRATION")
    print("=" * 80)

    # -------------------------------------------------------------
    # STEP 1: Multimodal Document Understanding Demonstration
    # -------------------------------------------------------------
    print("\n" + "#" * 80)
    print(" [FEATURE 1] MULTIMODAL DOCUMENT UNDERSTANDING (RAW INTAKE -> STRUCTURED JSON)")
    print("#" * 80)
    print("\n>>> INPUT: Unstructured First Intimation Document Text (Scanned/OCR/Multimodal)")
    print(RAW_DOCUMENT_INTAKE_SAMPLE.strip())
    
    extracted_doc = extract_document(RAW_DOCUMENT_INTAKE_SAMPLE)
    print("\n>>> GEMINI EXTRACTED STRUCTURED CLAIM JSON:")
    print(json.dumps(extracted_doc, indent=2))

    # -------------------------------------------------------------
    # STEP 2: RAG Vector Evidence Retrieval
    # -------------------------------------------------------------
    print("\n" + "#" * 80)
    print(" [FEATURE 2] RAG DOMAIN EVIDENCE RETRIEVAL (PGVECTOR / SEMANTIC STORE)")
    print("#" * 80)
    sample_claim = SAMPLE_CLAIMS[2]  # Motor Collision CLM-1001
    from ai.models import ClaimInput
    claim_obj = ClaimInput.from_dict(sample_claim)
    evidence = retrieve_claim_evidence(claim_obj)
    print(f"\n>>> Retrieved {len(evidence)} Grounded Evidence Items for Claim {sample_claim['claim_id']}:")
    for idx, ev in enumerate(evidence, 1):
        print(f"  [{idx}] Type: {ev['type'].upper()} | Source: {ev['source']}")
        print(f"      Content: {ev['content'][:120]}...\n")

    # -------------------------------------------------------------
    # STEP 3: 4 Core Claim Scenarios with RAG-Grounded Intelligence
    # -------------------------------------------------------------
    print("#" * 80)
    print(" [FEATURE 3] 4 CORE CLAIM SCENARIOS (EVIDENCE GROUNDED + EXPLAINABLE TRIAGE)")
    print("#" * 80)

    scenario_labels = [
        "1. Normal / Fast-Track Claim (CLM-4004)",
        "2. High-Value Emergency Surgery Claim (CLM-2002)",
        "3. Missing Documents Highway Collision Claim (CLM-1001)",
        "4. Repeated-Claim High-Risk Anomaly (CLM-3003)"
    ]

    for label, claim in zip(scenario_labels, SAMPLE_CLAIMS):
        print(f"\n================================================================================")
        print(f" SCENARIO: {label}")
        print(f"================================================================================")
        result = analyze_claim(claim)
        print(json.dumps(result, indent=2))

    print("\n" + "=" * 80)
    print(" ALL RAG CLAIMS INTELLIGENCE DEMONSTRATIONS COMPLETED SUCCESSFULLY")
    print("=" * 80)


if __name__ == "__main__":
    run_demo()
