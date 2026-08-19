"""
Knowledge Base Corpus for RAG-grounded Claims Intelligence.
Contains rich domain data: Historical Claims, Policy Guidelines, and Settlement Precedents.
"""

from typing import List, Dict, Any

# 1. Historical Claims Corpus
HISTORICAL_CLAIMS: List[Dict[str, Any]] = [
    {
        "id": "CLM-1021",
        "claim_type": "Motor",
        "claim_amount": 320000,
        "description": "Highway collision with heavy truck. Severe frontal damage and bumper destruction.",
        "risk_level": "MEDIUM",
        "priority": "HIGH",
        "outcome": "Settled at INR 295,000 after repair estimate verification and FIR validation.",
        "documents": ["Claim Form", "Driving License", "Vehicle RC", "Repair Estimate", "FIR"],
        "tags": ["highway", "collision", "front damage", "towed", "fir"]
    },
    {
        "id": "CLM-1044",
        "claim_type": "Motor",
        "claim_amount": 15000,
        "description": "Minor bumper dent and paint scratch incurred during mall parking.",
        "risk_level": "LOW",
        "priority": "LOW",
        "outcome": "Fast-tracked settlement approved within 4 hours at INR 14,200.",
        "documents": ["Claim Form", "Driving License", "Vehicle RC", "Repair Estimate"],
        "tags": ["parking", "minor dent", "scratch", "fast-track"]
    },
    {
        "id": "CLM-1089",
        "claim_type": "Motor",
        "claim_amount": 750000,
        "description": "Vehicle reported stolen from unmonitored street overnight. Claim filed 4 days after policy renewal. FIR missing.",
        "risk_level": "HIGH",
        "priority": "HIGH",
        "outcome": "Transferred to SIU desk. Mandatory FIR requested before settlement.",
        "documents": ["Claim Form", "Driving License"],
        "tags": ["theft", "stolen", "missing fir", "siu", "high risk"]
    },
    {
        "id": "CLM-2015",
        "claim_type": "Health",
        "claim_amount": 450000,
        "description": "Emergency ICU admission for severe acute myocardial infarction and coronary stent placement.",
        "risk_level": "LOW",
        "priority": "CRITICAL",
        "outcome": "Priority emergency settlement approved at INR 430,000 against hospital discharge summary and bills.",
        "documents": ["Claim Form", "Hospital Discharge Summary", "Itemized Hospital Bill", "Doctor Prescription", "Diagnostic Reports"],
        "tags": ["icu", "cardiac", "stent", "emergency", "surgery", "critical"]
    },
    {
        "id": "CLM-2088",
        "claim_type": "Health",
        "claim_amount": 120000,
        "description": "Elective cosmetic laser surgery claimed under emergency trauma category. Itemized bill missing.",
        "risk_level": "HIGH",
        "priority": "LOW",
        "outcome": "Claim rejected under Section 6.1 (Cosmetic Exclusion) following medical audit.",
        "documents": ["Claim Form", "Doctor Prescription"],
        "tags": ["elective", "cosmetic", "missing bill", "audit", "exclusion"]
    },
    {
        "id": "CLM-3042",
        "claim_type": "Property",
        "claim_amount": 920000,
        "description": "Commercial warehouse electrical short circuit fire causing inventory destruction. Policy issued 3 weeks prior.",
        "risk_level": "HIGH",
        "priority": "HIGH",
        "outcome": "Forensic surveyor audit conducted; payout approved after verifying books and fire brigade report.",
        "documents": ["Claim Form", "Damage Photos", "Property Ownership Document", "Repair Estimate", "Police/Fire Report"],
        "tags": ["fire", "warehouse", "early claim", "surveyor", "fire report"]
    },
    {
        "id": "CLM-4018",
        "claim_type": "Motor",
        "claim_amount": 19000,
        "description": "Windshield crack caused by flying stones on state expressway.",
        "risk_level": "LOW",
        "priority": "LOW",
        "outcome": "Automated cashless settlement authorized at network garage for INR 18,000.",
        "documents": ["Claim Form", "Driving License", "Vehicle RC", "Repair Estimate"],
        "tags": ["windshield", "glass", "express", "cashless"]
    }
]

# 2. Policy Guidelines Corpus
POLICY_RULES: List[Dict[str, Any]] = [
    {
        "source": "Motor Comprehensive Policy Guidelines (Sec 4.2 - Major Collisions)",
        "claim_type": "Motor",
        "content": "For motor collision claims exceeding INR 100,000 or involving highway towing, an official Police FIR/GD entry and an itemized authorized workshop repair estimate are mandatory before settlement approval.",
        "tags": ["motor", "fir", "collision", "repair estimate", "threshold"]
    },
    {
        "source": "Motor Express Settlement Policy (Sec 2.1 - Fast-Track)",
        "claim_type": "Motor",
        "content": "Claims under INR 50,000 with complete documentation (Claim Form, DL, RC, Estimate) and zero previous claim history in the past 24 months are eligible for automated instant settlement.",
        "tags": ["motor", "fast-track", "express", "minor", "threshold"]
    },
    {
        "source": "Health Insurance Floater Guidelines (Sec 8.1 - Emergency Care)",
        "claim_type": "Health",
        "content": "Emergency admissions (ICU, cardiac events, trauma surgery) must be prioritized under Critical Triage (response SLA < 2 hours). Itemized hospital invoices and final discharge summaries are required for final reimbursement.",
        "tags": ["health", "emergency", "icu", "critical", "sla", "discharge"]
    },
    {
        "source": "Property & Commercial Risk Guidelines (Sec 11.4 - Fire & Inception)",
        "claim_type": "Property",
        "content": "Property damage claims reported within 60 days of policy inception or exceeding the total sum insured require mandatory site surveyor inspection and local Fire/Police department certification.",
        "tags": ["property", "fire", "inception", "early claim", "surveyor"]
    },
    {
        "source": "Anti-Fraud & Special Investigation Guidelines (Sec 1.3 - Risk Triggers)",
        "claim_type": "General",
        "content": "Claims exhibiting 3 or more previous claims, policy inception under 30 days, or missing mandatory police reports must be flagged with elevated risk indicators for human claims adjuster review.",
        "tags": ["risk", "siu", "previous claims", "investigation", "triggers"]
    }
]

# 3. Settlement Precedents Corpus
SETTLEMENT_CASES: List[Dict[str, Any]] = [
    {
        "source": "Settlement Precedent SETTLE-881 (Motor Major Crash)",
        "claim_type": "Motor",
        "content": "Highway collision claim of INR 350,000 with missing FIR initially flagged. Claimant subsequently provided FIR and surveyor estimate, resulting in full approval of INR 335,000.",
        "tags": ["motor", "fir", "highway", "collision", "approval"]
    },
    {
        "source": "Settlement Precedent SETTLE-904 (Health Emergency Angioplasty)",
        "claim_type": "Health",
        "content": "Critical cardiac emergency claim of INR 420,000 with verified discharge summary and stent serial numbers settled within 24 hours under priority cashless protocol.",
        "tags": ["health", "cardiac", "icu", "cashless", "settled"]
    },
    {
        "source": "Settlement Precedent SETTLE-712 (Property Warehouse Loss)",
        "claim_type": "Property",
        "content": "Warehouse roof damage claim exceeding policy coverage by 15%. Adjusted down to maximum sanctioned coverage limit of INR 800,000 after forensic valuation.",
        "tags": ["property", "roof", "coverage limit", "adjusted"]
    },
    {
        "source": "Settlement Precedent SETTLE-319 (Fast-Track Windshield)",
        "claim_type": "Motor",
        "content": "Windshield replacement claim of INR 18,500 settled instantaneously with direct payout to network glass repair partner.",
        "tags": ["motor", "windshield", "fast-track", "glass"]
    }
]
