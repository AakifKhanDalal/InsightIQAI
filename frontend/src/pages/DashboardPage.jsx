import { useEffect, useState } from "react";
import { Database, Rows3, Columns3, Cpu, AlertTriangle } from "lucide-react";
import api from "../services/api";

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/dashboard/stats")
      .then((res) => setStats(res.data))
      .catch(() => setError("Failed to load dashboard metrics."));
  }, []);

  if (error) {
    return (
      <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300">
        {error}
      </div>
    );
  }

  if (!stats) {
    return <div className="text-slate-400">Loading dashboard metrics...</div>;
  }

  const cards = [
    { label: "Total Datasets", value: stats.total_datasets, icon: Database },
    { label: "Records Analyzed", value: stats.total_records_analyzed, icon: Rows3 },
    { label: "Columns Processed", value: stats.total_columns_processed, icon: Columns3 },
    { label: "Models Trained", value: stats.models_trained, icon: Cpu },
    { label: "Detected Anomalies", value: stats.detected_anomalies, icon: AlertTriangle },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Analytics Overview</h1>
        <p className="text-sm text-slate-400 mt-1">
          Live metrics computed from your PostgreSQL workspace records.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {cards.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="bg-navy-900 border border-slate-800 rounded-xl p-4 flex flex-col justify-between"
          >
            <div className="flex items-center justify-between text-slate-400 mb-3">
              <span className="text-xs font-medium">{label}</span>
              <Icon className="w-4 h-4 text-brand-blue" />
            </div>
            <p className="text-2xl font-bold text-white">{value.toLocaleString()}</p>
          </div>
        ))}
      </div>

      <div className="bg-navy-900 border border-slate-800 rounded-xl p-6">
        <h2 className="text-base font-semibold text-white mb-4">Recent Activity</h2>
        <ul className="space-y-3">
          {stats.recent_activities.map((item) => (
            <li
              key={item.id}
              className="flex items-center justify-between border-b border-slate-800/70 pb-3 last:border-0 last:pb-0"
            >
              <div>
                <p className="text-sm font-medium text-slate-200">{item.title}</p>
                <p className="text-xs text-slate-400">{item.detail}</p>
              </div>
              <span className="text-xs text-slate-500">
                {new Date(item.timestamp).toLocaleString()}
              </span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}