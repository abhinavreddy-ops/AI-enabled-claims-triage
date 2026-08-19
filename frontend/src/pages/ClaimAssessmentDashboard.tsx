import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../services/api';
import type { FullClaimResponse } from '../types/claim';
import { 
  ArrowLeft, FileText, CheckCircle, XCircle, 
  Activity, ShieldAlert, Files, AlertTriangle, 
  Info, ShieldCheck, Database, Calendar
} from 'lucide-react';
import { PriorityBadge } from '../components/Badges';

export function ClaimAssessmentDashboard() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<FullClaimResponse | null>(null);
  const [loading, setLoading] = useState(true);
  
  const [showApproveModal, setShowApproveModal] = useState(false);
  const [showRejectModal, setShowRejectModal] = useState(false);
  const [rejectReason, setRejectReason] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const loadData = () => {
    if (id) {
      api.getClaim(id).then(res => {
        setData(res);
        setLoading(false);
      });
    }
  };

  useEffect(() => {
    loadData();
  }, [id]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-[60vh]">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mb-4"></div>
        <p className="text-slate-500">Loading assessment...</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold text-slate-800">Claim not found</h2>
        <Link to="/dashboard" className="text-primary-600 hover:underline mt-4 inline-block">Return to Dashboard</Link>
      </div>
    );
  }

  const { claim, assessment, documents, decisionHistory } = data;

  const handleApprove = async () => {
    setSubmitting(true);
    await api.submitOfficerDecision(claim.claimId, 'APPROVED');
    setShowApproveModal(false);
    setSubmitting(false);
    loadData(); // reload
  };

  const handleReject = async () => {
    if (!rejectReason.trim()) return;
    setSubmitting(true);
    await api.submitOfficerDecision(claim.claimId, 'REJECTED', rejectReason);
    setShowRejectModal(false);
    setSubmitting(false);
    loadData(); // reload
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6 pb-20">
      <div className="flex items-center gap-4 mb-4">
        <Link to="/dashboard" className="p-2 hover:bg-slate-100 rounded-full transition-colors">
          <ArrowLeft className="w-5 h-5 text-slate-600" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Claim Assessment</h1>
          <p className="text-sm text-slate-500">Review AI analysis and make the final decision</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* LEFT COLUMN - 4 spans */}
        <div className="lg:col-span-4 space-y-6">
          
          {/* SECTION A — CLAIM OVERVIEW */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
              Section A — Claim Overview
            </h2>
            <div className="space-y-4">
              <InfoRow label="Claim ID" value={claim.claimId} />
              <InfoRow label="Policy Number" value={claim.policyNumber} />
              <InfoRow label="Claimant Name" value={claim.claimantName} />
              <InfoRow label="Claim Type" value={claim.claimType} />
              <InfoRow label="Claim Amount" value={`₹${claim.claimAmount.toLocaleString()}`} />
              <InfoRow label="Incident Date" value={claim.incidentDate} />
              <div className="pt-2">
                <p className="text-xs text-slate-500 mb-1">Status</p>
                <span className="px-2.5 py-1 rounded bg-slate-100 text-slate-800 text-xs font-bold tracking-wide uppercase border border-slate-200">
                  {claim.status}
                </span>
              </div>
            </div>
          </div>

          {/* DOCUMENTS SECTION */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
              Supporting Documents
            </h2>
            <div className="space-y-3">
              {documents.map((doc, i) => (
                <div key={i} className="flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-lg">
                  <div className="flex items-center gap-3 overflow-hidden">
                    <FileText className="w-5 h-5 text-red-500 shrink-0" />
                    <span className="text-sm font-medium text-slate-700 truncate">{doc.name}</span>
                  </div>
                  <span className="text-xs font-medium px-2 py-0.5 bg-emerald-100 text-emerald-700 rounded border border-emerald-200 shrink-0">
                    {doc.status}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* CLAIM PROCESS TIMELINE */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
              Claim Timeline
            </h2>
            <div className="relative">
              <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-slate-200"></div>
              <div className="space-y-6">
                <TimelineItem title="Claim Submitted" icon={Activity} done />
                <TimelineItem title="Documents Uploaded" icon={Files} done />
                <TimelineItem title="Documents Analyzed" icon={Database} done />
                <TimelineItem title="RAG Assessment Generated" icon={ShieldAlert} done />
                <TimelineItem title="Officer Review" icon={Info} done={claim.status !== 'Under Review'} />
                <TimelineItem 
                  title={claim.status === 'Under Review' ? 'Officer Decision' : claim.status.toUpperCase()} 
                  icon={claim.status === 'Approved' ? CheckCircle : claim.status === 'Rejected' ? XCircle : Calendar} 
                  done={claim.status !== 'Under Review'} 
                  isLast 
                  colorClass={claim.status === 'Approved' ? 'text-emerald-500' : claim.status === 'Rejected' ? 'text-red-500' : 'text-slate-400'}
                />
              </div>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN - 8 spans */}
        <div className="lg:col-span-8 space-y-6">
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* SECTION B — RISK ASSESSMENT */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex flex-col items-center justify-center">
              <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-6 uppercase w-full text-center">
                Section B — Risk Assessment
              </h2>
              <div className="relative w-32 h-32 flex items-center justify-center">
                <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                  <circle cx="50" cy="50" r="45" fill="none" stroke="#f1f5f9" strokeWidth="10" />
                  <circle 
                    cx="50" cy="50" r="45" fill="none" 
                    stroke={assessment.riskScore > 75 ? '#ef4444' : assessment.riskScore > 40 ? '#f59e0b' : '#10b981'} 
                    strokeWidth="10" 
                    strokeDasharray={`${(assessment.riskScore / 100) * 283} 283`} 
                    strokeLinecap="round" 
                  />
                </svg>
                <div className="absolute flex flex-col items-center">
                  <span className="text-3xl font-bold text-slate-800">{assessment.riskScore}</span>
                  <span className="text-xs font-medium text-slate-500">/ 100</span>
                </div>
              </div>
              <p className={`mt-4 font-bold ${assessment.riskScore > 75 ? 'text-red-600' : assessment.riskScore > 40 ? 'text-orange-600' : 'text-emerald-600'}`}>
                {assessment.riskScore > 75 ? 'HIGH RISK' : assessment.riskScore > 40 ? 'MEDIUM RISK' : 'LOW RISK'}
              </p>
            </div>

            {/* SECTION C — PRIORITY */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex flex-col items-center justify-center">
              <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-6 uppercase w-full text-center">
                Section C — Priority
              </h2>
              <div className="flex-1 flex items-center justify-center transform scale-150">
                <PriorityBadge priority={assessment.priority} />
              </div>
            </div>
          </div>

          {/* SECTION D — CLAIM SUMMARY */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
              Section D — Claim Summary
            </h2>
            <p className="text-lg text-slate-700 leading-relaxed font-medium">
              {assessment.summary}
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* SECTION E — EXTRACTED INFORMATION */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
                Section E — Extracted Information
              </h2>
              <div className="space-y-3">
                {Object.entries(assessment.extractedInformation).map(([key, val]) => (
                  <div key={key} className="flex justify-between items-center py-2 border-b border-slate-50 last:border-0">
                    <span className="text-sm text-slate-500">{key}</span>
                    <span className="text-sm font-semibold text-slate-800">{val}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* SECTION F — POLICY INFORMATION */}
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
              <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
                Section F — Policy Information
              </h2>
              <div className="space-y-3 bg-blue-50/50 p-4 rounded-lg border border-blue-100">
                {Object.entries(assessment.policyInformation).map(([key, val]) => (
                  <div key={key} className="flex justify-between items-center">
                    <span className="text-sm text-blue-800/70">{key}</span>
                    <span className="text-sm font-bold text-blue-900">{val}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* SECTION G — RISK FACTORS / FINDINGS */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-4 pb-2 border-b border-slate-100 uppercase">
              Section G — Risk Factors / Findings
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {assessment.riskFactors.map((factor, i) => {
                const isGood = factor.toLowerCase().includes('verified') || factor.toLowerCase().includes('active') || factor.toLowerCase().includes('within') || factor.toLowerCase().includes('consistent');
                return (
                  <div key={i} className="flex items-start gap-3 p-3 bg-slate-50 rounded-lg border border-slate-100">
                    {isGood ? (
                      <CheckCircle className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
                    ) : (
                      <AlertTriangle className="w-5 h-5 text-orange-500 shrink-0 mt-0.5" />
                    )}
                    <span className="text-sm text-slate-700 font-medium">{factor}</span>
                  </div>
                );
              })}
            </div>
          </div>

          {/* SECTION H — RAG EXPLANATION */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 relative overflow-hidden">
            <div className="absolute top-0 right-0 p-4 opacity-10 pointer-events-none">
              <ShieldCheck className="w-24 h-24 text-primary-600" />
            </div>
            <h2 className="text-sm font-bold tracking-wider text-slate-500 mb-2 uppercase flex items-center gap-2">
              Section H — AI-Assisted Claim Analysis
            </h2>
            <p className="text-xs font-semibold text-primary-600 uppercase tracking-widest mb-4">
              AI-generated analysis for officer review
            </p>
            <div className="text-base text-slate-700 leading-relaxed relative z-10 bg-slate-50 p-5 rounded border border-slate-100 border-l-4 border-l-primary-500 italic">
              "{assessment.explanation}"
            </div>
          </div>

          {/* SECTION I — HUMAN DECISION & HISTORY */}
          {decisionHistory ? (
            <div className="bg-slate-900 rounded-xl shadow-lg p-8 text-white relative overflow-hidden">
              <h2 className="text-sm font-bold tracking-wider text-slate-400 mb-6 pb-2 border-b border-slate-800 uppercase">
                Decision History
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 relative z-10">
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wider mb-1">Decision</p>
                  <div className="flex items-center gap-2">
                    {decisionHistory.decision === 'APPROVED' ? <CheckCircle className="w-6 h-6 text-emerald-400" /> : <XCircle className="w-6 h-6 text-red-400" />}
                    <span className={`text-xl font-bold ${decisionHistory.decision === 'APPROVED' ? 'text-emerald-400' : 'text-red-400'}`}>
                      {decisionHistory.decision}
                    </span>
                  </div>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wider mb-1">Decided By</p>
                  <p className="text-lg font-semibold">{decisionHistory.decidedBy}</p>
                </div>
                <div>
                  <p className="text-xs text-slate-400 uppercase tracking-wider mb-1">Date</p>
                  <p className="text-lg font-semibold">{decisionHistory.decisionDate}</p>
                </div>
              </div>
              {decisionHistory.decisionReason && (
                <div className="mt-6 pt-6 border-t border-slate-800 relative z-10">
                  <p className="text-xs text-slate-400 uppercase tracking-wider mb-2">Reason for Rejection</p>
                  <p className="text-slate-200 bg-slate-800 p-4 rounded text-sm">{decisionHistory.decisionReason}</p>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-xl shadow-lg border-2 border-primary-100 p-8">
              <h2 className="text-sm font-bold tracking-wider text-primary-600 mb-2 uppercase text-center">
                Section I — FINAL DECISION
              </h2>
              <h3 className="text-xl font-bold text-slate-800 text-center uppercase tracking-wide mb-2">
                Officer Action Required
              </h3>
              <p className="text-center text-slate-500 mb-8 max-w-md mx-auto">
                Review the claim information and AI analysis above before making your final decision.
              </p>
              
              <div className="flex flex-col sm:flex-row items-center justify-center gap-6">
                <button 
                  onClick={() => setShowApproveModal(true)}
                  className="w-full sm:w-auto px-8 py-4 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold text-lg shadow-lg shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
                >
                  <CheckCircle className="w-6 h-6" />
                  APPROVE CLAIM
                </button>
                <button 
                  onClick={() => setShowRejectModal(true)}
                  className="w-full sm:w-auto px-8 py-4 bg-red-600 hover:bg-red-700 text-white rounded-xl font-bold text-lg shadow-lg shadow-red-600/20 transition-all flex items-center justify-center gap-2"
                >
                  <XCircle className="w-6 h-6" />
                  REJECT CLAIM
                </button>
              </div>
            </div>
          )}

        </div>
      </div>

      {/* MODALS */}
      {showApproveModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 animate-in zoom-in-95 duration-200">
            <div className="w-12 h-12 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mb-4">
              <CheckCircle className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-slate-800 mb-1">Approve Claim?</h2>
            <p className="text-slate-500 mb-6">Are you sure you want to approve this claim?</p>
            
            <div className="bg-slate-50 p-4 rounded-lg mb-6 space-y-2 border border-slate-100">
              <div className="flex justify-between text-sm"><span className="text-slate-500">Claim ID</span><span className="font-semibold text-slate-800">{claim.claimId}</span></div>
              <div className="flex justify-between text-sm"><span className="text-slate-500">Claimant</span><span className="font-semibold text-slate-800">{claim.claimantName}</span></div>
              <div className="flex justify-between text-sm"><span className="text-slate-500">Amount</span><span className="font-semibold text-slate-800">₹{claim.claimAmount.toLocaleString()}</span></div>
            </div>

            <div className="flex gap-3">
              <button 
                onClick={() => setShowApproveModal(false)}
                className="flex-1 px-4 py-2.5 bg-white border border-slate-300 text-slate-700 rounded-lg font-medium hover:bg-slate-50"
                disabled={submitting}
              >
                Cancel
              </button>
              <button 
                onClick={handleApprove}
                disabled={submitting}
                className="flex-1 px-4 py-2.5 bg-emerald-600 text-white rounded-lg font-medium hover:bg-emerald-700 flex justify-center items-center"
              >
                {submitting ? <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : 'Confirm Approval'}
              </button>
            </div>
          </div>
        </div>
      )}

      {showRejectModal && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full p-6 animate-in zoom-in-95 duration-200">
            <div className="w-12 h-12 rounded-full bg-red-100 text-red-600 flex items-center justify-center mb-4">
              <XCircle className="w-6 h-6" />
            </div>
            <h2 className="text-xl font-bold text-slate-800 mb-1">Reject Claim</h2>
            <p className="text-slate-500 mb-6">You must provide a reason for rejecting this claim.</p>
            
            <div className="mb-6">
              <label className="block text-sm font-medium text-slate-700 mb-2">Reason for rejection *</label>
              <textarea 
                className="w-full border border-slate-300 rounded-lg p-3 text-sm focus:ring-2 focus:ring-red-500 focus:border-red-500 outline-none"
                rows={4}
                placeholder="Enter detailed reason here..."
                value={rejectReason}
                onChange={e => setRejectReason(e.target.value)}
              ></textarea>
            </div>

            <div className="flex gap-3">
              <button 
                onClick={() => setShowRejectModal(false)}
                className="flex-1 px-4 py-2.5 bg-white border border-slate-300 text-slate-700 rounded-lg font-medium hover:bg-slate-50"
                disabled={submitting}
              >
                Cancel
              </button>
              <button 
                onClick={handleReject}
                disabled={submitting || !rejectReason.trim()}
                className="flex-1 px-4 py-2.5 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center"
              >
                {submitting ? <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : 'Confirm Rejection'}
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}

function InfoRow({ label, value }: { label: string, value: string | number }) {
  return (
    <div>
      <p className="text-xs text-slate-500 mb-0.5">{label}</p>
      <p className="text-sm font-bold text-slate-800">{value}</p>
    </div>
  );
}

function TimelineItem({ title, icon: Icon, done, isLast = false, colorClass = "text-primary-600" }: { title: string, icon: any, done: boolean, isLast?: boolean, colorClass?: string }) {
  return (
    <div className="relative flex gap-4">
      <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 z-10 ${done ? 'bg-white border-2 border-primary-500' : 'bg-slate-100 border-2 border-slate-200'}`}>
        <Icon className={`w-4 h-4 ${done ? colorClass : 'text-slate-400'}`} />
      </div>
      <div className={`pb-6 ${isLast ? '' : ''}`}>
        <h4 className={`text-sm font-bold mt-1.5 ${done ? 'text-slate-800' : 'text-slate-500'}`}>{title}</h4>
      </div>
    </div>
  );
}
