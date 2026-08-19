"""
Demonstration script showing the RAG-Grounded AI Claims Intelligence Engine in action.
Showcases:
1. Dynamic Multimodal Intake for a completely NEW Claim (CLM-NEW-001)
2. RAG References (CLM-1021, CLM-1088, CLM-1045 used as supporting evidence only)
3. Independent AI Assessment & Grounded Reasons (No copied decisions)
4. UI/Demo-Friendly Display + Full Contract JSON Output
"""

import json
from ai import analyze_claim, analyze_document, extract_document, retrieve_claim_evidence
from ai.sample_claims import NEW_CLAIM_DEMO, SAMPLE_CLAIMS, RAW_DOCUMENT_INTAKE_SAMPLE


def format_similarity_label(score: float) -> str:
    """Format numerical similarity into intuitive label."""
    if score >= 0.75:
        return f"High ({score:.2f})"
    elif score >= 0.55:
        return f"Moderate ({score:.2f})"
    else:
        return f"Supporting ({score:.2f})"


def display_demo_card(claim_data: dict, result: dict):
    """Render a clean, UI-friendly claim intelligence decision card."""
    print("=" * 80)
    print("## CURRENT CLAIM")
    print(f"Claim ID:             {result.get('claim_id')}")
    print(f"Type:                 {result.get('claim_type')}")
    print(f"Amount:               INR {result.get('claim_amount'):,}")
    print(f"Incident:             {claim_data.get('incident') or claim_data.get('description', '')[:75]}...")
    print(f"Previous Claims:      {claim_data.get('previous_claims', 0)}")
    print(f"Submitted Documents:  {', '.join(claim_data.get('submitted_documents', [])) or 'None'}")
    if result.get("missing_documents"):
        print(f"Missing Documents:    {', '.join(result.get('missing_documents'))}")

    print("\n## RAG REFERENCES / HISTORICAL EVIDENCE (USED AS SUPPORTING REFERENCES ONLY)")
    hist_refs = [e for e in result.get("retrieved_evidence", []) if e.get("type") == "historical_claim"]
    if hist_refs:
        for ref in hist_refs:
            sim_val = ref.get("similarity", 0.85)
            sim_str = format_similarity_label(sim_val)
            print(f"• {ref.get('source')}")
            print(f"  Similarity: {sim_str}")
            print(f"  Reason:     {ref.get('relevance_reason', 'Historical precedent comparison')}")
            print(f"  Summary:    {ref.get('content')[:110]}...")
    
    policy_refs = [e for e in result.get("retrieved_evidence", []) if e.get("type") == "policy"]
    if policy_refs:
        print(f"\n• Policy Guideline Reference: {policy_refs[0].get('source')}")
        print(f"  Guideline:  {policy_refs[0].get('content')}")

    print("\n## AI ASSESSMENT (INDEPENDENTLY CALCULATED FOR NEW CLAIM)")
    print(f"Priority:             {result.get('priority')} (Score: {result.get('priority_score')}/100)")
    print(f"Risk:                 {result.get('risk_level')} (Score: {result.get('risk_score')}/100)")
    print(f"Assigned Team:        {result.get('assigned_team')}")

    print("\n## REASONS")
    for r in result.get("reasons", []):
        print(f" * {r}")

    print("\n## RECOMMENDATION")
    print(f" {result.get('recommended_action')}")
    print("=" * 80)


def run_demo():
    print("=" * 80)
    print(" AI-ENABLED RAG CLAIMS INTELLIGENCE ENGINE -- LIVE DEMONSTRATION")
    print("=" * 80)

    # -------------------------------------------------------------
    # FEATURE 1: Primary New Claim Demonstration (CLM-NEW-001)
    # -------------------------------------------------------------
    print("\n>>> RUNNING DEMO ON NEW CLAIM: CLM-NEW-001 (INR 750,000 | Motor | 2 Prev Claims)")
    result_new_claim = analyze_claim(NEW_CLAIM_DEMO)
    display_demo_card(NEW_CLAIM_DEMO, result_new_claim)

    print("\n>>> RAW SHARED OUTPUT CONTRACT JSON FOR CLM-NEW-001:")
    print(json.dumps(result_new_claim, indent=2))

    # -------------------------------------------------------------
    # FEATURE 2: Multimodal Raw Document Upload Simulation
    # -------------------------------------------------------------
    print("\n" + "#" * 80)
    print(" [FEATURE 2] MULTIMODAL DOCUMENT UPLOAD INTAKE (RAW SCAN -> DYNAMIC RAG TRIAGE)")
    print("#" * 80)
    print("Simulating intake of raw un-parsed document text...")
    doc_result = analyze_document(RAW_DOCUMENT_INTAKE_SAMPLE, claim_id="CLM-DOC-UPLOAD-99")
    print(f"\nDynamically Extracted Claim: Type={doc_result['claim_type']}, Amount=INR {doc_result['claim_amount']:,}")
    print(f"Assigned Team:               {doc_result['assigned_team']}")
    print(f"Priority:                    {doc_result['priority']} ({doc_result['priority_score']}/100)")
    print(f"Risk:                        {doc_result['risk_level']} ({doc_result['risk_score']}/100)")
    print(f"Missing Documents:           {doc_result['missing_documents']}")

    # -------------------------------------------------------------
    # FEATURE 3: All 4 Scenario Validations
    # -------------------------------------------------------------
    print("\n" + "#" * 80)
    print(" [FEATURE 3] TESTING ALL 4 CORE CLAIM SCENARIOS")
    print("#" * 80)

    scenario_names = [
        "Scenario 1: High-Value Motor Claim with Missing Docs (CLM-NEW-001)",
        "Scenario 2: Normal Fast-Track Motor Claim (CLM-NEW-002)",
        "Scenario 3: Health Claim with Missing Hospital Bill (CLM-NEW-003)",
        "Scenario 4: Repeated-Claim High-Risk Property Anomaly (CLM-NEW-004)"
    ]

    for name, claim in zip(scenario_names, SAMPLE_CLAIMS):
        res = analyze_claim(claim)
        print(f"\n* {name}")
        print(f"  -> Priority: {res['priority']} ({res['priority_score']}) | Risk: {res['risk_level']} ({res['risk_score']}) | Action: {res['recommended_action']}")
        print(f"  -> Retrieved RAG Precedents: {', '.join([e['source'] for e in res['retrieved_evidence'][:3]])}")

    print("\n" + "=" * 80)
    print(" ALL RAG CLAIMS INTELLIGENCE DEMONSTRATIONS COMPLETED SUCCESSFULLY")
    print("=" * 80)


if __name__ == "__main__":
    run_demo()
