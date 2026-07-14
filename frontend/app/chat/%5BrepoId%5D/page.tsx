"use client";

import { use, useState, useEffect, useRef } from "react";
import { 
  useRepository, 
  useChatSessions, 
  useCreateChatSession, 
  useSessionMessages, 
  useSendMessage 
} from "../../../hooks/useQueries";
import Sidebar from "../../../components/Sidebar";
import { 
  MessageSquare, Send, Plus, Loader2, Cpu, User, 
  ArrowRight, Sparkles, Terminal, ShieldAlert 
} from "lucide-react";

export default function RepositoryChatPage({ params }: { params: Promise<{ repoId: string }> }) {
  const resolvedParams = use(params);
  const repoId = resolvedParams.repoId;
  const { data: repo } = useRepository(repoId);
  const { data: sessions, isLoading: sessionsLoading } = useChatSessions(repoId);
  
  const { mutate: createSession, isPending: createSessionPending } = useCreateChatSession();
  const { mutate: sendMessage, isPending: sendPending } = useSendMessage();

  const [activeSessionId, setActiveSessionId] = useState<number | null>(null);
  const [newTitle, setNewTitle] = useState("");
  const [inputText, setInputText] = useState("");

  // Fetch messages for active session
  const { data: messages, isLoading: messagesLoading } = useSessionMessages(activeSessionId || "");

  const chatEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sendPending]);

  // Set first session as active if none selected
  useEffect(() => {
    if (sessions && sessions.length > 0 && !activeSessionId) {
      setActiveSessionId(sessions[0].id);
    }
  }, [sessions, activeSessionId]);

  const handleCreateSession = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    createSession({
      repoId: Number(repoId),
      title: newTitle
    }, {
      onSuccess: (data) => {
        setActiveSessionId(data.id);
        setNewTitle("");
      }
    });
  };

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || !activeSessionId) return;
    sendMessage({
      sessionId: activeSessionId,
      content: inputText
    });
    setInputText("");
  };

  return (
    <div className="flex flex-col md:flex-row gap-8 items-start h-[calc(100vh-140px)]">
      <Sidebar repoId={repoId} repoName={repo?.name} />

      {/* Main chat layout */}
      <div className="flex-1 w-full h-full flex flex-col md:flex-row gap-6 glass-panel rounded-3xl bg-[rgba(10,12,25,0.45)] border-border overflow-hidden">
        
        {/* Sessions sidebar */}
        <div className="w-full md:w-60 border-b md:border-b-0 md:border-r border-[rgba(255,255,255,0.05)] p-4 flex flex-col gap-4 shrink-0">
          <form onSubmit={handleCreateSession} className="flex gap-2">
            <input
              type="text"
              required
              placeholder="New session name..."
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              className="flex-1 px-3 py-2 rounded-xl glass-input text-xs"
            />
            <button
              type="submit"
              disabled={createSessionPending}
              className="p-2 rounded-xl bg-violet-600 hover:bg-violet-500 text-white transition-all shadow-md shrink-0"
              title="Create Session"
            >
              <Plus className="w-4 h-4" />
            </button>
          </form>

          <div className="flex flex-col gap-2 overflow-y-auto max-h-[160px] md:max-h-none flex-1">
            {sessionsLoading ? (
              <div className="flex justify-center py-6"><Loader2 className="w-5 h-5 text-violet-500 animate-spin" /></div>
            ) : !sessions || sessions.length === 0 ? (
              <p className="text-xs text-slate-500 text-center py-8">No chats active.</p>
            ) : (
              sessions.map((sess: any) => (
                <button
                  key={sess.id}
                  onClick={() => setActiveSessionId(sess.id)}
                  className={`w-full text-left px-3.5 py-2.5 rounded-xl text-xs font-semibold truncate transition-all ${
                    activeSessionId === sess.id
                      ? "bg-[rgba(255,255,255,0.05)] text-violet-400 border border-violet-500/25"
                      : "text-slate-400 hover:text-slate-200 hover:bg-[rgba(255,255,255,0.01)]"
                  }`}
                >
                  {sess.title}
                </button>
              ))
            )}
          </div>
        </div>

        {/* Message feed */}
        <div className="flex-1 flex flex-col min-w-0 h-full relative">
          {!activeSessionId ? (
            <div className="flex-1 flex flex-col items-center justify-center text-slate-500 text-center p-8">
              <MessageSquare className="w-12 h-12 text-slate-600 mb-3" />
              <p className="font-bold">No Chat Session Active</p>
              <p className="text-xs text-slate-600 mt-1">Create a session using the sidebar to begin RAG query.</p>
            </div>
          ) : (
            <>
              {/* Message scroll container */}
              <div className="flex-1 p-6 overflow-y-auto flex flex-col gap-5 min-h-0">
                {messagesLoading ? (
                  <div className="flex items-center justify-center h-full">
                    <Loader2 className="w-8 h-8 text-violet-500 animate-spin" />
                  </div>
                ) : !messages || messages.length === 0 ? (
                  <div className="flex-1 flex flex-col items-center justify-center text-slate-500 text-center py-16">
                    <Sparkles className="w-10 h-10 text-violet-500 animate-bounce mb-3" />
                    <p className="font-bold">Repository Assistant</p>
                    <p className="text-xs text-slate-600 max-w-sm mt-1">
                      Ask about codebase patterns, security gaps, or command architectures. Context is loaded dynamically from ChromaDB.
                    </p>
                  </div>
                ) : (
                  messages.map((msg: any) => {
                    const isUser = msg.role === "user";
                    return (
                      <div 
                        key={msg.id}
                        className={`flex gap-3 max-w-[85%] ${isUser ? "self-end flex-row-reverse" : "self-start"}`}
                      >
                        <div className={`p-2.5 rounded-xl shrink-0 border border-border h-fit ${
                          isUser ? "bg-violet-600/10 text-violet-400" : "bg-cyan-500/10 text-cyan-400"
                        }`}>
                          {isUser ? <User className="w-4 h-4" /> : <Cpu className="w-4 h-4" />}
                        </div>
                        
                        <div className={`p-4 rounded-2xl text-sm leading-relaxed border shadow-md ${
                          isUser 
                            ? "bg-violet-600/20 text-slate-200 border-violet-500/10 rounded-tr-none" 
                            : "bg-[rgba(255,255,255,0.02)] text-slate-300 border-border rounded-tl-none"
                        }`}>
                          {/* We replace carriage returns for clean paragraph splits */}
                          {msg.content.split("\n").map((line: string, i: number) => (
                            <p key={i} className={line ? "mb-2" : "h-3"}>{line}</p>
                          ))}
                        </div>
                      </div>
                    );
                  })
                )}

                {sendPending && (
                  <div className="flex gap-3 self-start max-w-[80%] items-center text-xs text-slate-400 animate-pulse bg-[rgba(255,255,255,0.01)] px-4 py-2 border border-border rounded-xl">
                    <Loader2 className="w-3.5 h-3.5 animate-spin text-cyan-400" />
                    <span>Searching codebase vector indexes...</span>
                  </div>
                )}
                
                <div ref={chatEndRef} />
              </div>

              {/* Input text form */}
              <form 
                onSubmit={handleSendMessage} 
                className="p-4 border-t border-[rgba(255,255,255,0.05)] bg-[rgba(9,10,22,0.9)] flex gap-3 items-center"
              >
                <input
                  type="text"
                  required
                  disabled={sendPending}
                  placeholder="Ask about design patterns, classes, or code flaws..."
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  className="flex-1 px-4 py-3 rounded-2xl glass-input text-xs"
                />
                <button
                  type="submit"
                  disabled={sendPending || !inputText.trim()}
                  className="p-3 rounded-2xl bg-gradient-to-r from-violet-600 to-cyan-500 hover:from-violet-500 hover:to-cyan-400 text-white transition-all shadow-lg active:scale-[0.98] disabled:opacity-50 shrink-0"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </>
          )}
        </div>

      </div>
    </div>
  );
}
export { RepositoryChatPage };
