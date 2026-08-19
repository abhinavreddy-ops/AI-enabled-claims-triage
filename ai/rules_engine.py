"""
Deterministic Rules Engine for Insurance Claim Analysis.
Provides reliable, zero-dependency, rule-based scoring, missing document detection,
explainable risk evaluation, and team routing.
"""

from typing import List, Dict, Any, Tuple, Set
import re
from .models import ClaimInput, ClaimOutput


# Standard required documents by claim type
DEFAULT_REQUIRED_DOCS: Dict[str, List[str]] = {
    "motor": [
        "Claim Form",
        "Driving License",
        "Vehicle RC",
        "Repair Estimate"
    ],
    "health": [
        "Claim Form",
        "Hospital Discharge Summary",
        "Itemized Hospital Bill",
        "Doctor Prescription"
    ],
    "property": [
        "Claim Form",
        "Damage Photos",
        "Property Ownership Document",
        "Repair Estimate"
    ],
    "life": [
        "Death Certificate",
        "Original Policy Document",
        "Claimant ID Proof",
        "Medical Records"
    ],
    "travel": [
        "Claim Form",
        "Boarding Pass / Tickets",
        "Passport Copy",
        "Incident / Medical Report"
    ],
    "general": [
        "Claim Form",
        "Identity Proof",
        "Payment Receipt / Invoice"
    ]
}

# Document synonym patterns for fuzzy document matching
DOC_SYNONYMS: Dict[str, List[str]] = {
    "claim form": ["claim form", "claim application", "intimation form", "form"],
    "driving license": ["driving license", "driver license", "dl", "driving licence", "driver licence"],
    "vehicle rc": ["vehicle rc", "registration certificate", "rc", "rc book", "vehicle registration"],
    "repair estimate": ["repair estimate", "estimate", "garage estimate", "quotation", "repair quote", "repair bill"],
    "fir": ["fir", "police report", "first information report", "police fir", "police complaint", "gd entry"],
    "hospital discharge summary": ["hospital discharge summary", "discharge summary", "discharge card", "discharge report", "hospital discharge"],
    "itemized hospital bill": ["itemized hospital bill", "hospital bill", "itemized bill", "final bill", "medical bill", "hospital invoices"],
    "doctor prescription": ["doctor prescription", "prescription", "consultation notes", "doctor advice"],
    "diagnostic reports": ["diagnostic reports", "lab reports", "test reports", "mri report", "x-ray report", "investigation reports"],
    "damage photos": ["damage photos", "photos", "damage pictures", "photographs", "site photos"],
    "property ownership document": ["property ownership document", "ownership proof", "title deed", "tax receipt", "lease agreement"],
    "death certificate": ["death certificate", "death proof", "municipal death certificate"],
    "original policy document": ["original policy document", "policy bond", "policy document", "policy schedule"],
    "claimant id proof": ["claimant id proof", "id proof", "aadhar", "aadhaar", "pan card", "identity proof"],
    "medical records": ["medical records", "treatment records", "medical history", "hospital records"],
    "boarding pass / tickets": ["boarding pass", "tickets", "flight ticket", "boarding pass / tickets", "travel ticket"],
    "passport copy": ["passport copy", "passport", "visa copy"],
    "incident / medical report": ["incident report", "medical report", "travel doctor report", "incident / medical report"],
    "identity proof": ["identity proof", "id proof", "national id", "passport", "aadhaar", "driving license"],
    "payment receipt / invoice": ["payment receipt", "invoice", "payment receipt / invoice", "receipt", "bill"],
    "police/fire report": ["police report", "fire report", "police/fire report", "fire brigade report", "fir"]
}


class RulesEngine:
    """Deterministic rule-based insurance claim analyzer."""

    @staticmethod
    def _normalize_text(text: str) -> str:
        """Normalize string for robust comparison."""
        return re.sub(r"[^a-z0-9]", " ", str(text).lower()).strip()

    @classmethod
    def match_document(cls, submitted_doc: str, required_doc: str) -> bool:
        """Check if submitted document matches required document via synonyms."""
        norm_sub = cls._normalize_text(submitted_doc)
        norm_req = cls._normalize_text(required_doc)

        if norm_req in norm_sub or norm_sub in norm_req:
            return True

        # Check synonym table
        for canonical, synonyms in DOC_SYNONYMS.items():
            canonical_norm = cls._normalize_text(canonical)
            if canonical_norm == norm_req or any(cls._normalize_text(syn) == norm_req for syn in synonyms):
                for syn in synonyms:
                    if cls._normalize_text(syn) in norm_sub or norm_sub in cls._normalize_text(syn):
                        return True

        return False

    @classmethod
    def detect_missing_documents(
        cls,
        claim_type: str,
        description: str,
        submitted_documents: List[str],
        explicit_required_docs: List[str] = None
    ) -> List[str]:
        """Detect missing documents comparing submitted against required documents."""
        norm_type = claim_type.lower().strip()
        
        # Determine base required documents
        if explicit_required_docs is not None and len(explicit_required_docs) > 0:
            required = list(explicit_required_docs)
        else:
            required = list(DEFAULT_REQUIRED_DOCS.get(norm_type, DEFAULT_REQUIRED_DOCS["general"]))

        # Context-dependent extra requirements
        desc_lower = description.lower()
        
        # FIR requirement for theft, fatal, major accidents, fire or burglary
        if any(w in desc_lower for w in ["theft", "stolen", "burglary", "robbery", "fatal", "death", "fire", "hit and run", "third party"]):
            if not any(cls.match_document(r, "FIR") for r in required):
                required.append("FIR")

        # Diagnostic Reports for surgeries/critical health
        if norm_type == "health" and any(w in desc_lower for w in ["surgery", "operation", "icu", "critical", "cancer", "cardiac"]):
            if not any(cls.match_document(r, "Diagnostic Reports") for r in required):
                required.append("Diagnostic Reports")

        missing = []
        for req_doc in required:
            is_present = any(cls.match_document(sub_doc, req_doc) for sub_doc in submitted_documents)
            if not is_present:
                missing.append(req_doc)

        return missing

    @classmethod
    def calculate_priority(
        cls,
        claim_type: str,
        claim_amount: float,
        policy_coverage: float,
        description: str,
        customer_history: Dict[str, Any] = None
    ) -> Tuple[int, str, List[str]]:
        """
        Calculate Priority Score (0-100) and Level (LOW, MEDIUM, HIGH, CRITICAL).
        Returns: (priority_score, priority_level, priority_factors)
        """
        score = 15  # baseline
        factors = []
        desc_lower = description.lower()

        # Factor 1: Claim Amount
        if claim_amount > 2000000:
            score += 40
            factors.append("Very high claim value exceeding INR 2,000,000")
        elif claim_amount >= 500000:
            score += 30
            factors.append("High claim value exceeding INR 500,000")
        elif claim_amount >= 250000:
            score += 25
            factors.append("High claim value exceeding INR 250,000")
        elif claim_amount >= 100000:
            score += 18
            factors.append("Moderate claim value exceeding INR 100,000")
        elif claim_amount >= 25000:
            score += 10
        else:
            score += 5

        # Factor 2: Severity & Emergency Context
        emergency_keywords = [
            "icu", "emergency", "cardiac", "stroke", "critical condition",
            "life support", "fatal", "death", "severe trauma", "casualty"
        ]
        major_incident_keywords = [
            "total loss", "total damage", "vehicle totalled", "head-on collision", "front-end collision",
            "frontal collision", "major collision", "collision", "highway accident", "major accident",
            "major road accident", "road accident", "accident", "building collapse", "major fire",
            "structural damage", "flooded", "destroyed"
        ]

        if any(k in desc_lower for k in emergency_keywords):
            score += 35
            factors.append("Urgent medical/emergency intervention indicated")
        elif any(k in desc_lower for k in major_incident_keywords):
            score += 25
            factors.append("Severe loss/major incident category identified")

        # Factor 3: Urgency & Customer Impact
        urgency_keywords = ["stranded", "towed", "highway", "urgent", "cashless pending", "displaced", "immediate assistance"]
        if any(k in desc_lower for k in urgency_keywords):
            score += 12
            factors.append("High urgency and immediate customer impact")

        # Factor 4: Coverage ratio
        if policy_coverage > 0 and claim_amount >= policy_coverage * 0.7:
            score += 10
            factors.append("Claim amount represents substantial portion of policy coverage")

        # Factor 5: Customer Loyalty / VIP status
        if customer_history:
            tenure = customer_history.get("tenure_years", 0)
            vip = customer_history.get("is_vip", False)
            if vip or tenure >= 5:
                score += 8
                factors.append("Valued policyholder priority service")

        # Clamp score between 0 and 100
        score = max(5, min(100, score))

        # Determine level
        if score >= 90:
            level = "CRITICAL"
        elif score >= 70:
            level = "HIGH"
        elif score >= 40:
            level = "MEDIUM"
        else:
            level = "LOW"

        return score, level, factors

    @classmethod
    def calculate_risk(
        cls,
        claim_type: str,
        claim_amount: float,
        policy_coverage: float,
        description: str,
        missing_documents: List[str],
        previous_claims: Any,
        policy_tenure_months: int = None,
        customer_history: Dict[str, Any] = None
    ) -> Tuple[int, str, List[str]]:
        """
        Calculate Risk Score (0-100) and Level (LOW, MEDIUM, HIGH) with explainable reasons.
        Adheres to non-accusatory, decision-support guidelines.
        Returns: (risk_score, risk_level, explainable_reasons)
        """
        score = 10  # baseline
        reasons = []
        desc_lower = description.lower()

        # 1. Claim Amount Anomalies
        if policy_coverage > 0 and claim_amount > policy_coverage:
            score += 35
            reasons.append("Claim amount exceeds the sanctioned policy coverage limit")
        elif policy_coverage > 0 and claim_amount == policy_coverage:
            score += 15
            reasons.append("Claim amount exactly matches 100% of the policy coverage limit")
        elif claim_amount >= 1000000:
            score += 20
            reasons.append("High claim amount warrants elevated scrutiny")
        elif claim_amount >= 350000:
            score += 15
            reasons.append("High claim amount")

        # 2. Previous Claim Frequency
        num_previous = 0
        if isinstance(previous_claims, list):
            num_previous = len(previous_claims)
        elif isinstance(previous_claims, (int, float)):
            num_previous = int(previous_claims)
        elif isinstance(customer_history, dict):
            num_previous = customer_history.get("previous_claims_count", 0)

        if num_previous >= 4:
            score += 40
            reasons.append("Multiple previous claims (4+) detected in policyholder history")
        elif num_previous >= 2:
            score += 25
            reasons.append(f"Frequent previous claims history detected ({num_previous} prior claims)")
        elif num_previous == 1:
            score += 5

        # 3. Missing Documentation Risk
        if missing_documents:
            missing_fir = any("fir" in d.lower() or "police" in d.lower() for d in missing_documents)
            missing_medical = any("discharge" in d.lower() or "bill" in d.lower() for d in missing_documents)
            missing_estimate = any("estimate" in d.lower() for d in missing_documents)

            if missing_fir:
                score += 25
                reasons.append("FIR missing")
            if missing_medical and claim_type.lower() == "health":
                score += 20
                reasons.append("Hospital discharge summary or itemized bill missing")
            if missing_estimate and claim_type.lower() in ["motor", "property"]:
                score += 14
                reasons.append("Repair estimate missing")

            # General missing docs reason
            other_missing = [d for d in missing_documents if d.upper() not in ["FIR"] and not ("discharge" in d.lower() or "estimate" in d.lower())]
            for doc in other_missing:
                score += 8
                reasons.append(f"Mandatory document missing: {doc}")

        # 4. Policy Inception / Early Claim Flag
        if policy_tenure_months is not None and policy_tenure_months <= 1:
            score += 20
            reasons.append("Claim filed shortly after policy inception (< 30 days)")
        elif any(k in desc_lower for k in ["new policy", "just purchased", "day after policy"]):
            score += 20
            reasons.append("Early claim pattern identified shortly after policy inception")

        # 5. Potential Inconsistencies or Risk Indicators
        suspicious_cues = [
            ("unlicensed", "Unlicensed driver involved or license verification required"),
            ("expired license", "Expired driving license indicator identified"),
            ("delayed reporting", "Extended time gap observed between incident and claim intimation"),
            ("unattended", "Vehicle or property left unattended under anomalous circumstances"),
            ("no witness", "Incident reported with no independent witnesses or records"),
            ("cash only", "High unverified cash transaction indicated in claim details"),
            ("pre-existing", "Potential pre-existing condition indicator noted in medical notes"),
            ("conflicting", "Conflicting details detected in incident report")
        ]

        for keyword, explanation in suspicious_cues:
            if keyword in desc_lower:
                score += 20
                reasons.append(explanation)

        # Ensure non-empty reasons if risk is elevated
        if not reasons:
            if score >= 35:
                reasons.append("Standard risk factors evaluated with moderate parameters")
            else:
                reasons.append("Standard documentation and normal claim parameters verified")

        # Cleanse and ensure safe, decision-support phrasing
        cleaned_reasons = []
        for r in reasons:
            # Replace accusatory words with neutral, explainable phrasing
            safe_r = r
            safe_r = re.sub(r"\bfraud\b", "potential risk indicator", safe_r, flags=re.IGNORECASE)
            safe_r = re.sub(r"\bfraudulent\b", "high-risk indicator", safe_r, flags=re.IGNORECASE)
            safe_r = re.sub(r"\bscam\b", "anomaly", safe_r, flags=re.IGNORECASE)
            safe_r = re.sub(r"\bcheating\b", "inconsistency", safe_r, flags=re.IGNORECASE)
            if safe_r not in cleaned_reasons:
                cleaned_reasons.append(safe_r)

        # Clamp score
        score = max(5, min(100, score))

        # Determine level
        if score >= 70:
            level = "HIGH"
        elif score >= 36:
            level = "MEDIUM"
        else:
            level = "LOW"

        return score, level, cleaned_reasons

    @classmethod
    def determine_recommendation_and_team(
        cls,
        claim_type: str,
        claim_amount: float,
        priority: str,
        priority_score: int,
        risk_level: str,
        risk_score: int,
        missing_documents: List[str],
        description: str
    ) -> Tuple[str, str, str]:
        """
        Determine recommended_action, assigned_team, and executive summary.
        Returns: (recommended_action, assigned_team, summary)
        """
        norm_type = claim_type.capitalize()
        desc_lower = description.lower()

        # 1. Recommendation
        if missing_documents:
            if risk_level == "HIGH":
                recommended_action = "Request missing documents and route for senior adjuster investigation"
            else:
                recommended_action = "Request missing documents"
        elif risk_level == "HIGH":
            recommended_action = "Potential risk indicators detected; manual investigation recommended"
        elif priority == "CRITICAL" and risk_level == "LOW":
            recommended_action = "Fast-track emergency settlement"
        elif risk_level == "LOW" and claim_amount <= 75000:
            recommended_action = "Fast-track automated settlement"
        elif risk_level == "MEDIUM":
            recommended_action = "Standard adjuster review and verification"
        else:
            recommended_action = "Approve standard settlement"

        # 2. Assigned Team
        if risk_level == "HIGH" and risk_score >= 75:
            assigned_team = "Special Investigation Unit (SIU) Desk"
        elif norm_type == "Motor":
            if priority in ["HIGH", "CRITICAL"] or claim_amount >= 250000:
                assigned_team = "Motor Senior Claims"
            elif risk_level == "LOW" and claim_amount < 50000:
                assigned_team = "Express Motor Settlement Desk"
            else:
                assigned_team = "Motor Claims Team"
        elif norm_type == "Health":
            if priority == "CRITICAL" or any(w in desc_lower for w in ["icu", "cardiac", "critical", "surgery"]):
                assigned_team = "Health Critical Care Unit"
            elif priority == "HIGH" or claim_amount >= 300000:
                assigned_team = "Health Senior Claims Team"
            elif risk_level == "LOW" and claim_amount < 50000:
                assigned_team = "Health Express Triage"
            else:
                assigned_team = "Health Claims Team"
        elif norm_type == "Property":
            if priority in ["HIGH", "CRITICAL"] or claim_amount >= 500000:
                assigned_team = "Property Specialist Desk"
            else:
                assigned_team = "Property Claims Team"
        elif norm_type == "Life":
            assigned_team = "Life Claims Underwriting Desk"
        elif norm_type == "Travel":
            assigned_team = "Travel Assistance & Claims Desk"
        else:
            if priority in ["HIGH", "CRITICAL"]:
                assigned_team = "Senior Claims Triage"
            else:
                assigned_team = "General Claims Triage"

        # 3. Executive Summary
        if missing_documents and risk_level == "HIGH":
            summary = f"High-risk {norm_type.lower()} claim of INR {claim_amount:,.0f} requiring missing documents ({', '.join(missing_documents)}) and comprehensive manual investigation."
        elif missing_documents:
            summary = f"{priority.capitalize()}-priority {norm_type.lower()} claim requiring additional documentation: {', '.join(missing_documents)}."
        elif risk_level == "HIGH":
            summary = f"High-risk {norm_type.lower()} claim of INR {claim_amount:,.0f} with elevated risk indicators flagged for senior claims review."
        elif priority in ["HIGH", "CRITICAL"]:
            summary = f"{priority.capitalize()}-priority {norm_type.lower()} claim of INR {claim_amount:,.0f} verified for urgent processing."
        elif risk_level == "LOW" and claim_amount <= 75000:
            summary = f"Low-risk {norm_type.lower()} claim of INR {claim_amount:,.0f} with complete documentation eligible for fast-track processing."
        else:
            summary = f"Standard {norm_type.lower()} claim of INR {claim_amount:,.0f} categorized with {risk_level.lower()} risk for routine approval."

        return recommended_action, assigned_team, summary

    @classmethod
    def analyze(cls, claim_input: ClaimInput) -> ClaimOutput:
        """Run complete rule-based analysis on claim input."""
        # 1. Missing Documents
        missing_docs = cls.detect_missing_documents(
            claim_type=claim_input.claim_type,
            description=claim_input.description,
            submitted_documents=claim_input.submitted_documents,
            explicit_required_docs=claim_input.required_documents
        )

        # 2. Priority
        priority_score, priority_level, _ = cls.calculate_priority(
            claim_type=claim_input.claim_type,
            claim_amount=claim_input.claim_amount,
            policy_coverage=claim_input.policy_coverage,
            description=claim_input.description,
            customer_history=claim_input.customer_history
        )

        # 3. Risk
        risk_score, risk_level, reasons = cls.calculate_risk(
            claim_type=claim_input.claim_type,
            claim_amount=claim_input.claim_amount,
            policy_coverage=claim_input.policy_coverage,
            description=claim_input.description,
            missing_documents=missing_docs,
            previous_claims=claim_input.previous_claims,
            policy_tenure_months=claim_input.policy_tenure_months,
            customer_history=claim_input.customer_history
        )

        # 4. Recommendation, Team, and Summary
        rec_action, assigned_team, summary = cls.determine_recommendation_and_team(
            claim_type=claim_input.claim_type,
            claim_amount=claim_input.claim_amount,
            priority=priority_level,
            priority_score=priority_score,
            risk_level=risk_level,
            risk_score=risk_score,
            missing_documents=missing_docs,
            description=claim_input.description
        )

        return ClaimOutput(
            claim_id=claim_input.claim_id,
            claim_type=claim_input.claim_type,
            claim_amount=claim_input.claim_amount,
            priority=priority_level,
            priority_score=priority_score,
            risk_level=risk_level,
            risk_score=risk_score,
            missing_documents=missing_docs,
            recommended_action=rec_action,
            assigned_team=assigned_team,
            summary=summary,
            reasons=reasons
        )
