"use client";

import { use, useState } from "react";
import { useReview, useFindings, useRepository } from "../../../hooks/useQueries";
import { 
  Loader2, ArrowLeft, ShieldAlert, Cpu, CheckCircle2, 
  HelpCircle, Eye, EyeOff, Code, RefreshCcw, Activity 
} from "lucide-react";
import Link from "next/link";

export default function ReviewDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const reviewId = resolvedParams.id;
  const { data: review, isLoading: reviewLoading } = useReview(reviewId);
  const { data: findings, isLoading: findingsLoading } = useFindings(reviewId);
  
  // Fetch repo metadata once review is loaded
  const { data: repo } = useRepository(review?.repository_id || "");

  const [filterCategory, setFilterCategory] = useState("all");
  const [filterSeverity, setFilterSeverity] = useState("all");
  const [openFindingId, setOpenFindingId] = useState<number | null>(null);

  if (reviewLoading || findingsLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="w-10 h-10 text-violet-500 animate-spin" />
      </div>
    );
  }

  if (!review) {
    return (
      <div className="glass-panel p-8 text-center text-rose-400 border-rose-500/20 max-w-xl mx-auto mt-12 rounded-2xl">
        Review report not found.
      </div>
    );
  }

  // Filter logic
  const filteredFindings = findings?.filter((f: any) => {
    const matchCat = filterCategory === "all" || f.category === filterCategory;
    const matchSev = filterSeverity === "all" || f.severity === filterSeverity;
    return matchCat && matchSev;
  }) || [];

  const scoreColor = (score: number) => {
    if (score >= 80) return "text-emerald-400 border-emerald-500/20 bg-emerald-500/5";
    if (score >= 50) return "text-amber-400 border-amber-500/20 bg-amber-500/5";
    return "text-rose-400 border-rose-500/20 bg-rose-500/5";
  };

  const severityBadge = (sev: string) => {
    const normalized = sev.toLowerCase();
    const map: Record<string, string> = {
      critical: "bg-rose-500/10 text-rose-400 border-rose-500/20",
      high: "bg-red-500/10 text-red-400 border-red-500/20",
      medium: "bg-amber-500/10 text-amber-400 border-amber-500/20",
      low: "bg-blue-500/10 text-blue-400 border-blue-500/20",
      info: "bg-slate-500/10 text-slate-400 border-slate-500/20"
    };
    return map[normalized] || map["info"];
  };

  return (
    <div className="flex flex-col gap-8">
      {/* Header back actions */}
      <div className="flex items-center justify-between border-b border-[rgba(255,255,255,0.04)] pb-5">
        <div className="flex items-center gap-4">
          <Link 
            href={repo ? `/repositories/${repo.id}` : "/dashboard"}
            className="p-2.5 rounded-xl border border-border text-slate-400 hover:text-white hover:bg-[rgba(255,255,255,0.02)] transition-all"
          >
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <div className="flex flex-col gap-1">
            <h1 className="text-xl font-bold text-slate-200">Review Report #{reviewId}</h1>
            <p className="text-xs text-slate-500">
              Project: <span className="font-semibold text-slate-400">{repo?.name || "Loading..."}</span>
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span className="text-xs text-slate-500">{new Date(review.created_at).toLocaleString()}</span>
          <span className={`px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-emerald-500/10 text-emerald-400 border border-emerald-500/20`}>
            {review.status}
          </span>
        </div>
      </div>

      {/* Scores Grid Widgets */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-5">
        {[
          { label: "Overall Score", value: review.overall_score },
          { label: "Security Score", value: review.security_score },
          { label: "Maintainability", value: review.maintainability_score },
          { label: "Quality Score", value: review.quality_score },
          { label: "Testing Score", value: review.testing_score }
        ].map((score, idx) => (
          <div 
            key={idx} 
            className={`glass-panel p-5 rounded-2xl border flex flex-col items-center gap-2 text-center ${scoreColor(score.value)}`}
          >
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{score.label}</span>
            <span className="text-3xl font-black">{score.value}</span>
            <div className="w-full bg-[rgba(255,255,255,0.05)] rounded-full h-1.5 mt-1 overflow-hidden">
              <div 
                className="h-full bg-current rounded-full" 
                style={{ width: `${score.value}%` }} 
              />
            </div>
          </div>
        ))}
      </div>

      {/* Filters row */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 bg-[rgba(255,255,255,0.01)] border border-border p-4 rounded-2xl">
        <div className="flex flex-wrap items-center gap-4">
          <div className="flex flex-col gap-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider pl-1">Category</span>
            <select
              value={filterCategory}
              onChange={(e) => setFilterCategory(e.target.value)}
              className="bg-[rgba(13,17,30,0.8)] border border-border text-sm text-slate-300 rounded-xl px-3 py-1.5 outline-none focus:border-violet-500"
            >
              <option value="all">All Categories</option>
              <option value="security">Security</option>
              <option value="performance">Performance</option>
              <option value="maintainability">Maintainability</option>
              <option value="readability">Readability</option>
              <option value="design">Design Patterns</option>
              <option value="solid">SOLID Principles</option>
              <option value="testing">Testing</option>
              <option value="documentation">Documentation</option>
            </select>
          </div>

          <div className="flex flex-col gap-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider pl-1">Severity</span>
            <select
              value={filterSeverity}
              onChange={(e) => setFilterSeverity(e.target.value)}
              className="bg-[rgba(13,17,30,0.8)] border border-border text-sm text-slate-300 rounded-xl px-3 py-1.5 outline-none focus:border-violet-500"
            >
              <option value="all">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
              <option value="info">Info</option>
            </select>
          </div>
        </div>

        <div className="text-xs font-semibold text-slate-400 self-end sm:self-center">
          Showing <span className="text-violet-400 font-bold">{filteredFindings.length}</span> of {findings?.length || 0} findings
        </div>
      </div>

      {/* Findings Collapsible list */}
      <div className="flex flex-col gap-4">
        {filteredFindings.length === 0 ? (
          <div className="glass-panel p-12 text-center text-slate-500 rounded-3xl border-border bg-[rgba(13,17,30,0.1)]">
            No findings match your filter constraints. All clean!
          </div>
        ) : (
          filteredFindings.map((f: any) => {
            const isOpen = openFindingId === f.id;
            return (
              <div 
                key={f.id}
                className="glass-panel rounded-2xl bg-[rgba(13,17,30,0.35)] border-border overflow-hidden transition-all duration-300"
              >
                {/* Header preview row */}
                <div 
                  onClick={() => setOpenFindingId(isOpen ? null : f.id)}
                  className="p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 cursor-pointer hover:bg-[rgba(255,255,255,0.01)] transition-colors select-none"
                >
                  <div className="flex flex-col gap-2 min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className={`px-2 py-0.5 rounded text-[9px] font-extrabold uppercase border ${severityBadge(f.severity)}`}>
                        {f.severity}
                      </span>
                      <span className="px-2 py-0.5 rounded text-[9px] font-semibold uppercase bg-slate-500/10 text-slate-300 border border-slate-700/20">
                        {f.category}
                      </span>
                      <span className="text-xs font-bold text-slate-500 code-font">
                        {f.analyzer}
                      </span>
                    </div>
                    <h3 className="text-sm font-bold text-slate-200 mt-1">{f.problem}</h3>
                    <p className="text-xs text-slate-500 truncate code-font">
                      {f.filepath}:{f.line_number || "global"}
                    </p>
                  </div>

                  <button className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 shrink-0 font-semibold self-end sm:self-center">
                    {isOpen ? (
                      <>
                        Collapse details
                        <EyeOff className="w-4 h-4" />
                      </>
                    ) : (
                      <>
                        Expand details
                        <Eye className="w-4 h-4" />
                      </>
                    )}
                  </button>
                </div>

                {/* Collapsible Details Body */}
                {isOpen && (
                  <div className="border-t border-[rgba(255,255,255,0.04)] bg-[rgba(0,0,0,0.15)] p-6 flex flex-col gap-5">
                    <div className="flex flex-col gap-1.5">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Explanation</h4>
                      <p className="text-sm text-slate-300 leading-relaxed">{f.explanation}</p>
                    </div>

                    <div className="flex flex-col gap-1.5">
                      <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Recommendation</h4>
                      <p className="text-sm text-slate-300 leading-relaxed">{f.recommendation}</p>
                    </div>

                    {f.suggested_fix && (
                      <div className="flex flex-col gap-2">
                        <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                          <Code className="w-4 h-4 text-cyan-400" />
                          Suggested Fix / Improved Code
                        </h4>
                        <div className="relative rounded-xl overflow-hidden border border-[rgba(255,255,255,0.06)] bg-[rgba(9,10,22,0.9)]">
                          <pre className="p-4 overflow-x-auto text-xs code-font text-cyan-200 whitespace-pre-wrap">
                            <code>{f.suggested_fix}</code>
                          </pre>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
export { ReviewDetailPage };
