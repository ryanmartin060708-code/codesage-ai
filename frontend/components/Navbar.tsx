"use client";

import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useAuthStore } from "../store/authStore";
import { Cpu, LogOut, LayoutDashboard, FolderCode, ShieldAlert, Settings, MessageSquareCode } from "lucide-react";

export default function Navbar() {
  const { user, clearAuth } = useAuthStore();
  const router = useRouter();
  const pathname = usePathname();

  const handleLogout = () => {
    clearAuth();
    router.push("/login");
  };

  if (!user) return null;

  const isActive = (path: string) => pathname?.startsWith(path);

  return (
    <nav className="glass-panel sticky top-0 z-50 px-6 py-4 flex items-center justify-between border-b border-[rgba(255,255,255,0.05)] bg-[rgba(9,10,22,0.8)] backdrop-blur-md">
      <div className="flex items-center gap-3">
        <div className="bg-gradient-to-tr from-violet-600 to-cyan-500 p-2 rounded-xl shadow-lg">
          <Cpu className="w-6 h-6 text-white animate-pulse" />
        </div>
        <Link href="/dashboard" className="text-xl font-bold bg-gradient-to-r from-white via-slate-200 to-violet-400 bg-clip-text text-transparent">
          CodeSage AI
        </Link>
      </div>

      <div className="hidden md:flex items-center gap-6">
        <Link 
          href="/dashboard" 
          className={`flex items-center gap-2 text-sm font-medium transition-colors ${
            isActive("/dashboard") ? "text-violet-400 font-semibold" : "text-slate-400 hover:text-white"
          }`}
        >
          <LayoutDashboard className="w-4 h-4" />
          Dashboard
        </Link>
        <Link 
          href="/repositories" 
          className={`flex items-center gap-2 text-sm font-medium transition-colors ${
            isActive("/repositories") ? "text-violet-400 font-semibold" : "text-slate-400 hover:text-white"
          }`}
        >
          <FolderCode className="w-4 h-4" />
          Repositories
        </Link>
        {user.role === "admin" && (
          <Link 
            href="/admin" 
            className={`flex items-center gap-2 text-sm font-medium transition-colors ${
              isActive("/admin") ? "text-violet-400 font-semibold" : "text-slate-400 hover:text-white"
            }`}
          >
            <Settings className="w-4 h-4" />
            Admin
          </Link>
        )}
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 bg-[rgba(255,255,255,0.04)] px-3 py-1.5 rounded-full border border-border">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-ping" />
          <span className="text-xs font-semibold text-emerald-400 uppercase tracking-wide">{user.role}</span>
          <span className="text-sm font-medium text-slate-300 border-l border-slate-700 pl-2">{user.email.split("@")[0]}</span>
        </div>
        <button 
          onClick={handleLogout} 
          className="p-2 rounded-xl text-slate-400 hover:text-rose-400 hover:bg-[rgba(239,68,68,0.1)] transition-all"
          title="Sign Out"
        >
          <LogOut className="w-5 h-5" />
        </button>
      </div>
    </nav>
  );
}
