"""
Test script for the new dynamic claim document processing pipeline.
Tests uploading synthetic_claim_1.txt and synthetic_claim_2.txt directly to POST /api/claims/upload.
"""

from pathlib import Path
from services.document_service import process_uploaded_document

def test_dynamic_pipeline():
    docs_dir = Path(__file__).parent / "test_documents"
    
    doc1 = docs_dir / "synthetic_claim_1.txt"
    doc2 = docs_dir / "synthetic_claim_2.txt"
    
    print("--- TESTING SYNTHETIC CLAIM DOCUMENT 1 ---")
    with open(doc1, "rb") as f:
        bytes1 = f.read()
    res1 = process_uploaded_document(bytes1, doc1.name)
    print(res1.model_dump_json(indent=2))
    
    print("\n--- TESTING SYNTHETIC CLAIM DOCUMENT 2 ---")
    with open(doc2, "rb") as f:
        bytes2 = f.read()
    res2 = process_uploaded_document(bytes2, doc2.name)
    print(res2.model_dump_json(indent=2))

if __name__ == "__main__":
    test_dynamic_pipeline()
