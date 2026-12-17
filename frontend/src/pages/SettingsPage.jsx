import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

export default function SettingsPage() {
  const { user, setUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [message, setMessage] = useState("");

  const handleSave = async (e) => {
    e.preventDefault();
    setMessage("");
    const { data } = await api.patch("/users/me", { full_name: fullName });
    setUser(data);
    setMessage("Profile updated successfully.");
  };

  return (
    <div className="max-w-xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Account Settings</h1>
        <p className="text-sm text-slate-400 mt-1">Manage your profile information.</p>
      </div>

      <form
        onSubmit={handleSave}
        className="bg-navy-900 border border-slate-800 rounded-xl p-6 space-y-4"
      >
        {message && (
          <div className="p-3 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm">
            {message}
          </div>
        )}
        <div>
          <label className="block text-sm text-slate-300 mb-1.5">Email</label>
          <input
            type="email"
            disabled
            value={user?.email || ""}
            className="w-full bg-navy-950 border border-slate-800 rounded-lg px-3.5 py-2.5 text-sm text-slate-400"
          />
        </div>
        <div>
          <label className="block text-sm text-slate-300 mb-1.5">Full name</label>
          <input
            type="text"
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full bg-navy-800 border border-slate-700 rounded-lg px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-brand-blue"
          />
        </div>
        <button
          type="submit"
          className="px-5 py-2 rounded-lg bg-brand-blue hover:bg-blue-500 text-white text-sm font-medium transition"
        >
          Save Changes
        </button>
      </form>
    </div>
  );
}