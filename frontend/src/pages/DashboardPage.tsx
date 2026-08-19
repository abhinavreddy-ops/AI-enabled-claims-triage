import { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { DashboardStats } from '../types/claim';
import { 
  Files, 
  Activity,
  CheckCircle,
  XCircle,
  Clock,
  Plus
} from 'lucide-react';
import { PriorityBadge } from '../components/Badges';
import { Link, useNavigate } from 'react-router-dom';

export function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    api.getDashboardStats().then(data => {
      setStats(data);
      setLoading(false);
    });
  }, []);

  if (loading || !stats) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">Officer Claims Dashboard</h1>
          <p className="text-sm text-slate-500">Overview of all submitted claims</p>
        </div>
        <button
          onClick={() => navigate('/claims/new')}
          className="flex items-center px-4 py-2.5 bg-primary-600 hover:bg-primary-700 text-white rounded-lg font-medium transition-colors shadow-sm"
        >
          <Plus className="w-5 h-5 mr-2" />
          Add New Claim
        </button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <Card title="Total Claims" value={stats.totalClaims} icon={Activity} color="text-blue-600" bg="bg-blue-100" />
        <Card title="Pending" value={stats.pending} icon={Clock} color="text-orange-600" bg="bg-orange-100" />
        <Card title="Under Review" value={stats.underReview} icon={Files} color="text-purple-600" bg="bg-purple-100" />
        <Card title="Accepted" value={stats.accepted} icon={CheckCircle} color="text-emerald-600" bg="bg-emerald-100" />
        <Card title="Rejected" value={stats.rejected} icon={XCircle} color="text-red-600" bg="bg-red-100" />
      </div>

      {/* Claims Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-slate-800">Recent Claims</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 uppercase bg-slate-50 border-b border-slate-200">
              <tr>
                <th className="px-6 py-3">Claim ID</th>
                <th className="px-6 py-3">Policy Number</th>
                <th className="px-6 py-3">Claim Type</th>
                <th className="px-6 py-3">Claimant</th>
                <th className="px-6 py-3">Amount</th>
                <th className="px-6 py-3">Date</th>
                <th className="px-6 py-3">Priority</th>
                <th className="px-6 py-3">Risk Score</th>
                <th className="px-6 py-3">Status</th>
                <th className="px-6 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {stats.recentClaims.map((item) => (
                <tr key={item.claim.claimId} className="border-b border-slate-100 hover:bg-slate-50 transition-colors">
                  <td className="px-6 py-4 font-medium text-slate-800">
                    {item.claim.claimId}
                  </td>
                  <td className="px-6 py-4 text-slate-600">{item.claim.policyNumber}</td>
                  <td className="px-6 py-4 text-slate-600">{item.claim.claimType}</td>
                  <td className="px-6 py-4 text-slate-800 font-medium">{item.claim.claimantName}</td>
                  <td className="px-6 py-4 text-slate-800 font-medium">₹{item.claim.claimAmount.toLocaleString()}</td>
                  <td className="px-6 py-4 text-slate-600">{item.claim.incidentDate}</td>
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
                  <td className="px-6 py-4 text-right">
                    <Link 
                      to={`/claims/${item.claim.claimId}`}
                      className="inline-flex items-center justify-center px-3 py-1.5 border border-primary-600 text-primary-600 hover:bg-primary-50 rounded-md text-sm font-medium transition-colors"
                    >
                      View
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function Card({ title, value, icon: Icon, color, bg }: { title: string, value: number, icon: any, color: string, bg: string }) {
  return (
    <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm flex items-center gap-4">
      <div className={`w-12 h-12 rounded-full ${bg} flex items-center justify-center shrink-0`}>
        <Icon className={`w-6 h-6 ${color}`} />
      </div>
      <div>
        <p className="text-sm font-medium text-slate-500 mb-1">{title}</p>
        <p className="text-2xl font-bold text-slate-800">{value.toLocaleString()}</p>
      </div>
    </div>
  );
}
