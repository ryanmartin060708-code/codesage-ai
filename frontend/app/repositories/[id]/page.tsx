"use client";

import { use, useState } from "react";
import { 
  useRepository, 
  useReviews, 
  useTriggerReview 
} from "../../../hooks/useQueries";
import Sidebar from "../../../components/Sidebar";
import Link from "next/link";
import { 
  Loader2, Play, Calendar, ExternalLink, ShieldCheck, 
  Activity, ArrowRight, BarChart3, Star, AlertCircle 
} from "lucide-react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function RepositoryDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const repoId = resolvedParams.id;
  const { data: repo, isLoading: repoLoading } = useRepository(repoId);
  const { data: reviews, isLoading: reviewsLoading } = useReviews(repoId);
  const { mutate: triggerReview, isPending: triggerPending } = useTriggerReview();
  const [msg, setMsg] = useState("");

  const handleRunReview = () => {
    setMsg("");
    triggerReview(Number(repoId), {
      onSuccess: () => {
        setMsg("Analysis enqueued in background. Checking progress...");
      },
      onError: (err: any) => {
        setMsg(err.response?.data?.detail || "Failed to trigger review.");
      }
    });
  };

  if (repoLoading || reviewsLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="w-10 h-10 text-violet-500 animate-spin" />
      </div>
    );
  }

  if (!repo) {
    return (
      <div className="glass-panel p-8 text-center text-rose-400 border-rose-500/20 max-w-xl mx-auto mt-12 rounded-2xl">
        Repository not found or access forbidden.
      </div>
    );
  }

  // Prep chart data of past completed review scores
  const chartData = reviews
    ?.filter((r: any) => r.status === "completed")
    .map((r: any, idx: number) => ({
      index: `Review #${r.id}`,
      overall: r.overall_score,
      security: r.security_score,
      maintainability: r.maintainability_score
    }))
    .reverse() || [];

  return (
    <div className="flex flex-col md:flex-row gap-8 items-start">
      <Sidebar repoId={repoId} repoName={repo.name} />

      <div className="flex-1 w-full flex flex-col gap-6">
        {/* Repo Header Summary */}
        <div className="glass-panel p-8 rounded-3xl bg-[rgba(13,17,30,0.4)] border-border relative overflow-hidden flex flex-col sm:flex-row justify-between items-start sm:items-center gap-6">
          <div className="flex flex-col gap-2 min-w-0">
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-extrabold text-white truncate">{repo.name}</h1>
              <span className="px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                {repo.main_language}
              </span>
            </div>
            <a 
              href={repo.github_url} 
              target="_blank" 
              rel="noreferrer" 
              className="text-xs text-slate-500 hover:text-slate-300 flex items-center gap-1 mt-1 transition-colors"
            >
              {repo.github_url}
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          </div>

          <button
            onClick={handleRunReview}
            disabled={triggerPending}
            className="px-5 py-3 rounded-2xl bg-gradient-to-r from-violet-600 to-fuchsia-600 hover:from-violet-500 hover:to-fuchsia-500 text-white font-bold text-sm shadow-lg shadow-violet-600/25 flex items-center justify-center gap-2 transition-all active:scale-[0.98] disabled:opacity-50 shrink-0"
          >
            {triggerPending ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Analyzing Codebase...
              </>
            ) : (
              <>
                Trigger New Review
                <Play className="w-4 h-4" />
              </>
            )}
          </button>
        </div>

        {msg && (
          <div className="flex items-center gap-3 text-xs font-semibold text-slate-300 bg-[rgba(255,255,255,0.02)] border border-border px-4 py-3 rounded-xl">
            <AlertCircle className="w-4 h-4 text-violet-400" />
            <p>{msg}</p>
          </div>
        )}

        {/* Scoring trend chart */}
        {chartData.length > 1 && (
          <div className="glass-panel p-6 rounded-3xl bg-[rgba(13,17,30,0.35)] border-border flex flex-col gap-4">
            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2">
              <BarChart3 className="w-5 h-5 text-violet-400" />
              Scoring Progress Trend
            </h2>
            <div className="w-full h-56">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <XAxis dataKey="index" stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="#64748b" fontSize={11} tickLine={false} axisLine={false} domain={[0, 100]} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: "rgba(13,17,30,0.9)", borderColor: "rgba(255,255,255,0.08)", borderRadius: "12px" }}
                    labelStyle={{ color: "#fff", fontWeight: "bold" }}
                  />
                  <Line type="monotone" dataKey="overall" name="Overall" stroke="#8b5cf6" strokeWidth={3} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="security" name="Security" stroke="#ef4444" strokeWidth={2} strokeDasharray="3 3" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Past reviews table */}
        <div>
          <h2 className="text-lg font-bold text-slate-200 mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5 text-cyan-400" />
            Review Execution History
          </h2>

          <div className="glass-panel rounded-3xl border-border bg-[rgba(13,17,30,0.25)] overflow-hidden">
            {!reviews || reviews.length === 0 ? (
              <div className="text-center text-sm text-slate-500 py-12">
                No reviews have been triggered for this project yet. Click "Trigger New Review" above to run analyzers.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-[rgba(255,255,255,0.05)] bg-[rgba(255,255,255,0.02)]">
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Review ID</th>
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Trigger Time</th>
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Commit SHA</th>
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Status</th>
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider text-right">Overall Score</th>
                      <th className="p-4 text-xs font-semibold text-slate-400 uppercase tracking-wider text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reviews.map((rev: any) => (
                      <tr 
                        key={rev.id} 
                        className="border-b border-[rgba(255,255,255,0.03)] hover:bg-[rgba(255,255,255,0.01)] transition-colors"
                      >
                        <td className="p-4 text-sm font-bold text-slate-300">#{rev.id}</td>
                        <td className="p-4 text-sm text-slate-400">
                          {new Date(rev.created_at).toLocaleString()}
                        </td>
                        <td className="p-4 text-sm code-font text-slate-400">
                          {rev.commit_id ? rev.commit_id.substring(0, 7) : "Manual Trigger"}
                        </td>
                        <td className="p-4">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-extrabold uppercase ${
                            rev.status === "completed" 
                              ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                              : rev.status === "failed" 
                                ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                                : "bg-amber-500/10 text-amber-400 border border-amber-500/20 animate-pulse"
                          }`}>
                            {rev.status}
                          </span>
                        </td>
                        <td className="p-4 text-sm font-extrabold text-right">
                          {rev.status === "completed" ? (
                            <span className={rev.overall_score >= 80 ? "text-emerald-400" : rev.overall_score >= 50 ? "text-amber-400" : "text-rose-400"}>
                              {rev.overall_score}/100
                            </span>
                          ) : "--"}
                        </td>
                        <td className="p-4 text-right">
                          {rev.status === "completed" ? (
                            <Link
                              href={`/reviews/${rev.id}`}
                              className="inline-flex items-center gap-1 text-xs font-semibold text-violet-400 hover:text-violet-300 transition-colors"
                            >
                              Explore Report
                              <ArrowRight className="w-3.5 h-3.5" />
                            </Link>
                          ) : (
                            <span className="text-xs text-slate-600">Pending completions</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
