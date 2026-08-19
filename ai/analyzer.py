"""
AI Claim Intelligence Analyzer with Dynamic Multimodal Intake & RAG Grounding.
Orchestrates: Arbitrary New Document -> Gemini Understanding -> RAG Retrieval -> Grounded Reasoning -> Safety.
"""

from typing import Union, Dict, Any, Optional, List
import os
import re
from .models import ClaimInput, ClaimOutput, EvidenceItem, DocumentExtractionResult
from .document_extractor import GeminiDocumentExtractor
from .rag_engine import RAGRetrievalEngine
from .reasoning import GeminiRAGReasoningEngine


class ClaimAnalyzer:
    """
    Main RAG-Grounded Claims Intelligence Engine.
    Dynamically analyzes arbitrary new uploaded documents (PDF, Scan, Image, Text)
    without relying on any pre-existing database for the current claim.
    """

    def __init__(self, enable_llm: bool = True):
        self.enable_llm = enable_llm
        self.rag_engine = RAGRetrievalEngine()

    def analyze(
        self,
        claim_data: Union[Dict[str, Any], ClaimInput, str, bytes, os.PathLike],
        raw_document_content: Optional[Union[str, bytes]] = None,
        mime_type: Optional[str] = None
    ) -> ClaimOutput:
        """
        Analyze an arbitrary new claim dynamically.
        
        Args:
            claim_data: Dict, ClaimInput, raw text string, bytes, or file path.
            raw_document_content: Optional raw document bytes or text for multimodal extraction.
            mime_type: Optional MIME type (e.g., 'application/pdf', 'image/jpeg', 'text/plain').
            
        Returns:
            ClaimOutput adhering strictly to the shared contract with grounded evidence.
        """
        # Case A: Explicit raw document content passed
        if raw_document_content is not None:
            extracted: DocumentExtractionResult = GeminiDocumentExtractor.extract_from_content(
                raw_document_content,
                mime_type=mime_type
            )
            claim_id = claim_data.get("claim_id", "CLM-NEW") if isinstance(claim_data, dict) else "CLM-NEW"
            claim_input = extracted.to_claim_input(claim_id=claim_id)

        # Case B: claim_data is a file path or raw bytes
        elif isinstance(claim_data, bytes) or (isinstance(claim_data, (str, os.PathLike)) and os.path.exists(str(claim_data))):
            extracted = GeminiDocumentExtractor.extract_from_content(claim_data, mime_type=mime_type)
            claim_input = extracted.to_claim_input(claim_id="CLM-NEW")

        # Case C: claim_data is unstructured document text
        elif isinstance(claim_data, str) and ("\n" in claim_data or len(claim_data) > 80):
            extracted = GeminiDocumentExtractor.extract_from_content(claim_data, mime_type="text/plain")
            claim_input = extracted.to_claim_input(claim_id="CLM-NEW")

        # Case D: Standard pre-parsed dictionary
        elif isinstance(claim_data, dict):
            claim_input = ClaimInput.from_dict(claim_data)

        # Case E: Already a ClaimInput instance
        elif isinstance(claim_data, ClaimInput):
            claim_input = claim_data

        else:
            raise ValueError(f"Unsupported claim input type: {type(claim_data)}")

        # Step 2: RAG Retrieval (Historical Claims + Policy Rules + Settlement Precedents)
        evidence: List[EvidenceItem] = self.rag_engine.retrieve_evidence(claim_input)

        # Step 3: Gemini Grounded Reasoning
        output: Optional[ClaimOutput] = None
        if self.enable_llm:
            output = GeminiRAGReasoningEngine.reason_with_gemini(claim_input, evidence)

        # Step 4: Deterministic Fallback if Gemini is offline
        if output is None:
            output = GeminiRAGReasoningEngine.reason_with_rules_fallback(claim_input, evidence)

        # Step 5: Enforce Safety Guardrails
        output = self._apply_safety_guardrails(output)

        return output

    def _apply_safety_guardrails(self, output: ClaimOutput) -> ClaimOutput:
        """Enforce strict non-accusatory decision support wording."""
        def sanitize(text: str) -> str:
            t = str(text)
            t = re.sub(r"\b(is|committed|guilty of)\s+fraud\b", "presents elevated risk indicators", t, flags=re.IGNORECASE)
            t = re.sub(r"\bfraudulent\b", "high-risk indicator", t, flags=re.IGNORECASE)
            t = re.sub(r"\bfraud\b", "potential risk indicator", t, flags=re.IGNORECASE)
            t = re.sub(r"\bscam\b", "anomaly", t, flags=re.IGNORECASE)
            return t

        output.summary = sanitize(output.summary)
        output.recommended_action = sanitize(output.recommended_action)
        output.reasons = [sanitize(r) for r in output.reasons]
        return output


# Global default instance
_default_analyzer = ClaimAnalyzer()


def analyze_claim(
    claim_data: Union[Dict[str, Any], ClaimInput, str, bytes, os.PathLike],
    raw_document_content: Optional[Union[str, bytes]] = None,
    mime_type: Optional[str] = None,
    as_dict: bool = True
) -> Union[Dict[str, Any], ClaimOutput]:
    """
    Main entry point for dynamic claim analysis.
    """
    output = _default_analyzer.analyze(
        claim_data=claim_data,
        raw_document_content=raw_document_content,
        mime_type=mime_type
    )
    if as_dict:
        return output.to_dict()
    return output


def analyze_document(
    document: Union[str, bytes, os.PathLike],
    mime_type: Optional[str] = None,
    claim_id: str = "CLM-NEW",
    as_dict: bool = True
) -> Union[Dict[str, Any], ClaimOutput]:
    """
    Direct end-to-end entry point: Uploaded Document -> Gemini Extraction -> RAG -> Final Output.
    """
    output = _default_analyzer.analyze(
        claim_data={"claim_id": claim_id},
        raw_document_content=document,
        mime_type=mime_type
    )
    if as_dict:
        return output.to_dict()
    return output
