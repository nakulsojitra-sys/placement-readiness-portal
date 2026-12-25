import type { ChatResponse, Dashboard, InterviewTurn, Resource, Source, TokenResponse, User } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";
export const WS_BASE_URL = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/api";

type RequestOptions = RequestInit & { token?: string | null };

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (options.token) {
    headers.set("Authorization", `Bearer ${options.token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail ?? "Request failed");
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const authApi = {
  login: (email: string, password: string) =>
    apiRequest<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password })
    }),
  register: (full_name: string, email: string, password: string) =>
    apiRequest<TokenResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ full_name, email, password, role: "student" })
    }),
  me: (token: string) => apiRequest<User>("/auth/me", { token })
};

export const portalApi = {
  dashboard: (token: string) => apiRequest<Dashboard>("/progress/dashboard", { token }),
  resources: (token: string) => apiRequest<Resource[]>("/resources", { token }),
  ask: (token: string, question: string) =>
    apiRequest<ChatResponse>("/chat/ask", {
      method: "POST",
      token,
      body: JSON.stringify({ question })
    }),
  startInterview: (token: string, interview_type: "technical" | "hr", topic: string) =>
    apiRequest<InterviewTurn>("/interview/start", {
      method: "POST",
      token,
      body: JSON.stringify({ interview_type, topic })
    }),
  respondInterview: (token: string, session_id: number, answer: string) =>
    apiRequest<InterviewTurn>("/interview/respond", {
      method: "POST",
      token,
      body: JSON.stringify({ session_id, answer })
    }),
  uploadResource: (token: string, formData: FormData) =>
    apiRequest<Resource>("/resources/upload", {
      method: "POST",
      token,
      body: formData
    })
};

export async function streamChat(
  token: string,
  question: string,
  handlers: {
    onToken: (token: string) => void;
    onSources: (sources: Source[], grounded: boolean) => void;
    onDone: () => void;
  }
) {
  const response = await fetch(`${API_BASE_URL}/chat/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ question })
  });

  if (!response.ok || !response.body) {
    throw new Error("Streaming request failed");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";
    for (const rawEvent of events) {
      const eventName = rawEvent.match(/^event: (.+)$/m)?.[1];
      const dataLine = rawEvent.match(/^data: (.+)$/m)?.[1];
      if (!eventName || !dataLine) continue;
      const data = JSON.parse(dataLine);
      if (eventName === "meta") handlers.onSources(data.sources, data.grounded);
      if (eventName === "token") handlers.onToken(data.token);
      if (eventName === "done") handlers.onDone();
    }
  }
}
