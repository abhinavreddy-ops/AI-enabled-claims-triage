"""
Sample realistic insurance claims and raw document test cases for RAG Claims Engine.
Features the NEW claim demonstration scenario and diverse validation cases.
"""

# 1. Primary Demonstration Claim (Completely NEW Claim)
NEW_CLAIM_DEMO = {
    "claim_id": "CLM-NEW-001",
    "claim_type": "Motor",
    "claim_amount": 750000,
    "policy_coverage": 1000000,
    "incident": "Major road accident",
    "description": "Major road accident on state highway. Vehicle sustained extensive frontal and mechanical damage.",
    "previous_claims": 2,
    "submitted_documents": [
        "FIR",
        "Vehicle Registration"
    ],
    "required_documents": [
        "FIR",
        "Vehicle Registration",
        "Repair Estimate"
    ],
    "customer_history": {
        "tenure_years": 3,
        "is_vip": False
    },
    "policy_tenure_months": 24
}

# 2. Complete Suite of New Claim Scenarios for Testing
SAMPLE_CLAIMS = [
    # Scenario 1: New High-Value Motor Claim with Missing Repair Estimate & 2 Prev Claims
    NEW_CLAIM_DEMO,
    
    # Scenario 2: New Normal Motor Claim (Fast-Track Eligible)
    {
        "claim_id": "CLM-NEW-002",
        "claim_type": "Motor",
        "claim_amount": 18500,
        "policy_coverage": 400000,
        "incident": "Minor scratch & windshield crack",
        "description": "Minor windshield crack and paint scratch incurred during city driving.",
        "previous_claims": 0,
        "submitted_documents": [
            "Claim Form",
            "Driving License",
            "Vehicle Registration",
            "Repair Estimate"
        ],
        "required_documents": [
            "Claim Form",
            "Driving License",
            "Vehicle Registration",
            "Repair Estimate"
        ],
        "customer_history": {
            "tenure_years": 5,
            "is_vip": True
        },
        "policy_tenure_months": 48
    },

    # Scenario 3: New Health Claim with Missing Hospital Bill
    {
        "claim_id": "CLM-NEW-003",
        "claim_type": "Health",
        "claim_amount": 180000,
        "policy_coverage": 500000,
        "incident": "Knee ligament repair surgery",
        "description": "Day-care arthroscopic surgery for knee ligament tear. Discharge summary enclosed, final bill pending.",
        "previous_claims": 1,
        "submitted_documents": [
            "Claim Form",
            "Hospital Discharge Summary",
            "Doctor Prescription"
        ],
        "required_documents": [
            "Claim Form",
            "Hospital Discharge Summary",
            "Itemized Hospital Bill",
            "Doctor Prescription"
        ],
        "policy_tenure_months": 18
    },

    # Scenario 4: New Repeated-Claim High-Risk Property Anomaly
    {
        "claim_id": "CLM-NEW-004",
        "claim_type": "Property",
        "claim_amount": 850000,
        "policy_coverage": 800000,
        "incident": "Warehouse roof collapse & fire",
        "description": "Commercial warehouse roof collapse and fire damage. Claim filed within 3 weeks of policy purchase.",
        "previous_claims": 3,
        "submitted_documents": [
            "Claim Form",
            "Damage Photos"
        ],
        "required_documents": [
            "Claim Form",
            "Damage Photos",
            "Property Ownership Document",
            "Repair Estimate",
            "Police/Fire Report"
        ],
        "customer_history": {
            "previous_claims_count": 3
        },
        "policy_tenure_months": 1
    }
]

# Raw Document Text Sample (Simulating Uploaded PDF/Scan for CLM-NEW-001)
RAW_DOCUMENT_INTAKE_SAMPLE = """
FIRST INTIMATION OF MOTOR VEHICLE ACCIDENT & LOSS ASSESSMENT
Policy Number: POL-MOTOR-9921448
Claimant Name: Rajesh Kumar
Date of Loss: 2026-08-14
Location: National Highway 44, Milepost 82

Description of Incident:
Major road accident on state highway. Vehicle sustained extensive frontal and mechanical damage after collision with a stationary commercial vehicle. Front radiator crushed, engine block damaged, vehicle towed to authorized service center.
Estimated Repair Cost / Claim Amount: INR 750,000
Previous Claims on Record: 2

Enclosed Documents:
- Police First Information Report (FIR)
- Vehicle Registration Certificate (RC)

Note: Detailed itemized repair estimate is currently awaited from the authorized workshop.
"""
