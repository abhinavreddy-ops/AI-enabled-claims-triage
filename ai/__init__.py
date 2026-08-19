"""
AI-Enabled RAG-Grounded Claims Intelligence Engine.
Provides dynamic multimodal document understanding for arbitrary new claims,
vector evidence retrieval, and Gemini-powered decision support.
"""

from .models import ClaimInput, ClaimOutput, EvidenceItem, DocumentExtractionResult
from .rules_engine import RulesEngine
from .document_extractor import GeminiDocumentExtractor, extract_document
from .rag_engine import RAGRetrievalEngine, retrieve_claim_evidence
from .reasoning import GeminiRAGReasoningEngine
from .analyzer import ClaimAnalyzer, analyze_claim, analyze_document

__all__ = [
    "ClaimInput",
    "ClaimOutput",
    "EvidenceItem",
    "DocumentExtractionResult",
    "RulesEngine",
    "GeminiDocumentExtractor",
    "extract_document",
    "RAGRetrievalEngine",
    "retrieve_claim_evidence",
    "GeminiRAGReasoningEngine",
    "ClaimAnalyzer",
    "analyze_claim",
    "analyze_document"
]
