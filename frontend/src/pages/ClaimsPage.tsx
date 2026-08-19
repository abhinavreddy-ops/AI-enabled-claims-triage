import { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { FullClaimResponse } from '../types/claim';
import { PriorityBadge } from '../components/Badges';
import { Link } from 'react-router-dom';
import { Filter } from 'lucide-react';

export function ClaimsPage() {
  const [claims, setClaims] = useState<FullClaimResponse[]>([]);
  const [loading, setLoading] = useState(true);
  
  const [filterPriority, setFilterPriority] = useState<string>('ALL');
  const [filterStatus, setFilterStatus] = useState<string>('ALL');
  const [filterType, setFilterType] = useState<string>('ALL');

  useEffect(() => {
    api.getClaims().then(data => {
      setClaims(data);
      setLoading(false);
    });
  }, []);

  const filteredClaims = claims.filter(c => {
    if (filterPriority !== 'ALL' && c.assessment.priority !== filterPriority) return false;
    if (filterStatus !== 'ALL' && c.claim.status !== filterStatus) return false;
    if (filterType !== 'ALL' && c.claim.claimType !== filterType) return false;
    return true;
  });

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6 h-full flex flex-col">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-800">Claims Management</h1>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-wrap items-center gap-4">
        <div className="flex items-center text-sm font-medium text-slate-600">
          <Filter className="w-4 h-4 mr-2" />
          Filters:
        </div>
        
        <select 
          className="bg-slate-50 border border-slate-200 text-sm rounded-md px-3 py-1.5 outline-none focus:border-primary-500"
          value={filterPriority}
          onChange={e => setFilterPriority(e.target.value)}
        >
          <option value="ALL">All Priorities</option>
          <option value="CRITICAL">Critical Priority</option>
          <option value="HIGH">High Priority</option>
          <option value="MEDIUM">Medium Priority</option>
          <option value="LOW">Low Priority</option>
        </select>

        <select 
          className="bg-slate-50 border border-slate-200 text-sm rounded-md px-3 py-1.5 outline-none focus:border-primary-500"
          value={filterStatus}
          onChange={e => setFilterStatus(e.target.value)}
        >
          <option value="ALL">All Statuses</option>
          <option value="Under Review">Under Review</option>
          <option value="Approved">Approved</option>
          <option value="Rejected">Rejected</option>
        </select>

        <select 
          className="bg-slate-50 border border-slate-200 text-sm rounded-md px-3 py-1.5 outline-none focus:border-primary-500"
          value={filterType}
          onChange={e => setFilterType(e.target.value)}
        >
          <option value="ALL">All Types</option>
          <option value="Health Insurance">Health Insurance</option>
          <option value="Life Insurance">Life Insurance</option>
          <option value="Road Accident">Road Accident</option>
        </select>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden flex-1 flex flex-col">
        <div className="overflow-x-auto flex-1">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50 border-b border-slate-200 sticky top-0">
              <tr>
                <th className="px-6 py-4">Claim ID</th>
                <th className="px-6 py-4">Policy Number</th>
                <th className="px-6 py-4">Type</th>
                <th className="px-6 py-4">Claimant</th>
                <th className="px-6 py-4">Amount</th>
                <th className="px-6 py-4">Priority</th>
                <th className="px-6 py-4">Risk Score</th>
                <th className="px-6 py-4">Status</th>
              </tr>
            </thead>
            <tbody>
              {filteredClaims.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-6 py-8 text-center text-slate-500">
                    No claims found matching filters.
                  </td>
                </tr>
              ) : (
                filteredClaims.map((item) => (
                  <tr key={item.claim.claimId} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                    <td className="px-6 py-4 font-medium text-primary-600">
                      <Link to={`/claims/${item.claim.claimId}`}>{item.claim.claimId}</Link>
                    </td>
                    <td className="px-6 py-4 text-slate-700">{item.claim.policyNumber}</td>
                    <td className="px-6 py-4 text-slate-700">{item.claim.claimType}</td>
                    <td className="px-6 py-4 text-slate-700 font-medium">{item.claim.claimantName}</td>
                    <td className="px-6 py-4 text-slate-700 font-medium">₹{item.claim.claimAmount.toLocaleString()}</td>
                    <td className="px-6 py-4"><PriorityBadge priority={item.assessment.priority} /></td>
                    <td className="px-6 py-4">
                      <span className={`font-semibold ${
                        item.assessment.riskScore > 75 ? 'text-red-600' : 
                        item.assessment.riskScore > 40 ? 'text-orange-600' : 'text-emerald-600'
                      }`}>
                        {item.assessment.riskScore}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold border ${
                        item.claim.status === 'Approved' ? 'bg-emerald-100 text-emerald-800 border-emerald-200' :
                        item.claim.status === 'Rejected' ? 'bg-red-100 text-red-800 border-red-200' :
                        'bg-slate-100 text-slate-800 border-slate-200'
                      }`}>
                        {item.claim.status}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <div className="px-6 py-4 border-t border-slate-200 bg-slate-50 text-sm text-slate-500 flex justify-between items-center">
          <span>Showing {filteredClaims.length} results</span>
        </div>
      </div>
    </div>
  );
}
