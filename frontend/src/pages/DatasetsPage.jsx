import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { UploadCloud, Trash2, Sparkles, ArrowRight } from "lucide-react";
import api from "../services/api";

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState([]);
  const [file, setFile] = useState(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);

  const load = () => api.get("/datasets").then((r) => setDatasets(r.data));
  useEffect(() => {
    load();
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    const fd = new FormData();
    fd.append("file", file);
    fd.append("name", name);
    await api.post("/datasets/upload", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    setFile(null);
    setName("");
    setLoading(false);
    load();
  };

  const loadSamples = async () => {
    setLoading(true);
    await api.post("/datasets/samples/load");
    setLoading(false);
    load();
  };

  const remove = async (id) => {
    await api.delete(`/datasets/${id}`);
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">My Datasets</h1>
          <p className="text-sm text-slate-400">Upload CSV/Excel files or load demo datasets.</p>
        </div>
        <button
          onClick={loadSamples}
          disabled={loading}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-violet/20 border border-brand-violet/40 text-violet-300 text-sm hover:bg-brand-violet/30 transition"
        >
          <Sparkles className="w-4 h-4" /> Load Sample Datasets
        </button>
      </div>

      <form
        onSubmit={handleUpload}
        className="bg-navy-900 border border-dashed border-slate-700 rounded-xl p-6 flex flex-col md:flex-row gap-4 items-center"
      >
        <UploadCloud className="w-8 h-8 text-brand-blue shrink-0" />
        <input
          type="text"
          placeholder="Optional dataset name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="bg-navy-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white w-full md:w-56"
        />
        <input
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="text-sm text-slate-300 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:bg-brand-blue file:text-white"
        />
        <button
          type="submit"
          disabled={!file || loading}
          className="px-5 py-2 rounded-lg bg-brand-blue text-white text-sm font-medium disabled:opacity-50"
        >
          {loading ? "Uploading..." : "Upload"}
        </button>
      </form>

      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        {datasets.map((d) => (
          <div key={d.id} className="bg-navy-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between gap-4">
            <div>
              <div className="flex items-start justify-between">
                <h3 className="font-semibold text-white">{d.name}</h3>
                <button onClick={() => remove(d.id)} className="text-slate-500 hover:text-red-400">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
              <p className="text-xs text-slate-400 mt-1">{d.description || d.file_name}</p>
              <div className="flex gap-3 mt-3 text-xs text-slate-300">
                <span className="px-2 py-0.5 rounded bg-navy-800">{d.row_count} rows</span>
                <span className="px-2 py-0.5 rounded bg-navy-800">{d.column_count} cols</span>
                {d.is_sample && <span className="px-2 py-0.5 rounded bg-violet-500/20 text-violet-300">Demo</span>}
              </div>
            </div>
            <Link
              to={`/datasets/${d.id}`}
              className="inline-flex items-center justify-center gap-2 py-2 rounded-lg bg-brand-blue/15 text-blue-400 border border-blue-500/30 text-sm hover:bg-brand-blue/25 transition"
            >
              Open Workspace <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}