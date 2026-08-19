import { NavLink } from 'react-router-dom';
import { LayoutDashboard, FileText, Settings, HelpCircle, ShieldAlert, Upload } from 'lucide-react';
import { cn } from '../lib/utils';

export function Sidebar() {
  const navItems = [
    { icon: LayoutDashboard, label: 'Dashboard', path: '/' },
    { icon: FileText, label: 'Claims', path: '/claims' },
    { icon: Upload, label: 'Upload Claim', path: '/upload' },
    { icon: ShieldAlert, label: 'Risk Analysis', path: '/risk' },
    { icon: Settings, label: 'Settings', path: '/settings' },
  ];

  return (
    <aside className="w-64 bg-slate-900 text-slate-300 flex flex-col h-full border-r border-slate-800">
      <div className="h-16 flex items-center px-6 border-b border-slate-800 mb-6">
        <div className="flex items-center gap-2 text-white">
          <ShieldAlert className="w-6 h-6 text-primary-500" />
          <span className="font-semibold text-lg tracking-wide">ClaimGuard AI</span>
        </div>
      </div>
      <nav className="flex-1 px-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 px-3 py-2 rounded-md transition-colors text-sm font-medium",
                isActive 
                  ? "bg-slate-800 text-white" 
                  : "hover:bg-slate-800/50 hover:text-white"
              )
            }
          >
            <item.icon className="w-5 h-5" />
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 mt-auto border-t border-slate-800">
        <a href="#" className="flex items-center gap-3 px-3 py-2 rounded-md hover:bg-slate-800/50 hover:text-white transition-colors text-sm font-medium">
          <HelpCircle className="w-5 h-5" />
          Help & Support
        </a>
      </div>
    </aside>
  );
}
