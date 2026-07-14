import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "../services/api";

// 1. Repository Hooks
export function useRepositories() {
  return useQuery({
    queryKey: ["repositories"],
    queryFn: async () => {
      const res = await api.get("/repositories/");
      return res.data;
    }
  });
}

export function useRepository(id: string | number) {
  return useQuery({
    queryKey: ["repository", id],
    queryFn: async () => {
      const res = await api.get(`/repositories/${id}`);
      return res.data;
    },
    enabled: !!id
  });
}

export function useImportRepository() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (githubUrl: string) => {
      const res = await api.post("/repositories/", { github_url: githubUrl });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["repositories"] });
    }
  });
}

export function useDeleteRepository() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: number) => {
      const res = await api.delete(`/repositories/${id}`);
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["repositories"] });
    }
  });
}

// 2. Reviews Hooks
export function useReviews(repoId: string | number) {
  return useQuery({
    queryKey: ["reviews", repoId],
    queryFn: async () => {
      const res = await api.get(`/repositories/${repoId}/reviews`);
      return res.data;
    },
    enabled: !!repoId
  });
}

export function useReview(id: string | number) {
  return useQuery({
    queryKey: ["review", id],
    queryFn: async () => {
      const res = await api.get(`/reviews/${id}`);
      return res.data;
    },
    enabled: !!id,
    refetchInterval: (query) => {
      // Poll if review is still running or pending
      const status = query.state.data?.status;
      return status === "pending" || status === "running" ? 3000 : false;
    }
  });
}

export function useFindings(reviewId: string | number) {
  return useQuery({
    queryKey: ["findings", reviewId],
    queryFn: async () => {
      const res = await api.get(`/reviews/${reviewId}/findings`);
      return res.data;
    },
    enabled: !!reviewId
  });
}

export function useTriggerReview() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (repoId: number) => {
      const res = await api.post(`/reviews/${repoId}`);
      return res.data;
    },
    onSuccess: (_, repoId) => {
      queryClient.invalidateQueries({ queryKey: ["reviews", repoId] });
    }
  });
}

// 3. Pull Request / Diff Review Hooks
export function useCreatePRReview() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ repoId, prNum, srcBranch, targetBranch, diffContent }: {
      repoId: number;
      prNum?: number;
      srcBranch?: string;
      targetBranch?: string;
      diffContent: string;
    }) => {
      const res = await api.post(`/pull-requests/${repoId}/review`, {
        pull_request_number: prNum,
        source_branch: srcBranch,
        target_branch: targetBranch,
        diff_content: diffContent
      });
      return res.data;
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["reviews", variables.repoId] });
    }
  });
}

// 4. Chat Hooks
export function useChatSessions(repoId: string | number) {
  return useQuery({
    queryKey: ["chat-sessions", repoId],
    queryFn: async () => {
      const res = await api.get(`/chat/sessions/${repoId}`);
      return res.data;
    },
    enabled: !!repoId
  });
}

export function useCreateChatSession() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ repoId, title }: { repoId: number; title: string }) => {
      const res = await api.post("/chat/sessions", { repository_id: repoId, title });
      return res.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["chat-sessions", data.repository_id] });
    }
  });
}

export function useSessionMessages(sessionId: string | number) {
  return useQuery({
    queryKey: ["messages", sessionId],
    queryFn: async () => {
      const res = await api.get(`/chat/sessions/${sessionId}/messages`);
      return res.data;
    },
    enabled: !!sessionId
  });
}

export function useSendMessage() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ sessionId, content }: { sessionId: number; content: string }) => {
      const res = await api.post(`/chat/sessions/${sessionId}/messages`, { content });
      return res.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["messages", data.session_id] });
    }
  });
}

// 5. Admin Hooks
export function useSystemStats() {
  return useQuery({
    queryKey: ["admin-stats"],
    queryFn: async () => {
      const res = await api.get("/admin/stats");
      return res.data;
    }
  });
}

export function useUsersList() {
  return useQuery({
    queryKey: ["admin-users"],
    queryFn: async () => {
      const res = await api.get("/admin/users");
      return res.data;
    }
  });
}

export function useDeleteUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (userId: number) => {
      const res = await api.delete(`/admin/users/${userId}`);
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
      queryClient.invalidateQueries({ queryKey: ["admin-stats"] });
    }
  });
}

export function useAuditLogs() {
  return useQuery({
    queryKey: ["admin-audit-logs"],
    queryFn: async () => {
      const res = await api.get("/admin/audit-logs");
      return res.data;
    }
  });
}
