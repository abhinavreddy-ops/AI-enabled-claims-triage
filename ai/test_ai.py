"""
Comprehensive Test Suite for RAG-Grounded AI Claims Intelligence Engine.
Tests: Dynamic Arbitrary Document Understanding, RAG Retrieval, Grounded Evidence,
Priority, Risk, Missing Documents, Safety, and Offline Fallback.
"""

import unittest
import json
from ai.models import ClaimInput, ClaimOutput, EvidenceItem, DocumentExtractionResult
from ai.document_extractor import GeminiDocumentExtractor, extract_document
from ai.rag_engine import RAGRetrievalEngine, retrieve_claim_evidence
from ai.analyzer import ClaimAnalyzer, analyze_claim, analyze_document
from ai.sample_claims import SAMPLE_CLAIMS, RAW_DOCUMENT_INTAKE_SAMPLE


class TestRAGClaimsEngine(unittest.TestCase):
    """Test suite for dynamic RAG Claims Engine."""

    def setUp(self):
        self.analyzer = ClaimAnalyzer(enable_llm=False)  # Test deterministic offline resilience
        self.expected_keys = {
            "claim_id",
            "claim_type",
            "claim_amount",
            "priority",
            "priority_score",
            "risk_level",
            "risk_score",
            "missing_documents",
            "recommended_action",
            "assigned_team",
            "summary",
            "reasons",
            "retrieved_evidence"
        }

    def test_1_dynamic_document_understanding_schema(self):
        """Test 1: Dynamic document understanding extracts exact structured schema from arbitrary intake."""
        extracted = extract_document(RAW_DOCUMENT_INTAKE_SAMPLE)
        
        # Verify exact required keys from Step 1
        self.assertIn("claim_type", extracted)
        self.assertIn("claim_amount", extracted)
        self.assertIn("incident_description", extracted)
        self.assertIn("incident_date", extracted)
        self.assertIn("previous_claims", extracted)
        self.assertIn("submitted_documents", extracted)
        self.assertIn("vehicle_information", extracted)
        self.assertIn("other_relevant_information", extracted)

        # Verify extracted contents
        self.assertEqual(extracted["claim_type"], "Motor")
        self.assertEqual(extracted["claim_amount"], 350000.0)
        self.assertEqual(extracted["incident_date"], "2026-08-14")
        self.assertTrue(any("highway" in w.lower() for w in extracted["incident_description"].split()))
        self.assertIn("Claim Form", extracted["submitted_documents"])
        self.assertIn("Driving License", extracted["submitted_documents"])
        self.assertIn("Vehicle RC", extracted["submitted_documents"])
        self.assertIn("policy_number", extracted["other_relevant_information"])

    def test_2_rag_evidence_retrieval(self):
        """Test 2: RAG retrieves historical claims, policy rules, and settlement precedents as evidence only."""
        claim_input = ClaimInput.from_dict(SAMPLE_CLAIMS[2])  # CLM-1001 Motor collision
        evidence = self.analyzer.rag_engine.retrieve_evidence(claim_input)
        
        self.assertGreaterEqual(len(evidence), 3)
        types = [e.type for e in evidence]
        self.assertIn("historical_claim", types)
        self.assertIn("policy", types)
        self.assertIn("settlement_case", types)

        for item in evidence:
            self.assertTrue(len(item.content) > 10)
            self.assertTrue(len(item.source) > 0)

    def test_3_evidence_returned_in_claim_output(self):
        """Test 3: Final ClaimOutput contains retrieved_evidence array."""
        result = analyze_claim(SAMPLE_CLAIMS[0])
        self.assertIn("retrieved_evidence", result)
        self.assertIsInstance(result["retrieved_evidence"], list)
        self.assertGreaterEqual(len(result["retrieved_evidence"]), 1)
        for ev in result["retrieved_evidence"]:
            self.assertIn("type", ev)
            self.assertIn("source", ev)
            self.assertIn("content", ev)

    def test_4_normal_claim_scenario(self):
        """Test 4: Normal / Fast-track claim scenario (CLM-4004)."""
        normal_claim = SAMPLE_CLAIMS[0]
        res = analyze_claim(normal_claim)
        
        self.assertEqual(res["claim_id"], "CLM-4004")
        self.assertEqual(res["risk_level"], "LOW")
        self.assertEqual(res["priority"], "LOW")
        self.assertEqual(len(res["missing_documents"]), 0)
        self.assertIn("Fast-track", res["recommended_action"])

    def test_5_high_value_emergency_scenario(self):
        """Test 5: High-value Emergency Surgery claim scenario (CLM-2002)."""
        high_val_claim = SAMPLE_CLAIMS[1]
        res = analyze_claim(high_val_claim)
        
        self.assertEqual(res["claim_id"], "CLM-2002")
        self.assertIn(res["priority"], ["HIGH", "CRITICAL"])
        self.assertGreaterEqual(res["priority_score"], 85)
        self.assertEqual(res["risk_level"], "LOW")
        self.assertIn("Health Critical Care Unit", res["assigned_team"])

    def test_6_missing_document_scenario(self):
        """Test 6: Missing documents detection and routing (CLM-1001)."""
        missing_doc_claim = SAMPLE_CLAIMS[2]
        res = analyze_claim(missing_doc_claim)
        
        self.assertEqual(res["claim_id"], "CLM-1001")
        self.assertIn("Repair Estimate", res["missing_documents"])
        self.assertIn("FIR", res["missing_documents"])
        self.assertIn("Request missing documents", res["recommended_action"])
        self.assertEqual(res["priority"], "HIGH")

    def test_7_repeated_claims_high_risk_scenario(self):
        """Test 7: Repeated claims and high risk anomaly scenario (CLM-3003)."""
        repeated_claim = SAMPLE_CLAIMS[3]
        res = analyze_claim(repeated_claim)
        
        self.assertEqual(res["claim_id"], "CLM-3003")
        self.assertEqual(res["risk_level"], "HIGH")
        self.assertGreaterEqual(res["risk_score"], 70)
        self.assertTrue(any("previous claims" in r.lower() for r in res["reasons"]))
        self.assertIn("Special Investigation Unit (SIU) Desk", res["assigned_team"])

    def test_8_human_in_the_loop_safety(self):
        """Test 8: Ensure non-accusatory language and human-in-the-loop decision support."""
        res = analyze_claim({
            "claim_id": "CLM-SUSPICIOUS",
            "claim_type": "Motor",
            "claim_amount": 900000,
            "description": "Reported accident with suspected fraudulent claims history",
            "previous_claims": 5
        })
        all_text = (res["summary"] + " " + res["recommended_action"] + " " + " ".join(res["reasons"])).lower()
        self.assertNotIn("customer is fraudulent", all_text)
        self.assertNotIn("committed fraud", all_text)

    def test_9_direct_document_to_analysis_pipeline(self):
        """Test 9: End-to-end pipeline from Arbitrary New Document -> Dynamic Analysis."""
        res = analyze_document(
            document=RAW_DOCUMENT_INTAKE_SAMPLE,
            claim_id="CLM-NEW-99"
        )
        self.assertEqual(res["claim_id"], "CLM-NEW-99")
        self.assertEqual(res["claim_type"], "Motor")
        self.assertEqual(res["claim_amount"], 350000.0)
        self.assertEqual(res["priority"], "HIGH")
        self.assertIn("Repair Estimate", res["missing_documents"])
        self.assertGreaterEqual(len(res["retrieved_evidence"]), 2)


if __name__ == "__main__":
    unittest.main()
