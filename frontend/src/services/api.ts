import type { FullClaimResponse, DashboardStats, PriorityLevel } from '../types/claim';

const mockClaims: FullClaimResponse[] = [
  {
    claim: {
      claimId: "CLM1024",
      policyNumber: "POL10001",
      claimantName: "Rahul Kumar",
      claimType: "Health Insurance",
      claimAmount: 85000,
      incidentDate: "2026-08-10",
      status: "Under Review"
    },
    assessment: {
      riskScore: 28,
      priority: "LOW",
      summary: "The claimant reported hospitalization following an accident. The submitted medical documents indicate a five-day hospitalization.",
      extractedInformation: {
        "Hospital": "Apollo Hospital",
        "Admission Date": "2026-08-08",
        "Discharge Date": "2026-08-13",
        "Treatment": "Surgery",
        "Claimed Amount": "₹85,000"
      },
      policyInformation: {
        "Policy Status": "Active",
        "Coverage": "₹5,00,000"
      },
      riskFactors: [
        "Policy is active",
        "Documents are available",
        "Treatment details are consistent",
        "Claim amount is within policy coverage"
      ],
      explanation: "The submitted documents are consistent with the claim details and no major inconsistencies were identified."
    },
    documents: [
      { name: "Medical_Report.pdf", status: "Verified" },
      { name: "Hospital_Bill.pdf", status: "Verified" },
      { name: "Insurance_Policy.pdf", status: "Verified" }
    ]
  },
  {
    claim: {
      claimId: "CLM1025",
      policyNumber: "POL10002",
      claimantName: "Arjun Reddy",
      claimType: "Road Accident",
      claimAmount: 450000,
      incidentDate: "2026-08-05",
      status: "Under Review"
    },
    assessment: {
      riskScore: 87,
      priority: "HIGH",
      summary: "The claimant reported a severe road accident with significant vehicle damage. The claimed amount is near the maximum policy limit.",
      extractedInformation: {
        "Vehicle Number": "AP09 CD 1234",
        "Accident Location": "Highway 44",
        "Accident Date": "2026-08-05",
        "Claimed Amount": "₹4,50,000"
      },
      policyInformation: {
        "Policy Status": "Active",
        "Coverage": "₹5,00,000"
      },
      riskFactors: [
        "Claim amount is extremely high",
        "Accident report contains missing details",
        "Policy was renewed very recently"
      ],
      explanation: "The claimed amount exceeds typical limits for this type of damage, and some inconsistencies were found in the accident report timeframe."
    },
    documents: [
      { name: "Accident_Report.pdf", status: "Verified" },
      { name: "Police_Report.pdf", status: "Verified" }
    ]
  }
];

const delay = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

export const api = {
  async uploadClaim(files: File[], claimData: any): Promise<string> {
    await delay(3000);

    const newId = `CLM${Math.floor(Math.random() * 10000) + 2000}`;
    const priorities: PriorityLevel[] = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'];
    
    const priority = priorities[Math.floor(Math.random() * priorities.length)];
    const riskScore = Math.floor(Math.random() * 100);

    const newClaim: FullClaimResponse = {
      claim: {
        claimId: newId,
        policyNumber: claimData.policyNumber || "POL-NEW",
        claimantName: claimData.claimantName || "New Claimant",
        claimType: claimData.claimType || "Health Insurance",
        claimAmount: Number(claimData.claimAmount) || 50000,
        incidentDate: claimData.incidentDate || new Date().toISOString().split('T')[0],
        status: "Under Review",
        ...claimData
      },
      assessment: {
        riskScore,
        priority,
        summary: "This is a dynamically generated summary by the RAG system based on the uploaded documents.",
        extractedInformation: {
          "Claimant": claimData.claimantName || "New Claimant",
          "Type": claimData.claimType || "Health Insurance",
          "Amount": `₹${Number(claimData.claimAmount) || 50000}`
        },
        policyInformation: {
          "Policy Status": "Active",
          "Coverage": "₹10,00,000"
        },
        riskFactors: [
          "Document format verified",
          "Amount is within limits",
          "No prior claims found"
        ],
        explanation: `The AI system analyzed the documents and extracted relevant entities. The risk score was determined to be ${riskScore}.`
      },
      documents: files.map(f => ({ name: f.name, status: 'Verified' }))
    };

    mockClaims.unshift(newClaim);
    return newId;
  },

  async getDashboardStats(): Promise<DashboardStats> {
    await delay(400);
    const approved = mockClaims.filter(c => c.claim.status === 'Approved').length;
    const rejected = mockClaims.filter(c => c.claim.status === 'Rejected').length;
    const underReview = mockClaims.filter(c => c.claim.status === 'Under Review').length;

    return {
      totalClaims: 128 + mockClaims.length - 2,
      pending: 24,
      underReview: 17 + underReview,
      accepted: 72 + approved,
      rejected: 15 + rejected,
      recentClaims: [...mockClaims]
    };
  },

  async getClaims(): Promise<FullClaimResponse[]> {
    await delay(300);
    return [...mockClaims];
  },

  async getClaim(id: string): Promise<FullClaimResponse | null> {
    await delay(300);
    const claim = mockClaims.find(c => c.claim.claimId === id);
    return claim || null;
  },

  async submitOfficerDecision(id: string, decision: 'APPROVED' | 'REJECTED', reason?: string): Promise<boolean> {
    await delay(800);
    const claim = mockClaims.find(c => c.claim.claimId === id);
    if (claim) {
      claim.claim.status = decision === 'APPROVED' ? 'Approved' : 'Rejected';
      claim.decisionHistory = {
        decision,
        decidedBy: 'OFFICER',
        decisionDate: new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }),
        decisionReason: reason
      };
      return true;
    }
    return false;
  }
};
