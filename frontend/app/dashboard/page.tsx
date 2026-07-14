"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../store/authStore";
import api from "../../services/api";
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, 
  PieChart, Pie, Cell, AreaChart, Area 
} from "recharts";
import { 
  Folder, ShieldAlert, BadgeCheck, FileCheck, ArrowUpRight, 
  Cpu, Activity, Layers, Terminal 
} from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const router = useRouter();
  const token = useAuthStore((state) => state.token);
  
  const [stats, setStats] = useState({
    totalRepos: 0,
    totalReviews: 0,
    securityFindings: 0,
    avgScore: 0
  });
  const [recentReviews, setRecentReviews] = useState<any[]>([]);
  const [chartData, setChartData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) {
      router.push("/login");
      return;
    }
    
    const fetchDashboardData = async () => {
      try {
        // Fetch repositories list
        const reposRes = await api.get("/repositories/");
        const repos = reposRes.data;
        
        let allReviews: any[] = [];
        let securityIssues = 0;
        let scoreSum = 0;
        let scoreCount = 0;

        // Fetch reviews and sum findings across all repos
        for (const repo of repos) {
          const reviewsRes = await api.get(`/repositories/${repo.id}/reviews`);
          const reviews = reviewsRes.data;
          allReviews = [...allReviews, ...reviews];
          
          for (const rev of reviews) {
            if (rev.status === "completed") {
              scoreSum += rev.overall_score;
              scoreCount++;
              
              // Fetch findings for completed review to count security issues
              const findingsRes = await api.get(`/reviews/${rev.id}/findings`);
              const findings = findingsRes.data;
              securityIssues += findings.filter((f: any) => f.category === "security").length;
            }
          }
        }

        // Sort reviews by date descending
        allReviews.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
        setRecentReviews(allReviews.slice(0, 5));

        const avgScore = scoreCount > 0 ? Math.round(scoreSum / scoreCount) : 100;
        
        setStats({
          totalRepos: repos.length,
          totalReviews: allReviews.length,
          securityFindings: securityIssues,
          avgScore: avgScore
        });

        // Mock historical review activity for chart
        const months = ["Feb", "Mar", "Apr", "May", "Jun", "Jul"];
        const structuredChart = months.map((m, idx) => ({
          month: m,
          reviews: Math.round(allReviews.length * (0.4 + (idx * 0.1))),
          vulnerabilities: Math.round(securityIssues * (0.3 + (idx * 0.12)))
        }));
        setChartData(structuredChart);

      } catch (e) {
        console.error("Dashboard error loading stats", e);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, [token, router]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="w-12 h-12 rounded-full border-4 border-t-violet-500 border-r-transparent border-b-transparent border-l-transparent animate-spin" />
      </div>
    );
  }

  const statCards = [
    {
      title: "Total Repositories",
      value: stats.totalRepos,
      icon: Folder,
      color: "from-blue-600/20 to-indigo-600/5",
      border: "border-blue-500/20",
      iconColor: "text-blue-400"
    },
    {
      title: "Reviews Performed",
      value: stats.totalReviews,
      icon: FileCheck,
      color: "from-violet-600/20 to-fuchsia-600/5",
      border: "border-violet-500/20",
      iconColor: "text-violet-400"
    },
    {
      title: "Vulnerabilities Found",
      value: stats.securityFindings,
      icon: ShieldAlert,
      color: "from-rose-600/20 to-pink-600/5",
      border: "border-rose-500/20",
      iconColor: "text-rose-400"
    },
    {
      title: "Avg Code Quality",
      value: `${stats.avgScore}/100`,
      icon: BadgeCheck,
      color: "from-emerald-600/20 to-teal-600/5",
      border: "border-emerald-500/20",
      iconColor: "text-emerald-400"
    }
  ];

  return (
    <div className="flex flex-col gap-8">
      {/* Welcome Banner */}
      <div className="glass-panel p-8 rounded-3xl relative overflow-hidden flex flex-col md:flex-row items-center justify-between gap-6 border-border bg-[rgba(13,17,30,0.4)]">
        <div className="absolute -top-24 -left-24 w-48 h-48 bg-violet-600/10 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -right-24 w-48 h-48 bg-cyan-600/10 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col gap-2 text-center md:text-left z-10">
          <h1 className="text-3xl font-extrabold bg-gradient-to-r from-white via-slate-200 to-violet-300 bg-clip-text text-transparent">
            Developer Workspace
          </h1>
          <p className="text-slate-400 text-sm max-w-xl">
            Monitor overall repository health. Connect repos, run code reviews utilizing local Ollama models, and analyze inline static recommendations.
          </p>
        </div>
        <Link 
          href="/repositories" 
          className="px-6 py-3 rounded-2xl bg-gradient-to-r from-violet-600 to-cyan-500 hover:from-violet-500 hover:to-cyan-400 text-white font-bold text-sm shadow-lg shadow-violet-600/20 flex items-center gap-2 transition-all active:scale-[0.98] z-10"
        >
          Manage Repositories
          <ArrowUpRight className="w-4 h-4" />
        </Link>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div 
              key={idx} 
              className={`glass-panel p-6 rounded-2xl bg-gradient-to-br ${card.color} ${card.border} flex items-center justify-between transition-all duration-300 hover:translate-y-[-2px]`}
            >
              <div className="flex flex-col gap-2">
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">{card.title}</span>
                <span className="text-3xl font-extrabold text-white">{card.value}</span>
              </div>
              <div className={`p-3 rounded-xl bg-[rgba(255,255,255,0.03)] border border-border ${card.iconColor}`}>
                <Icon className="w-6 h-6" />
              </div>
            </div>
          );
        })}
      </div>

      {/* Graphic Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Chart */}
        <div className="glass-panel p-6 rounded-3xl lg:col-span-2 bg-[rgba(13,17,30,0.35)] border-border flex flex-col gap-4">
          <div className="flex items-center justify-between border-b border-[rgba(255,255,255,0.04)] pb-4">
            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2">
              <Activity className="w-5 h-5 text-violet-400" />
              Review Activity Metrics
            </h2>
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Last 6 Months</span>
          </div>
          <div className="w-full h-80">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorReviews" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="colorVulns" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="month" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip 
                  contentStyle={{ backgroundColor: "rgba(13,17,30,0.85)", borderColor: "rgba(255,255,255,0.08)", borderRadius: "12px" }}
                  labelStyle={{ color: "#fff", fontWeight: "bold" }}
                />
                <Area type="monotone" dataKey="reviews" name="Reviews Run" stroke="#8b5cf6" strokeWidth={3} fillOpacity={1} fill="url(#colorReviews)" />
                <Area type="monotone" dataKey="vulnerabilities" name="Vulnerabilities" stroke="#ef4444" strokeWidth={2} fillOpacity={1} fill="url(#colorVulns)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Activities list */}
        <div className="glass-panel p-6 rounded-3xl bg-[rgba(13,17,30,0.35)] border-border flex flex-col gap-4">
          <div className="flex items-center justify-between border-b border-[rgba(255,255,255,0.04)] pb-4">
            <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2">
              <Terminal className="w-5 h-5 text-cyan-400" />
              Recent Scans
            </h2>
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Latest Jobs</span>
          </div>
          
          <div className="flex flex-col gap-3.5 overflow-y-auto max-h-80">
            {recentReviews.length === 0 ? (
              <div className="text-center text-sm text-slate-500 py-12">
                No recent review jobs found.
              </div>
            ) : (
              recentReviews.map((rev, idx) => (
                <Link 
                  href={`/reviews/${rev.id}`}
                  key={idx} 
                  className="p-3.5 rounded-xl border border-border bg-[rgba(255,255,255,0.02)] hover:bg-[rgba(255,255,255,0.04)] transition-all flex items-center justify-between gap-3 group"
                >
                  <div className="flex flex-col gap-1 min-w-0">
                    <span className="text-xs text-slate-400 font-semibold uppercase tracking-wider">Job #{rev.id}</span>
                    <span className="text-sm text-slate-200 font-bold truncate group-hover:text-violet-400 transition-colors">
                      Commit: {rev.commit_id ? rev.commit_id.substring(0, 7) : "Manual"}
                    </span>
                    <span className="text-[11px] text-slate-500">
                      {new Date(rev.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <div className="flex flex-col items-end gap-1.5 shrink-0">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-extrabold uppercase ${
                      rev.status === "completed" 
                        ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        : rev.status === "failed" 
                          ? "bg-rose-500/10 text-rose-400 border border-rose-500/20"
                          : "bg-amber-500/10 text-amber-400 border border-amber-500/20 animate-pulse"
                    }`}>
                      {rev.status}
                    </span>
                    {rev.status === "completed" && (
                      <span className="text-xs font-bold text-slate-300">
                        Score: <span className="text-emerald-400">{rev.overall_score}</span>
                      </span>
                    )}
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
