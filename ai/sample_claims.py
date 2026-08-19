"""
Sample realistic insurance claims and raw document test cases for RAG Claims Engine.
Covers Normal, High-Value, Missing Documents, Repeated Claims, and Raw Multimodal inputs.
"""

# Structured Claim Scenarios
SAMPLE_CLAIMS = [
    # 1. Normal / Fast-Track Claim
    {
        "claim_id": "CLM-4004",
        "claim_type": "Motor",
        "claim_amount": 18500,
        "policy_coverage": 400000,
        "description": "Minor cracked windshield replacement from gravel impact on city road.",
        "submitted_documents": [
            "Claim Form",
            "Driving License",
            "Vehicle RC",
            "Repair Estimate"
        ],
        "previous_claims": 0,
        "customer_history": {
            "tenure_years": 5,
            "is_vip": True
        },
        "policy_tenure_months": 48
    },
    # 2. High-Value Claim (ICU / Emergency Surgery)
    {
        "claim_id": "CLM-2002",
        "claim_type": "Health",
        "claim_amount": 420000,
        "policy_coverage": 500000,
        "description": "Emergency admission in ICU following acute cardiac event and emergency angioplasty surgery.",
        "submitted_documents": [
            "Claim Form",
            "Hospital Discharge Summary",
            "Itemized Hospital Bill",
            "Doctor Prescription",
            "Diagnostic Reports"
        ],
        "required_documents": [
            "Claim Form",
            "Hospital Discharge Summary",
            "Itemized Hospital Bill",
            "Doctor Prescription",
            "Diagnostic Reports"
        ],
        "previous_claims": 0,
        "customer_history": {
            "tenure_years": 4,
            "is_vip": True
        },
        "policy_tenure_months": 36
    },
    # 3. Missing Documents Claim
    {
        "claim_id": "CLM-1001",
        "claim_type": "Motor",
        "claim_amount": 350000,
        "policy_coverage": 500000,
        "description": "High-value highway accident with major front-end collision. Vehicle towed to workshop.",
        "submitted_documents": [
            "Claim Form",
            "Driving License",
            "Vehicle RC"
        ],
        "required_documents": [
            "Claim Form",
            "Driving License",
            "Vehicle RC",
            "Repair Estimate",
            "FIR"
        ],
        "previous_claims": 0,
        "customer_history": {
            "tenure_years": 2,
            "is_vip": False
        },
        "policy_tenure_months": 14
    },
    # 4. Repeated Claims / High Risk Anomaly
    {
        "claim_id": "CLM-3003",
        "claim_type": "Property",
        "claim_amount": 850000,
        "policy_coverage": 800000,
        "description": "Commercial warehouse roof collapse and fire damage. Claim amount exceeds sum insured. Filed 2 weeks after policy purchase.",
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
        "previous_claims": 3,
        "customer_history": {
            "tenure_years": 0.2,
            "previous_claims_count": 3
        },
        "policy_tenure_months": 1
    }
]

# Raw Document Text Sample (Simulating OCR / Scanned Intake)
RAW_DOCUMENT_INTAKE_SAMPLE = """
FIRST INTIMATION OF MOTOR VEHICLE ACCIDENT & LOSS ASSESSMENT
Policy Number: POL-MOTOR-9921448
Claimant Name: Rajesh Kumar
Date of Loss: 2026-08-14
Location: National Highway 44, Milepost 82

Description of Incident:
Vehicle sustained heavy frontal collision impact after colliding with a stationary commercial trailer during dense fog on the highway. Front radiator crushed, engine block damaged, vehicle was towed to authorized service center.
Estimated Repair Cost / Claim Amount: INR 350,000

Enclosed Documents:
- Signed Claim Form
- Driver's License Copy
- Vehicle Registration Certificate (RC)

Note: FIR is currently registered with local police station and repair estimate is awaited from workshop.
"""
