"use client";

import { use, useState } from "react";
import { useRepository, useCreatePRReview } from "../../../hooks/useQueries";
import Sidebar from "../../../components/Sidebar";
import { 
  FileCode, Play, AlertTriangle, CheckCircle, Code, 
  Terminal, ShieldCheck, HelpCircle, Loader2 
} from "lucide-react";
import Link from "next/link";

export default function PRDiffReviewPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const repoId = resolvedParams.id;
  const { data: repo } = useRepository(repoId);
  
  const [prNum, setPrNum] = useState<number | "">("");
  const [srcBranch, setSrcBranch] = useState("");
  const [targetBranch, setTargetBranch] = useState("");
  const [diff, setDiff] = useState("");
  
  const { mutate: runReview, isPending, data: reviewResult, error: reviewError, isSuccess } = useCreatePRReview();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!diff.trim()) return;

    runReview({
      repoId: Number(repoId),
      prNum: prNum ? Number(prNum) : undefined,
      srcBranch: srcBranch || undefined,
      targetBranch: targetBranch || undefined,
      diffContent: diff
    });
  };

  return (
    <div className="flex flex-col md:flex-row gap-8 items-start">
      <Sidebar repoId={repoId} repoName={repo?.name} />

      <div className="flex-1 w-full flex flex-col gap-6">
        <div className="glass-panel p-8 rounded-3xl bg-[rgba(13,17,30,0.4)] border-border relative overflow-hidden">
          <div className="absolute -top-24 -right-24 w-48 h-48 bg-cyan-600/10 rounded-full blur-3xl pointer-events-none" />
          
          <div className="flex flex-col gap-2 mb-6">
            <h1 className="text-2xl font-extrabold text-white flex items-center gap-3">
              <FileCode className="w-6 h-6 text-cyan-400" />
              Submit Pull Request Diff
            </h1>
            <p className="text-slate-400 text-sm">
              Paste your raw Git diff patch. CodeSage will parse the changed lines, associate them with file paths and hunk bounds, and query Ollama to review changed code blocks.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="flex flex-col gap-5">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider pl-1">PR Number (Optional)</label>
                <input
                  type="number"
                  placeholder="e.g. 42"
                  value={prNum}
                  onChange={(e) => setPrNum(e.target.value ? Number(e.target.value) : "")}
                  className="px-4 py-3 rounded-2xl glass-input text-sm"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider pl-1">Source Branch (Optional)</label>
                <input
                  type="text"
                  placeholder="e.g. feature/auth"
                  value={srcBranch}
                  onChange={(e) => setSrcBranch(e.target.value)}
                  className="px-4 py-3 rounded-2xl glass-input text-sm"
                />
              </div>
              <div className="flex flex-col gap-2">
                <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider pl-1">Target Branch (Optional)</label>
                <input
                  type="text"
                  placeholder="e.g. main"
                  value={targetBranch}
                  onChange={(e) => setTargetBranch(e.target.value)}
                  className="px-4 py-3 rounded-2xl glass-input text-sm"
                />
              </div>
            </div>

            <div className="flex flex-col gap-2">
              <label className="text-xs font-semibold text-slate-400 uppercase tracking-wider pl-1">Raw unified diff</label>
              <textarea
                required
                rows={10}
                placeholder="git diff main...feature-branch or paste raw .patch file content here..."
                value={diff}
                onChange={(e) => setDiff(e.target.value)}
                className="w-full px-5 py-4 rounded-2xl glass-input text-sm code-font resize-y min-h-[200px]"
              />
            </div>

            <button
              type="submit"
              disabled={isPending}
              className="px-6 py-3.5 rounded-2xl bg-gradient-to-r from-violet-600 to-cyan-500 hover:from-violet-500 hover:to-cyan-400 text-white font-bold text-sm shadow-lg shadow-violet-600/20 flex items-center justify-center gap-2 transition-all active:scale-[0.98] disabled:opacity-50"
            >
              {isPending ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Generating PR Review Comments...
                </>
              ) : (
                <>
                  Submit PR Review
                  <Play className="w-4 h-4" />
                </>
              )}
            </button>
          </form>

          {reviewError && (
            <div className="mt-4 text-xs font-semibold text-rose-400 bg-rose-500/10 border border-rose-500/20 px-4 py-2.5 rounded-xl">
              {(reviewError as any).response?.data?.detail || "Review failed. Please verify your diff patch formatting."}
            </div>
          )}
        </div>

        {/* Results banner */}
        {isSuccess && reviewResult && (
          <div className="glass-panel p-6 rounded-3xl bg-[rgba(16,185,129,0.04)] border-emerald-500/20 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div className="flex items-center gap-3">
              <CheckCircle className="w-8 h-8 text-emerald-400" />
              <div>
                <h3 className="text-lg font-bold text-slate-200">Pull Request Review Completed!</h3>
                <p className="text-xs text-slate-400 mt-1">
                  We've successfully processed the diff and generated associated code findings.
                </p>
              </div>
            </div>
            <Link
              href={`/reviews/${reviewResult.review_id}`}
              className="px-5 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-white font-bold text-xs shadow-lg shadow-emerald-500/20 transition-all active:scale-[0.98] shrink-0"
            >
              View PR Report
            </Link>
          </div>
        )}
      </div>
    </div>
  );
}
