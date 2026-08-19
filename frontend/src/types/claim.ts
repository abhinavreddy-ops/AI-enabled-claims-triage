export type PriorityLevel = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
export type RiskLevel = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
export type ClaimStatus = 'Under Review' | 'Approved' | 'Rejected' | 'Processing';

export interface BaseClaimInfo {
  claimId: string;
  policyNumber: string;
  claimantName: string;
  claimType: string;
  claimAmount: number;
  incidentDate: string;
  status: ClaimStatus;
  
  hospitalName?: string;
  admissionDate?: string;
  dischargeDate?: string;
  treatmentDetails?: string;
  medicalExpenses?: number;
  
  vehicleNumber?: string;
  accidentLocation?: string;
  accidentTime?: string;
  accidentDescription?: string;
  damageAmount?: number;
  
  dateOfDeath?: string;
  causeOfDeath?: string;
  nomineeName?: string;
  relationship?: string;
  
  description?: string;
}

export interface Assessment {
  riskScore: number;
  priority: PriorityLevel;
  summary: string;
  extractedInformation: Record<string, string | number>;
  policyInformation: Record<string, string | number>;
  riskFactors: string[];
  explanation: string;
}

export interface ClaimDocument {
  name: string;
  status: 'Uploaded' | 'Processing' | 'Verified' | 'Failed';
}

export interface DecisionHistory {
  decision: 'APPROVED' | 'REJECTED';
  decidedBy: string;
  decisionDate: string;
  decisionReason?: string;
}

export interface FullClaimResponse {
  claim: BaseClaimInfo;
  assessment: Assessment;
  documents: ClaimDocument[];
  decisionHistory?: DecisionHistory;
}

export interface DashboardStats {
  totalClaims: number;
  pending: number;
  underReview: number;
  accepted: number;
  rejected: number;
  recentClaims: FullClaimResponse[];
}
