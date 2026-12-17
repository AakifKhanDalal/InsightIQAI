import { NavLink } from "react-router-dom";
import { LayoutDashboard, Database, Settings, Sparkles } from "lucide-react";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/datasets", label: "My Datasets", icon: Database },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function Sidebar() {
  return (
    <aside className="w-64 shrink-0 bg-navy-900 border-r border-slate-800/80 min-h-screen p-4 hidden md:flex flex-col">
      <div className="flex items-center gap-2.5 px-3 py-2 mb-6">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-blue to-brand-violet flex items-center justify-center font-bold text-white">
          IQ
        </div>
        <div>
          <p className="font-semibold text-white leading-tight">InsightIQ AI</p>
          <p className="text-[11px] text-slate-400">Analytics Platform</p>
        </div>
      </div>

      <nav className="space-y-1 flex-1">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition ${
                isActive
                  ? "bg-brand-blue/15 text-blue-400 border border-blue-500/30"
                  : "text-slate-300 hover:bg-navy-800 hover:text-white"
              }`
            }
          >
            <Icon className="w-4 h-4" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="p-3 rounded-xl bg-navy-800/70 border border-slate-700/50 text-xs text-slate-400">
        <Sparkles className="w-4 h-4 text-brand-violet mb-1" />
        Open any dataset to launch Profiling, EDA, AutoML, Anomalies, XAI & Gemini Chat.
      </div>
    </aside>
  );
}