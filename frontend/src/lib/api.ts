import { getToken } from "./auth";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchAPI(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }

  return res;
}

export async function login(email: string, password: string) {
  const res = await fetchAPI("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  return res.json();
}

export async function register(email: string, password: string, name: string) {
  const res = await fetchAPI("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password, name }),
  });
  return res.json();
}

export async function sendMessage(message: string) {
  const res = await fetchAPI("/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
  return res.json();
}

export async function sendMessageStream(
  message: string,
  onToken: (token: string) => void,
  onSources?: (sources: Array<{ question: string; score: number }>) => void,
  onDone?: () => void,
) {
  const token = getToken();
  const res = await fetch(`${API_URL}/chat/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({ message }),
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }

  const reader = res.body?.getReader();
  if (!reader) throw new Error("No response body");

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
      if (line.startsWith("event: ")) {
        const event = line.slice(7).trim();
        // Next line should be data
        continue;
      }
      if (line.startsWith("data: ")) {
        const data = line.slice(6);
        // Determine event type from previous event line
        if (data === "") {
          onDone?.();
        } else {
          try {
            const parsed = JSON.parse(data);
            if (Array.isArray(parsed)) {
              onSources?.(parsed);
            } else {
              onToken(data);
            }
          } catch {
            onToken(data);
          }
        }
      }
    }
  }

  onDone?.();
}
