"""
Knowledge Base Corpus for RAG-grounded Claims Intelligence.
Contains Historical Claims, Policy Guidelines, and Settlement Precedents used as EVIDENCE ONLY.
"""

from typing import List, Dict, Any

# 1. Historical Claims Corpus (Used strictly as reference evidence, never copied)
HISTORICAL_CLAIMS: List[Dict[str, Any]] = [
    {
        "claim_id": "CLM-1021",
        "claim_type": "Motor",
        "claim_amount": 680000,
        "incident": "Major road accident",
        "previous_claims": 1,
        "missing_documents": ["Repair Estimate"],
        "risk_level": "HIGH",
        "priority": "HIGH",
        "outcome": "Additional documentation requested",
        "description": "High-value motor accident claim with incomplete repair documentation.",
        "documents": ["Claim Form", "Driving License", "Vehicle Registration", "FIR"],
        "tags": ["motor", "major accident", "road accident", "high value", "missing estimate", "repair estimate"]
    },
    {
        "claim_id": "CLM-1045",
        "claim_type": "Motor",
        "claim_amount": 520000,
        "incident": "Vehicle collision",
        "previous_claims": 0,
        "missing_documents": [],
        "risk_level": "LOW",
        "priority": "MEDIUM",
        "outcome": "Settled after standard verification",
        "description": "Standard motor collision claim with complete documentation.",
        "documents": ["Claim Form", "Driving License", "Vehicle Registration", "Repair Estimate", "FIR"],
        "tags": ["motor", "collision", "complete docs", "standard settlement", "moderate value"]
    },
    {
        "claim_id": "CLM-1088",
        "claim_type": "Motor",
        "claim_amount": 790000,
        "incident": "Highway accident",
        "previous_claims": 3,
        "missing_documents": ["FIR"],
        "risk_level": "HIGH",
        "priority": "HIGH",
        "outcome": "Manual investigation recommended",
        "description": "High-value claim with repeated previous claims and missing FIR.",
        "documents": ["Claim Form", "Driving License", "Vehicle Registration", "Repair Estimate"],
        "tags": ["motor", "highway accident", "repeated claims", "high value", "missing fir", "siu"]
    },
    {
        "claim_id": "CLM-1102",
        "claim_type": "Motor",
        "claim_amount": 350000,
        "incident": "Minor collision",
        "previous_claims": 1,
        "missing_documents": [],
        "risk_level": "LOW",
        "priority": "LOW",
        "outcome": "Standard processing",
        "description": "Lower-value collision claim with complete documentation.",
        "documents": ["Claim Form", "Driving License", "Vehicle Registration", "Repair Estimate"],
        "tags": ["motor", "minor collision", "complete docs", "lower value", "routine"]
    },
    {
        "claim_id": "CLM-2015",
        "claim_type": "Health",
        "claim_amount": 450000,
        "incident": "Emergency cardiac surgery",
        "previous_claims": 0,
        "missing_documents": [],
        "risk_level": "LOW",
        "priority": "CRITICAL",
        "outcome": "Priority emergency settlement approved at INR 430,000",
        "description": "Emergency ICU admission for acute myocardial infarction and coronary stent placement.",
        "documents": ["Claim Form", "Hospital Discharge Summary", "Itemized Hospital Bill", "Doctor Prescription", "Diagnostic Reports"],
        "tags": ["health", "cardiac", "icu", "emergency", "surgery", "critical"]
    },
    {
        "claim_id": "CLM-3042",
        "claim_type": "Property",
        "claim_amount": 920000,
        "incident": "Commercial warehouse fire",
        "previous_claims": 2,
        "missing_documents": ["Police/Fire Report"],
        "risk_level": "HIGH",
        "priority": "HIGH",
        "outcome": "Forensic surveyor audit conducted; payout approved after verifying books and fire report",
        "description": "Commercial warehouse electrical short circuit fire causing inventory damage.",
        "documents": ["Claim Form", "Damage Photos", "Property Ownership Document", "Repair Estimate"],
        "tags": ["property", "fire", "warehouse", "surveyor", "high value"]
    }
]

# 2. Policy Guidelines Corpus
POLICY_RULES: List[Dict[str, Any]] = [
    {
        "source": "Motor Comprehensive Policy Guidelines (Sec 4.2 - Repair Estimate)",
        "claim_type": "Motor",
        "content": "Repair estimate from an authorized garage or certified surveyor is mandatory for all motor accidental repair claims before financial approval.",
        "tags": ["motor", "repair estimate", "mandatory document", "accidental repair"]
    },
    {
        "source": "Motor Comprehensive Policy Guidelines (Sec 4.3 - Police FIR)",
        "claim_type": "Motor",
        "content": "Official Police FIR or station GD entry is required for motor accident claims involving major collisions, third-party injuries, or highway incidents.",
        "tags": ["motor", "fir", "police report", "highway", "major accident"]
    },
    {
        "source": "Motor Express Settlement Policy (Sec 2.1 - Fast-Track)",
        "claim_type": "Motor",
        "content": "Claims under INR 50,000 with complete documentation and zero prior claims in the past 24 months qualify for instant automated settlement.",
        "tags": ["motor", "fast-track", "express", "minor", "threshold"]
    },
    {
        "source": "Health Insurance Floater Guidelines (Sec 8.1 - Emergency Care)",
        "claim_type": "Health",
        "content": "Emergency admissions (ICU, cardiac events, trauma surgery) must be prioritized under Critical Triage (response SLA < 2 hours). Itemized hospital invoices and final discharge summaries are required.",
        "tags": ["health", "emergency", "icu", "critical", "sla", "discharge"]
    },
    {
        "source": "Underwriting Risk Guidelines (Sec 1.4 - Multiple Previous Claims)",
        "claim_type": "General",
        "content": "Policyholders with 2 or more previous claims within 24 months require elevated scrutiny and senior adjuster review to assess loss frequency patterns.",
        "tags": ["risk", "previous claims", "repeated claims", "underwriting", "frequency"]
    }
]

# 3. Settlement Precedents Corpus
SETTLEMENT_CASES: List[Dict[str, Any]] = [
    {
        "source": "Settlement Precedent SETTLE-881 (Motor Road Crash)",
        "claim_type": "Motor",
        "content": "High-value road collision claim of INR 680,000 with initially missing repair estimate; settled at INR 645,000 once authorized garage estimate was submitted.",
        "tags": ["motor", "road accident", "repair estimate", "settlement", "payout"]
    },
    {
        "source": "Settlement Precedent SETTLE-904 (Health Emergency)",
        "claim_type": "Health",
        "content": "Critical cardiac emergency claim of INR 420,000 settled within 24 hours under priority cashless protocol.",
        "tags": ["health", "cardiac", "icu", "cashless", "settled"]
    },
    {
        "source": "Settlement Precedent SETTLE-104 (Motor Repeated Claims Review)",
        "claim_type": "Motor",
        "content": "Claimant with 3 prior claims filing INR 790,000 claim: Adjusted to approved repair ceiling after physical inspection by senior surveyor.",
        "tags": ["motor", "repeated claims", "surveyor", "adjusted"]
    }
]
