"""
Comprehensive Test Suite for RAG-Grounded AI Claims Intelligence Engine.
Tests: Dynamic Arbitrary Document Understanding, RAG Retrieval, Grounded Evidence,
Independent Assessment (No Copied Decisions), Priority, Risk, Safety, and Offline Fallback.
"""

import unittest
import json
from ai.models import ClaimInput, ClaimOutput, EvidenceItem, DocumentExtractionResult
from ai.document_extractor import GeminiDocumentExtractor, extract_document
from ai.rag_engine import RAGRetrievalEngine, retrieve_claim_evidence
from ai.analyzer import ClaimAnalyzer, analyze_claim, analyze_document
from ai.sample_claims import NEW_CLAIM_DEMO, SAMPLE_CLAIMS, RAW_DOCUMENT_INTAKE_SAMPLE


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

    def test_1_new_claim_demo_analysis_and_retrieval(self):
        """Test 1: New claim (CLM-NEW-001) retrieves relevant precedents CLM-1021 & CLM-1088 as evidence."""
        res = analyze_claim(NEW_CLAIM_DEMO)
        
        self.assertEqual(res["claim_id"], "CLM-NEW-001")
        self.assertEqual(res["claim_type"], "Motor")
        self.assertEqual(res["claim_amount"], 750000.0)
        
        # Verify retrieved evidence contains expected historical motor claims
        sources = [e["source"] for e in res["retrieved_evidence"]]
        self.assertTrue(any("CLM-1021" in s or "CLM-1088" in s for s in sources))
        
        # Verify missing Repair Estimate is detected
        self.assertIn("Repair Estimate", res["missing_documents"])
        self.assertEqual(res["priority"], "HIGH")
        self.assertIn(res["risk_level"], ["MEDIUM", "HIGH"])

    def test_2_independent_assessment_not_copied(self):
        """Test 2: Ensure priority and risk are calculated independently and NOT copied from historical records."""
        # Create a clean low-value minor claim
        clean_claim = {
            "claim_id": "CLM-CLEAN-TEST",
            "claim_type": "Motor",
            "claim_amount": 15000,
            "incident": "Minor bumper scratch in parking lot",
            "description": "Minor bumper scratch incurred while parking vehicle at low speed.",
            "previous_claims": 0,
            "submitted_documents": ["Claim Form", "Driving License", "Vehicle Registration", "Repair Estimate"],
            "required_documents": ["Claim Form", "Driving License", "Vehicle Registration", "Repair Estimate"]
        }

        res_clean = analyze_claim(clean_claim)
        
        # The clean claim must evaluate to LOW risk and LOW priority, regardless of any retrieved high-risk precedents
        self.assertEqual(res_clean["risk_level"], "LOW")
        self.assertEqual(res_clean["priority"], "LOW")
        self.assertEqual(len(res_clean["missing_documents"]), 0)

    def test_3_evidence_structure_and_similarity(self):
        """Test 3: Final ClaimOutput contains retrieved_evidence array with similarity and relevance reason."""
        result = analyze_claim(NEW_CLAIM_DEMO)
        self.assertIn("retrieved_evidence", result)
        self.assertIsInstance(result["retrieved_evidence"], list)
        self.assertGreaterEqual(len(result["retrieved_evidence"]), 2)
        
        for ev in result["retrieved_evidence"]:
            self.assertIn("type", ev)
            self.assertIn("source", ev)
            self.assertIn("content", ev)
            self.assertIn("similarity", ev)
            self.assertGreaterEqual(ev["similarity"], 0.0)
            self.assertLessEqual(ev["similarity"], 1.0)

    def test_4_dynamic_document_understanding_extraction(self):
        """Test 4: Dynamic document understanding extracts structured fields from raw document text."""
        extracted = extract_document(RAW_DOCUMENT_INTAKE_SAMPLE)
        
        self.assertEqual(extracted["claim_type"], "Motor")
        self.assertEqual(extracted["claim_amount"], 750000.0)
        self.assertEqual(extracted["incident_date"], "2026-08-14")
        self.assertEqual(extracted["previous_claims"], 2)
        self.assertIn("FIR", extracted["submitted_documents"])
        self.assertIn("Vehicle RC", extracted["submitted_documents"])
        self.assertIn("damage_area", extracted["vehicle_information"])

    def test_5_new_normal_claim_scenario(self):
        """Test 5: New Normal / Fast-Track Motor Claim (CLM-NEW-002)."""
        res = analyze_claim(SAMPLE_CLAIMS[1])
        
        self.assertEqual(res["claim_id"], "CLM-NEW-002")
        self.assertEqual(res["risk_level"], "LOW")
        self.assertEqual(res["priority"], "LOW")
        self.assertEqual(len(res["missing_documents"]), 0)
        self.assertIn("Fast-track", res["recommended_action"])

    def test_6_new_missing_document_health_scenario(self):
        """Test 6: New Health Claim with Missing Hospital Bill (CLM-NEW-003)."""
        res = analyze_claim(SAMPLE_CLAIMS[2])
        
        self.assertEqual(res["claim_id"], "CLM-NEW-003")
        self.assertIn("Itemized Hospital Bill", res["missing_documents"])
        self.assertIn("Request missing documents", res["recommended_action"])

    def test_7_new_repeated_claims_property_scenario(self):
        """Test 7: New Repeated-Claim High-Risk Property Anomaly (CLM-NEW-004)."""
        res = analyze_claim(SAMPLE_CLAIMS[3])
        
        self.assertEqual(res["claim_id"], "CLM-NEW-004")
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
            "description": "Suspected fraudulent collision reported with fake damage receipts",
            "previous_claims": 5
        })
        all_text = (res["summary"] + " " + res["recommended_action"] + " " + " ".join(res["reasons"])).lower()
        self.assertNotIn("customer is fraudulent", all_text)
        self.assertNotIn("committed fraud", all_text)

    def test_9_direct_document_to_analysis_pipeline(self):
        """Test 9: Direct end-to-end pipeline from arbitrary document intake -> Dynamic RAG Analysis."""
        res = analyze_document(
            document=RAW_DOCUMENT_INTAKE_SAMPLE,
            claim_id="CLM-NEW-001"
        )
        self.assertEqual(res["claim_id"], "CLM-NEW-001")
        self.assertEqual(res["claim_type"], "Motor")
        self.assertEqual(res["claim_amount"], 750000.0)
        self.assertEqual(res["priority"], "HIGH")
        self.assertIn("Repair Estimate", res["missing_documents"])
        self.assertGreaterEqual(len(res["retrieved_evidence"]), 2)


if __name__ == "__main__":
    unittest.main()
