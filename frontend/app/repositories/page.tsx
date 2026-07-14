"use client";

import { useState } from "react";
import { 
  useRepositories, 
  useImportRepository, 
  useDeleteRepository 
} from "../../hooks/useQueries";
import { 
  GitFork, Trash2, Cpu, ExternalLink, Calendar, Language, 
  Activity, ArrowRight, Loader2, Plus, Terminal 
} from "lucide-react";
import Link from "next/link";

export default function RepositoriesPage() {
  const [url, setUrl] = useState("");
  const { data: repos, isLoading: reposLoading } = useRepositories();
  const { mutate: importRepo, isPending: importPending, error: importError } = useImportRepository();
  const { mutate: deleteRepo } = useDeleteRepository();

  const handleImport = (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;
    importRepo(url, {
      onSuccess: () => {
        setUrl("");
      }
    });
  };

  return (
    <div className="flex flex-col gap-8">
      {/* Import card */}
      <div className="glass-panel p-8 rounded-3xl bg-[rgba(13,17,30,0.4)] border-border relative overflow-hidden">
        <div className="absolute -top-24 -right-24 w-48 h-48 bg-violet-600/10 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col gap-2 mb-6">
          <h1 className="text-2xl font-extrabold bg-gradient-to-r from-white via-slate-200 to-violet-300 bg-clip-text text-transparent flex items-center gap-3">
            <GitFork className="w-6 h-6 text-violet-400" />
            Import Repository
          </h1>
          <p className="text-slate-400 text-sm">
            Paste a public or configured private GitHub URL. CodeSage will clone the project locally, parse its directory tree, and prepare the RAG embeddings index.
          </p>
        </div>

        <form onSubmit={handleImport} className="flex flex-col sm:flex-row gap-4 max-w-3xl">
          <input
            type="text"
            required
            disabled={importPending}
            placeholder="https://github.com/username/repositoryname.git"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            className="flex-1 px-5 py-3.5 rounded-2xl glass-input text-sm"
          />
          <button
            type="submit"
            disabled={importPending}
            className="px-6 py-3.5 rounded-2xl bg-gradient-to-r from-violet-600 to-cyan-500 hover:from-violet-500 hover:to-cyan-400 text-white font-bold text-sm shadow-lg shadow-violet-600/20 flex items-center justify-center gap-2 transition-all active:scale-[0.98] disabled:opacity-50 shrink-0"
          >
            {importPending ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Cloning Codebase...
              </>
            ) : (
              <>
                Import
                <Plus className="w-4 h-4" />
              </>
            )}
          </button>
        </form>

        {importError && (
          <div className="mt-4 text-xs font-semibold text-rose-400 bg-rose-500/10 border border-rose-500/20 px-4 py-2.5 rounded-xl">
            {(importError as any).response?.data?.detail || "Clone failed. Verify repo exists and is publicly accessible."}
          </div>
        )}
      </div>

      {/* Grid List card */}
      <div>
        <h2 className="text-xl font-bold text-slate-200 mb-6 flex items-center gap-2">
          <Terminal className="w-5 h-5 text-cyan-400" />
          Active Projects
        </h2>

        {reposLoading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-10 h-10 text-violet-500 animate-spin" />
          </div>
        ) : !repos || repos.length === 0 ? (
          <div className="glass-panel p-12 text-center text-slate-500 rounded-3xl border-border bg-[rgba(13,17,30,0.2)]">
            No projects found in workspace. Paste a repository URL above to get started.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {repos.map((repo: any) => (
              <div 
                key={repo.id} 
                className="glass-panel p-6 rounded-2xl bg-[rgba(13,17,30,0.35)] border-border hover:border-violet-500/40 transition-all flex flex-col gap-6 relative group overflow-hidden"
              >
                {/* Glow subtle highlight */}
                <div className="absolute top-0 right-0 w-24 h-24 bg-violet-600/5 rounded-full blur-2xl group-hover:bg-violet-600/10 transition-all pointer-events-none" />

                <div className="flex flex-col gap-2 min-w-0">
                  <div className="flex items-center justify-between gap-3">
                    <span className="px-2 py-0.5 rounded text-[10px] font-extrabold uppercase bg-violet-500/10 text-violet-400 border border-violet-500/20">
                      {repo.main_language || "Unknown"}
                    </span>
                    <a 
                      href={repo.github_url} 
                      target="_blank" 
                      rel="noreferrer"
                      className="text-slate-500 hover:text-slate-300 transition-colors"
                      title="Open GitHub"
                    >
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  </div>
                  <h3 className="text-lg font-bold text-slate-200 truncate mt-1">{repo.name}</h3>
                  <p className="text-xs text-slate-500 truncate">{repo.github_url}</p>
                </div>

                <div className="flex flex-col gap-2 border-t border-[rgba(255,255,255,0.04)] pt-4 text-xs text-slate-400">
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5"><Calendar className="w-3.5 h-3.5 text-slate-500" /> Imported</span>
                    <span className="font-medium text-slate-300">{new Date(repo.created_at).toLocaleDateString()}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="flex items-center gap-1.5"><Activity className="w-3.5 h-3.5 text-slate-500" /> Last Analyzed</span>
                    <span className="font-medium text-slate-300">
                      {repo.last_analyzed_at ? new Date(repo.last_analyzed_at).toLocaleDateString() : "Never"}
                    </span>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-3 border-t border-[rgba(255,255,255,0.04)] pt-4 mt-auto">
                  <button
                    onClick={() => {
                      if (confirm(`Remove repository ${repo.name}? This will delete all local files and history.`)) {
                        deleteRepo(repo.id);
                      }
                    }}
                    className="p-2 rounded-xl text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/20 transition-all"
                    title="Remove Project"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>

                  <Link
                    href={`/repositories/${repo.id}`}
                    className="px-4 py-2 rounded-xl bg-violet-600/20 hover:bg-violet-600 text-violet-300 hover:text-white border border-violet-500/30 font-semibold text-xs transition-all flex items-center gap-1"
                  >
                    View Project
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
