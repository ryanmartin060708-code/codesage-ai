"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "../../store/authStore";
import { 
  useSystemStats, 
  useUsersList, 
  useDeleteUser, 
  useAuditLogs 
} from "../../hooks/useQueries";
import { 
  Loader2, Users, FolderCheck, FileText, ShieldAlert, 
  Trash2, Terminal, ShieldAlert as AuditIcon, Settings, Calendar 
} from "lucide-react";

export default function AdminDashboardPage() {
  const router = useRouter();
  const { user, token } = useAuthStore();

  useEffect(() => {
    if (!token) {
      router.push("/login");
      return;
    }
    if (user && user.role !== "admin") {
      router.push("/dashboard");
    }
  }, [user, token, router]);

  const { data: stats, isLoading: statsLoading } = useSystemStats();
  const { data: users, isLoading: usersLoading } = useUsersList();
  const { data: logs, isLoading: logsLoading } = useAuditLogs();
  
  const { mutate: removeUser } = useDeleteUser();

  if (statsLoading || usersLoading || logsLoading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <Loader2 className="w-10 h-10 text-violet-500 animate-spin" />
      </div>
    );
  }

  const statCards = [
    { label: "Active Users", value: stats?.total_users || 0, icon: Users, color: "text-blue-400" },
    { label: "Tracked Repos", value: stats?.total_repositories || 0, icon: FolderCheck, color: "text-cyan-400" },
    { label: "Reviews Run", value: stats?.total_reviews || 0, icon: FileText, color: "text-violet-400" },
    { label: "Findings Cataloged", value: stats?.total_findings || 0, icon: ShieldAlert, color: "text-rose-400" }
  ];

  return (
    <div className="flex flex-col gap-8">
      {/* Header title */}
      <div className="border-b border-[rgba(255,255,255,0.04)] pb-5">
        <h1 className="text-2xl font-extrabold text-white flex items-center gap-3">
          <Settings className="w-6 h-6 text-violet-400 animate-spin" style={{ animationDuration: '6s' }} />
          Admin Console
        </h1>
        <p className="text-slate-400 text-xs mt-1">
          Monitor system metrics, review audit trails, and manage user accounts.
        </p>
      </div>

      {/* Stats Widgets */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-5">
        {statCards.map((card, idx) => {
          const Icon = card.icon;
          return (
            <div key={idx} className="glass-panel p-6 rounded-2xl bg-[rgba(13,17,30,0.35)] border-border flex items-center justify-between">
              <div className="flex flex-col gap-1.5">
                <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">{card.label}</span>
                <span className="text-2xl font-black text-white">{card.value}</span>
              </div>
              <div className={`p-2.5 rounded-xl bg-[rgba(255,255,255,0.02)] border border-border ${card.color}`}>
                <Icon className="w-5 h-5" />
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        {/* User Management table */}
        <div className="glass-panel p-6 rounded-3xl bg-[rgba(13,17,30,0.25)] border-border flex flex-col gap-4">
          <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 border-b border-[rgba(255,255,255,0.04)] pb-4">
            <Users className="w-5 h-5 text-blue-400" />
            User Management
          </h2>
          
          <div className="overflow-x-auto max-h-80">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-[rgba(255,255,255,0.04)] text-[10px] font-bold text-slate-500 uppercase tracking-wider">
                  <th className="pb-3 pr-4">Email</th>
                  <th className="pb-3 pr-4">Role</th>
                  <th className="pb-3 pr-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users?.map((u: any) => (
                  <tr key={u.id} className="border-b border-[rgba(255,255,255,0.02)] text-xs text-slate-300">
                    <td className="py-3.5 pr-4 truncate max-w-[180px] font-medium">{u.email}</td>
                    <td className="py-3.5 pr-4">
                      <span className={`px-2 py-0.5 rounded text-[9px] font-extrabold uppercase ${
                        u.role === "admin" 
                          ? "bg-violet-500/10 text-violet-400 border border-violet-500/20"
                          : "bg-slate-500/10 text-slate-400 border border-slate-700/20"
                      }`}>
                        {u.role}
                      </span>
                    </td>
                    <td className="py-3.5 text-right">
                      {u.id !== user?.id ? (
                        <button
                          onClick={() => {
                            if (confirm(`Remove user profile ${u.email}?`)) {
                              removeUser(u.id);
                            }
                          }}
                          className="p-1.5 rounded-lg text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition-all"
                          title="Delete User"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      ) : (
                        <span className="text-[10px] text-slate-600 font-semibold italic">Current Admin</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* System audit log stream */}
        <div className="glass-panel p-6 rounded-3xl bg-[rgba(13,17,30,0.25)] border-border flex flex-col gap-4">
          <h2 className="text-lg font-bold text-slate-200 flex items-center gap-2 border-b border-[rgba(255,255,255,0.04)] pb-4">
            <Terminal className="w-5 h-5 text-cyan-400" />
            Audit Logging
          </h2>

          <div className="flex flex-col gap-3 overflow-y-auto max-h-80 pr-1">
            {!logs || logs.length === 0 ? (
              <p className="text-center text-xs text-slate-500 py-12">No actions logged.</p>
            ) : (
              logs.map((log: any) => (
                <div 
                  key={log.id} 
                  className="p-3 rounded-xl border border-border bg-[rgba(255,255,255,0.01)] flex items-start justify-between gap-3 text-xs"
                >
                  <div className="flex flex-col gap-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-bold text-slate-300">User #{log.user_id}</span>
                      <span className="px-1.5 py-0.5 rounded-[4px] text-[8px] font-extrabold uppercase bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                        {log.action}
                      </span>
                    </div>
                    {log.details && <p className="text-slate-400 mt-0.5 leading-relaxed">{log.details}</p>}
                  </div>
                  
                  <span className="text-[10px] text-slate-500 shrink-0 flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5" />
                    {new Date(log.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>

      </div>
    </div>
  );
}
export { AdminDashboardPage };
