import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { FileDown, Play, Send } from "lucide-react";
import api from "../services/api";

const TABS = ["Preview", "Profiling", "EDA", "AutoML & XAI", "Anomalies", "AI Insights"];

export default function DatasetWorkspacePage() {
  const { id } = useParams();
  const [tab, setTab] = useState("Preview");
  const [preview, setPreview] = useState(null);
  const [profile, setProfile] = useState(null);
  const [eda, setEda] = useState(null);
  const [models, setModels] = useState([]);
  const [target, setTarget] = useState("");
  const [anomaly, setAnomaly] = useState(null);
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState([]);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get(`/datasets/${id}/preview`).then((r) => {
      setPreview(r.data);
      if (r.data.columns?.length) setTarget(r.data.columns[r.data.columns.length - 1]);
    });
    api.get(`/datasets/${id}/eda`).then((r) => setEda(r.data));
    api.get(`/datasets/${id}/ml/models`).then((r) => setModels(r.data));
  }, [id]);

  const runProfile = async () => {
    setBusy(true);
    const { data } = await api.post(`/datasets/${id}/profile`);
    setProfile(data);
    setBusy(false);
  };

  const runAutoML = async () => {
    setBusy(true);
    const { data } = await api.post(`/datasets/${id}/ml/train`, { target_column: target });
    setModels(data);
    setBusy(false);
  };

  const runAnomalies = async () => {
    setBusy(true);
    const { data } = await api.post(`/datasets/${id}/anomalies?contamination=0.05`);
    setAnomaly(data);
    setBusy(false);
  };

  const askAI = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    const q = question;
    setQuestion("");
    setChat((c) => [...c, { role: "user", text: q }]);
    const { data } = await api.post(`/datasets/${id}/ai/ask`, { question: q });
    setChat((c) => [...c, { role: "assistant", text: data.answer }]);
  };

  const downloadPdf = async () => {
    const res = await api.get(`/datasets/${id}/report/pdf`, { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = `insightiq_dataset_${id}_report.pdf`;
    a.click();
  };

  if (!preview) return <div className="text-slate-400">Loading workspace...</div>;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">{preview.dataset.name}</h1>
          <p className="text-xs text-slate-400">
            {preview.dataset.row_count} rows · {preview.dataset.column_count} columns
          </p>
        </div>
        <button
          onClick={downloadPdf}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-blue text-white text-sm"
        >
          <FileDown className="w-4 h-4" /> Export PDF Report
        </button>
      </div>

      <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-2">
        {TABS.map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-3.5 py-1.5 rounded-lg text-sm transition ${
              tab === t ? "bg-brand-blue text-white" : "text-slate-400 hover:bg-navy-800"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "Preview" && (
        <div className="overflow-x-auto bg-navy-900 border border-slate-800 rounded-xl">
          <table className="w-full text-xs text-left">
            <thead className="bg-navy-800 text-slate-300">
              <tr>
                {preview.columns.map((c) => (
                  <th key={c} className="px-3 py-2 font-medium whitespace-nowrap">{c}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {preview.rows.map((row, i) => (
                <tr key={i} className="hover:bg-navy-800/40">
                  {preview.columns.map((c) => (
                    <td key={c} className="px-3 py-2 text-slate-300 whitespace-nowrap">
                      {row[c] === null || row[c] === undefined ? "—" : String(row[c])}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "Profiling" && (
        <div className="space-y-4">
          <button onClick={runProfile} disabled={busy} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-violet text-white text-sm">
            <Play className="w-4 h-4" /> {busy ? "Profiling..." : "Run Quality Profile"}
          </button>
          {profile && (
            <div className="bg-navy-900 border border-slate-800 rounded-xl p-6 space-y-4">
              <div className="text-3xl font-bold text-emerald-400">
                Quality Score: {profile.quality_score} / 100
              </div>
              <div className="grid md:grid-cols-3 gap-3 text-sm">
                <div className="p-3 rounded-lg bg-navy-800">Missing: {profile.overview.missing_percentage}%</div>
                <div className="p-3 rounded-lg bg-navy-800">Duplicates: {profile.overview.duplicate_rows}</div>
                <div className="p-3 rounded-lg bg-navy-800">Memory: {profile.overview.memory_usage_kb} KB</div>
              </div>
              <ul className="list-disc pl-5 text-sm text-slate-300 space-y-1">
                {profile.recommendations.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      {tab === "EDA" && eda && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="bg-navy-900 border border-slate-800 rounded-xl p-5">
            <h3 className="text-sm font-semibold text-white mb-3">
              Histogram: {eda.selected_numeric || "N/A"}
            </h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={eda.histogram}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="bin" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip contentStyle={{ background: "#0b1120", border: "1px solid #334155" }} />
                  <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-navy-900 border border-slate-800 rounded-xl p-5">
            <h3 className="text-sm font-semibold text-white mb-3">
              Category Distribution: {eda.selected_categorical || "N/A"}
            </h3>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={eda.category_counts}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" fontSize={11} />
                  <Tooltip contentStyle={{ background: "#0b1120", border: "1px solid #334155" }} />
                  <Bar dataKey="value" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {tab === "AutoML & XAI" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <select
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              className="bg-navy-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white"
            >
              {preview.columns.map((c) => <option key={c} value={c}>Target: {c}</option>)}
            </select>
            <button onClick={runAutoML} disabled={busy} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-blue text-white text-sm">
              <Play className="w-4 h-4" /> {busy ? "Training Models..." : "Train AutoML Pipeline"}
            </button>
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            {models.map((m) => (
              <div key={m.id} className={`bg-navy-900 border rounded-xl p-5 ${m.is_best ? "border-emerald-500/60" : "border-slate-800"}`}>
                <div className="flex justify-between items-center mb-2">
                  <h3 className="font-semibold text-white">{m.algorithm}</h3>
                  {m.is_best && <span className="text-[11px] px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300">Best</span>}
                </div>
                <p className="text-xs text-slate-400 mb-3">{m.problem_type} · {m.training_duration_sec}s</p>
                <pre className="text-xs bg-navy-950 p-3 rounded-lg text-slate-300 overflow-x-auto">
                  {JSON.stringify(m.metrics_json, null, 2)}
                </pre>
                {m.feature_importance_json && Object.keys(m.feature_importance_json).length > 0 && (
                  <div className="mt-3 text-xs text-slate-400">
                    <p className="font-medium text-slate-200 mb-1">Top Features (XAI)</p>
                    {Object.entries(m.feature_importance_json).slice(0, 5).map(([k, v]) => (
                      <div key={k} className="flex justify-between">
                        <span>{k}</span>
                        <span className="text-blue-400">{v}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "Anomalies" && (
        <div className="space-y-4">
          <button onClick={runAnomalies} disabled={busy} className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-amber-600 text-white text-sm">
            <Play className="w-4 h-4" /> {busy ? "Detecting..." : "Run Isolation Forest"}
          </button>
          {anomaly && (
            <div className="bg-navy-900 border border-slate-800 rounded-xl p-5 space-y-3">
              <div className="flex gap-4 text-sm">
                <span className="text-white font-semibold">Anomalies: {anomaly.anomaly_count}</span>
                <span className="text-amber-400">{anomaly.anomaly_percentage}% of {anomaly.total_records} rows</span>
              </div>
              <p className="text-xs text-slate-400">{anomaly.note}</p>
            </div>
          )}
        </div>
      )}

      {tab === "AI Insights" && (
        <div className="bg-navy-900 border border-slate-800 rounded-xl p-5 flex flex-col h-[420px]">
          <div className="flex-1 overflow-y-auto space-y-3 mb-4">
            {chat.length === 0 && (
              <p className="text-sm text-slate-400">
                Ask a question about this dataset (e.g., &quot;Summarize key patterns and data quality issues&quot;).
              </p>
            )}
            {chat.map((m, i) => (
              <div
                key={i}
                className={`p-3 rounded-lg text-sm whitespace-pre-wrap max-w-2xl ${
                  m.role === "user" ? "ml-auto bg-brand-blue text-white" : "bg-navy-800 text-slate-200"
                }`}
              >
                {m.text}
              </div>
            ))}
          </div>
          <form onSubmit={askAI} className="flex gap-2">
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask InsightIQ AI about your dataset..."
              className="flex-1 bg-navy-800 border border-slate-700 rounded-lg px-3.5 py-2 text-sm text-white"
            />
            <button type="submit" className="px-4 py-2 rounded-lg bg-brand-violet text-white">
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
}