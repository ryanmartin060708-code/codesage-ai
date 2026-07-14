"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Code2, History, MessageSquare, Plus, FileCode, CheckCircle2 } from "lucide-react";

interface SidebarProps {
  repoId: string | number;
  repoName?: string;
}

export default function Sidebar({ repoId, repoName }: SidebarProps) {
  const pathname = usePathname();

  const isActive = (path: string) => pathname === path;

  const links = [
    {
      name: "Overview",
      href: `/repositories/${repoId}`,
      icon: Code2
    },
    {
      name: "RAG Code Chat",
      href: `/chat/${repoId}`,
      icon: MessageSquare
    },
    {
      name: "Submit PR Diff",
      href: `/repositories/${repoId}/diff`,
      icon: FileCode
    }
  ];

  return (
    <div className="glass-panel w-full md:w-64 shrink-0 h-auto md:h-[calc(100vh-80px)] p-4 flex flex-col gap-6 bg-[rgba(10,12,25,0.45)] border-r border-[rgba(255,255,255,0.03)]">
      {repoName && (
        <div className="px-3 py-2 bg-[rgba(255,255,255,0.02)] border border-border rounded-xl">
          <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Repository</p>
          <p className="text-sm font-bold text-slate-200 truncate mt-1">{repoName}</p>
        </div>
      )}

      <div className="flex flex-col gap-2">
        {links.map((link) => {
          const Icon = link.icon;
          return (
            <Link
              key={link.href}
              href={link.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-300 ${
                isActive(link.href)
                  ? "bg-gradient-to-r from-violet-600/30 to-fuchsia-600/10 text-white border-l-4 border-violet-500 shadow-md"
                  : "text-slate-400 hover:text-slate-200 hover:bg-[rgba(255,255,255,0.02)]"
              }`}
            >
              <Icon className="w-5 h-5" />
              {link.name}
            </Link>
          );
        })}
      </div>
    </div>
  );
}
