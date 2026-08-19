import type { PriorityLevel, RiskLevel } from '../types/claim';
import { cn } from '../lib/utils';

export function PriorityBadge({ priority }: { priority: PriorityLevel }) {
  const styles = {
    CRITICAL: 'bg-rose-600 text-white border-rose-700 animate-pulse shadow-sm shadow-rose-500/50',
    HIGH: 'bg-red-100 text-red-800 border-red-200',
    MEDIUM: 'bg-amber-100 text-amber-800 border-amber-200',
    LOW: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  };

  return (
    <span className={cn("px-2.5 py-0.5 rounded-full text-xs font-semibold border", styles[priority])}>
      {priority}
    </span>
  );
}

export function RiskBadge({ risk }: { risk: RiskLevel }) {
  const styles = {
    CRITICAL: 'bg-rose-600 text-white border-rose-700 animate-pulse shadow-sm shadow-rose-500/50',
    HIGH: 'bg-red-100 text-red-800 border-red-200',
    MEDIUM: 'bg-amber-100 text-amber-800 border-amber-200',
    LOW: 'bg-emerald-100 text-emerald-800 border-emerald-200',
  };

  return (
    <span className={cn("px-2.5 py-0.5 rounded-full text-xs font-semibold border", styles[risk])}>
      {risk} RISK
    </span>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const isApproved = status.toUpperCase() === 'APPROVED' || status.toUpperCase() === 'ACCEPTED';
  const isRejected = status.toUpperCase() === 'REJECTED';
  const isPending = status.toUpperCase() === 'PENDING' || status.toUpperCase() === 'NEW';
  
  const style = isApproved ? 'bg-emerald-100 text-emerald-800 border-emerald-200' :
                isRejected ? 'bg-red-100 text-red-800 border-red-200' :
                isPending ? 'bg-blue-100 text-blue-800 border-blue-200' :
                'bg-slate-100 text-slate-800 border-slate-200';

  return (
    <span className={cn("px-2.5 py-0.5 rounded-full text-xs font-semibold border", style)}>
      {status}
    </span>
  );
}
