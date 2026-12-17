import { LogOut, Search, Bell } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

export default function Topbar() {
  const { user, logout } = useAuth();

  return (
    <header className="h-16 bg-navy-900/70 backdrop-blur border-b border-slate-800/80 px-6 flex items-center justify-between">
      <div className="relative w-72 hidden sm:block">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
        <input
          type="text"
          placeholder="Search datasets or models..."
          className="w-full bg-navy-800/80 border border-slate-700/70 rounded-lg pl-9 pr-3 py-1.5 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-brand-blue"
        />
      </div>

      <div className="flex items-center gap-4 ml-auto">
        <button className="p-2 rounded-lg text-slate-400 hover:bg-navy-800 hover:text-white transition">
          <Bell className="w-4 h-4" />
        </button>
        <div className="text-right hidden sm:block">
          <p className="text-sm font-medium text-white leading-tight">{user?.full_name}</p>
          <p className="text-xs text-slate-400">{user?.email}</p>
        </div>
        <button
          onClick={logout}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-navy-800 hover:bg-red-500/20 text-slate-300 hover:text-red-300 border border-slate-700/70 text-sm transition"
        >
          <LogOut className="w-4 h-4" />
          <span>Logout</span>
        </button>
      </div>
    </header>
  );
}