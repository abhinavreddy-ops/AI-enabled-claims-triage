"""
Claims router — handles claims listing, getting, document uploading, and dynamic AI analysis.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from models.schemas import (
    Claim,
    ClaimAnalysis,
    AnalyzeRequest,
    ClaimCreateRequest,
    DynamicClaimAnalysis,
    ErrorResponse,
)
from services import claims_service, ai_service, document_service

router = APIRouter(prefix="/claims", tags=["Claims"])


@router.get("", response_model=list[Claim])
async def list_claims():
    """Return all claims."""
    return claims_service.get_all_claims()


@router.get(
    "/{claim_id}",
    response_model=Claim,
    responses={404: {"model": ErrorResponse}},
)
async def get_claim(claim_id: str):
    """Return a single claim by ID."""
    claim = claims_service.get_claim_by_id(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail=f"Claim '{claim_id}' not found")
    return claim


@router.post(
    "/upload",
    response_model=DynamicClaimAnalysis,
    status_code=200,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
)
async def upload_claim_document(file: UploadFile = File(...)):
    """
    Dynamic Pipeline for previously unseen claim documents:
    Accepts PDF / Image / Text file upload -> Document AI extraction -> RAG evidence -> Dynamic Risk/Priority AI Analysis -> Persists & Returns Result.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename.")

    try:
        content = await file.read()
        analysis = document_service.process_uploaded_document(content, file.filename)
        return analysis
    except Exception as e:
        print(f"❌ Document pipeline failure: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")


@router.post(
    "/analyze",
    response_model=ClaimAnalysis,
    responses={
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def analyze_claim(request: AnalyzeRequest):
    """
    Run AI analysis on an existing claim ID.
    """
    claim = claims_service.get_claim_by_id(request.claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail=f"Claim '{request.claim_id}' not found")

    try:
        result = ai_service.analyze_claim(claim)
        return result
    except Exception as e:
        print(f"❌ Error during analyze_claim: {e}")
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Please try again later.",
        )
