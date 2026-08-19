"""
Gemini Multimodal Document Understanding Engine for Arbitrary New Claims.
Extracts structured claim JSON directly from any new PDF, scan, image, or raw text intake.
Includes deterministic rule-based fallback when Gemini API is offline.
"""

import os
import re
import json
import base64
import urllib.request
import urllib.error
from typing import Optional, Dict, Any, Union
from .models import DocumentExtractionResult

GEMINI_EXTRACTOR_PROMPT = """
You are an expert insurance claims document analyst.
Extract structured information from the provided arbitrary claim document (PDF, scanned document, image, or text).
Do NOT rely on any pre-existing database for this claim; extract all data strictly from the uploaded content.

Return a STRICT JSON object with these EXACT keys:
{
  "claim_type": "Motor" | "Health" | "Property" | "Life" | "Travel" | "General",
  "claim_amount": number (total claimed or estimated damage amount, e.g. 750000),
  "incident_description": string (detailed factual narrative of what occurred),
  "incident_date": string (date of accident/loss in YYYY-MM-DD or descriptive string),
  "previous_claims": integer (count of previous claims mentioned, or 0 if none),
  "submitted_documents": array of strings (names of documents attached or enclosed with this intake),
  "vehicle_information": {
    "make_model": string or null,
    "registration_number": string or null,
    "chassis_or_vin": string or null,
    "damage_area": string or null
  },
  "other_relevant_information": {
    "policy_number": string or null,
    "claimant_name": string or null,
    "hospital_or_clinic": string or null,
    "police_station_or_fir": string or null,
    "policy_coverage": number or null,
    "policy_tenure_months": integer or null
  }
}
"""


class GeminiDocumentExtractor:
    """Extracts structured claim data dynamically from any new arbitrary document."""

    @classmethod
    def extract_from_content(
        cls,
        content: Union[str, bytes, os.PathLike],
        mime_type: Optional[str] = None,
        filename: Optional[str] = None
    ) -> DocumentExtractionResult:
        """
        Extract structured claim data dynamically from an arbitrary new document.
        Supports file paths, raw bytes (PDF/Image), or text intakes.
        """
        # If a filepath is provided, read bytes
        if isinstance(content, (str, os.PathLike)) and os.path.exists(str(content)):
            path_str = str(content)
            filename = os.path.basename(path_str)
            ext = os.path.splitext(path_str)[1].lower()
            if ext == ".pdf":
                mime_type = "application/pdf"
            elif ext in [".jpg", ".jpeg"]:
                mime_type = "image/jpeg"
            elif ext == ".png":
                mime_type = "image/png"
            elif ext == ".webp":
                mime_type = "image/webp"
            else:
                mime_type = "text/plain"

            with open(path_str, "rb") as f:
                content = f.read()

        if mime_type is None:
            mime_type = "application/pdf" if isinstance(content, bytes) else "text/plain"

        api_key = os.getenv("GEMINI_API_KEY")

        if api_key:
            try:
                gemini_res = cls._call_gemini_multimodal(content, mime_type, api_key)
                if gemini_res:
                    return gemini_res
            except Exception:
                pass  # Fallback to deterministic extraction on any error

        # Deterministic extraction fallback
        text_content = content if isinstance(content, str) else content.decode("utf-8", errors="ignore")
        return cls._deterministic_extract(text_content, filename)

    @classmethod
    def _call_gemini_multimodal(
        cls,
        content: Union[str, bytes],
        mime_type: str,
        api_key: str
    ) -> Optional[DocumentExtractionResult]:
        """Call Gemini REST API with multimodal inline data."""
        model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}

        parts = [{"text": GEMINI_EXTRACTOR_PROMPT}]

        if isinstance(content, str):
            parts.append({"text": f"Uploaded Claim Document:\n{content}"})
        elif isinstance(content, bytes):
            b64_data = base64.b64encode(content).decode("utf-8")
            parts.append({
                "inline_data": {
                    "mime_type": mime_type,
                    "data": b64_data
                }
            })

        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.1
            }
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=8) as response:
            if response.status != 200:
                return None
            res_body = json.loads(response.read().decode("utf-8"))
            raw_text = res_body["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)

            return DocumentExtractionResult(
                claim_type=str(parsed.get("claim_type", "General")),
                claim_amount=float(parsed.get("claim_amount", 0.0)),
                incident_description=str(parsed.get("incident_description") or parsed.get("description", "")),
                incident_date=str(parsed.get("incident_date") or parsed.get("accident_date", "Unknown")),
                previous_claims=int(parsed.get("previous_claims", 0)),
                submitted_documents=[str(d) for d in parsed.get("submitted_documents", [])],
                vehicle_information=dict(parsed.get("vehicle_information", {})),
                other_relevant_information=dict(parsed.get("other_relevant_information", {})),
                raw_extraction=raw_text
            )

    @classmethod
    def _deterministic_extract(cls, text: str, filename: Optional[str] = None) -> DocumentExtractionResult:
        """Deterministic parser for arbitrary new document text."""
        text_lower = text.lower()

        # 1. Determine claim type
        claim_type = "General"
        if any(w in text_lower for w in ["vehicle", "car", "motor", "accident", "collision", "bumper", "towed", "windshield", "trailer", "truck"]):
            claim_type = "Motor"
        elif any(w in text_lower for w in ["hospital", "patient", "icu", "surgery", "discharge", "medical", "doctor", "angioplasty", "cardiac"]):
            claim_type = "Health"
        elif any(w in text_lower for w in ["building", "property", "warehouse", "fire damage", "roof", "burglary", "flood"]):
            claim_type = "Property"
        elif any(w in text_lower for w in ["death", "life insurance", "nominee", "deceased"]):
            claim_type = "Life"
        elif any(w in text_lower for w in ["flight", "baggage", "travel", "boarding pass"]):
            claim_type = "Travel"

        # 2. Extract claim amount
        amount = 0.0
        amount_patterns = [
            r"(?:inr|rs\.?|₹|\$)\s*([\d,]+(?:\.\d+)?)",
            r"(?:amount|loss|claimed|estimate|cost|bill)\s*(?:is|of|:)?\s*(?:inr|rs\.?|₹|\$)?\s*([\d,]+(?:\.\d+)?)",
            r"\b([\d]{4,9})\b"
        ]
        for pat in amount_patterns:
            matches = re.findall(pat, text_lower)
            if matches:
                for m in matches:
                    try:
                        clean_str = m.replace(",", "")
                        val = float(clean_str)
                        if 100 <= val <= 100000000:
                            amount = val
                            break
                    except (ValueError, TypeError):
                        continue
                if amount > 0:
                    break

        # 3. Extract incident date
        date_match = re.search(r"\b(\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b", text)
        incident_date = date_match.group(1) if date_match else "Recent"

        # 4. Extract previous claims count
        prev_claims = 0
        prev_match = re.search(r"(?:previous|prior)\s+claims?(?:\s+(?:on\s+record|history|count|detected))?\s*[:\s\-]*(\d+)", text_lower)
        if prev_match:
            try:
                prev_claims = int(prev_match.group(1))
            except ValueError:
                prev_claims = 0
        elif re.search(r"\b(\d+)\s+previous\s+claims?\b", text_lower):
            m = re.search(r"\b(\d+)\s+previous\s+claims?\b", text_lower)
            try:
                prev_claims = int(m.group(1))
            except ValueError:
                prev_claims = 0

        # 5. Extract submitted documents mentioned
        submitted_docs = []
        enclosed_match = re.search(
            r"(?:enclosed\s+documents?|submitted\s+documents?|attachments?|documents\s+attached)\s*[:\-]\s*(.*?)(?=\n\s*(?:note|description|details|estimated|\Z))",
            text,
            flags=re.IGNORECASE | re.DOTALL
        )
        target_doc_text = enclosed_match.group(1).lower() if enclosed_match else text_lower

        doc_cues = {
            "Claim Form": ["claim form", "intimation form", "signed form"],
            "Driving License": ["driving license", "driver's license", "license copy", "dl copy", "dl"],
            "Vehicle RC": ["vehicle registration certificate", "registration certificate", "rc copy", "rc"],
            "Repair Estimate": ["repair estimate", "garage estimate", "garage quotation", "repair quotation"],
            "FIR": ["police first information report", "first information report", "police report", "fir copy", "fir"],
            "Hospital Discharge Summary": ["hospital discharge summary", "discharge summary", "discharge card"],
            "Itemized Hospital Bill": ["itemized hospital bill", "hospital bill", "itemized bill", "final bill"],
            "Doctor Prescription": ["doctor prescription", "prescription copy", "prescription"],
            "Damage Photos": ["damage photos", "damage pictures", "photographs", "site photos"],
            "Property Ownership Document": ["property ownership document", "ownership proof", "title deed"]
        }

        for doc_name, cues in doc_cues.items():
            if any(cue in target_doc_text for cue in cues):
                line_match = re.search(rf".*({('|'.join(re.escape(c) for c in cues))}).*", text_lower)
                if line_match:
                    line_str = line_match.group(0)
                    if any(neg in line_str for neg in ["awaited", "pending", "missing", "not submitted", "yet to receive"]):
                        continue
                submitted_docs.append(doc_name)

        if not submitted_docs:
            submitted_docs.append("Claim Form")

        # 6. Extract description block
        desc_match = re.search(
            r"(?:description\s*(?:of\s+incident)?|incident\s+details|details)\s*[:\-]\s*(.*?)(?=\n\s*(?:estimated|enclosed|documents|note|enclosed\s+documents|police|claimant|\Z))",
            text,
            flags=re.IGNORECASE | re.DOTALL
        )
        if desc_match:
            incident_description = " ".join(desc_match.group(1).strip().split())
        else:
            meaningful_lines = [l.strip() for l in text.split("\n") if len(l.strip()) > 25 and not any(k in l.lower() for k in ["policy number", "date of loss", "claimant name"])]
            incident_description = meaningful_lines[0] if meaningful_lines else text.strip()[:200]

        # 7. Extract vehicle details
        veh_info = {}
        reg_match = re.search(r"\b([a-z]{2}[0-9]{1,2}[a-z]{1,3}[0-9]{3,4})\b", text_lower)
        if reg_match:
            veh_info["registration_number"] = reg_match.group(1).upper()
        if "radiator" in text_lower or "engine" in text_lower or "bumper" in text_lower or "front" in text_lower:
            veh_info["damage_area"] = "Frontal impact & mechanical damage"

        # 8. Extract other relevant info
        other_info = {}
        pol_match = re.search(r"\b(pol[-_0-9a-z]+|policy\s*#?\s*[:\s]*([0-9a-z\-]+))\b", text_lower)
        if pol_match:
            other_info["policy_number"] = pol_match.group(0).upper()

        fir_match = re.search(r"\b(fir\s*#?\s*[:\s]*([0-9a-z\/]+))\b", text_lower)
        if fir_match:
            other_info["police_station_or_fir"] = fir_match.group(0).upper()

        return DocumentExtractionResult(
            claim_type=claim_type,
            claim_amount=amount,
            incident_description=incident_description,
            incident_date=incident_date,
            previous_claims=prev_claims,
            submitted_documents=submitted_docs,
            vehicle_information=veh_info,
            other_relevant_information=other_info,
            raw_extraction=text[:300]
        )


def extract_document(
    content: Union[str, bytes, os.PathLike],
    mime_type: Optional[str] = None,
    filename: Optional[str] = None
) -> Dict[str, Any]:
    """Convenience function for dynamic document extraction."""
    return GeminiDocumentExtractor.extract_from_content(content, mime_type, filename).to_dict()
