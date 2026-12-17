import { Link } from "react-router-dom";
import { ArrowRight, BarChart3, Cpu, Sparkles } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-navy-950 text-slate-100 flex flex-col">
      <header className="max-w-6xl w-full mx-auto px-6 py-6 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-brand-blue to-brand-violet flex items-center justify-center font-bold">
            IQ
          </div>
          <span className="font-semibold text-lg">InsightIQ AI</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="px-4 py-2 text-sm text-slate-300 hover:text-white">
            Sign in
          </Link>
          <Link
            to="/register"
            className="px-4 py-2 rounded-lg bg-brand-blue hover:bg-blue-500 text-sm font-medium text-white transition"
          >
            Get Started
          </Link>
        </div>
      </header>

      <main className="flex-1 max-w-5xl mx-auto px-6 flex flex-col items-center justify-center text-center py-16">
        <span className="px-3 py-1 rounded-full bg-brand-violet/15 border border-brand-violet/30 text-violet-300 text-xs mb-6">
          Intelligent Business Analytics & Predictive Intelligence
        </span>
        <h1 className="text-4xl sm:text-6xl font-bold tracking-tight mb-6 bg-gradient-to-r from-white via-blue-100 to-violet-300 bg-clip-text text-transparent">
          Turn Raw Spreadsheets into Executive Decisions
        </h1>
        <p className="text-slate-400 max-w-2xl text-lg mb-8">
          Upload CSV or Excel datasets to run automated profiling, interactive EDA, AutoML model
          comparison, anomaly detection, and Gemini-powered business insights.
        </p>
        <Link
          to="/register"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-brand-blue to-brand-violet text-white font-medium hover:opacity-95 transition"
        >
          Launch Workspace <ArrowRight className="w-4 h-4" />
        </Link>

        <div className="grid md:grid-cols-3 gap-5 mt-16 w-full text-left">
          {[
            {
              icon: BarChart3,
              title: "Automated Profiling & EDA",
              desc: "Instant quality scores, missing value detection, and interactive Plotly charts.",
            },
            {
              icon: Cpu,
              title: "No-Code AutoML",
              desc: "Train, compare, and explain classification, regression, and anomaly models.",
            },
            {
              icon: Sparkles,
              title: "Gemini AI Insights",
              desc: "Ask natural-language questions grounded in verified Pandas calculations.",
            },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="p-5 rounded-xl bg-navy-900 border border-slate-800">
              <Icon className="w-6 h-6 text-brand-blue mb-3" />
              <h3 className="font-semibold text-white mb-1">{title}</h3>
              <p className="text-sm text-slate-400">{desc}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}