export type ChatRequest = {
  message: string;
  conversationId?: string;
};

export type ChatResponse = {
  id: string;
  role: "assistant";
  content: string;
  sources?: string[];
  createdAt: string;
};

export type StreamEvent =
  | { type: "status"; label?: string }
  | { type: "delta"; content: string }
  | { type: "sources"; sources: string[] }
  | { type: "done" };

function parseSseLines(text: string) {
  const lines = text.split(/\r?\n/);
  const events: string[] = [];
  let buf: string[] = [];
  for (const line of lines) {
    if (line === "") {
      if (buf.length) {
        events.push(buf.join("\n"));
        buf = [];
      }
      continue;
    }
    buf.push(line);
  }
  return { events, remainder: buf.join("\n") };
}

function parseSseEvent(raw: string): StreamEvent | null {
  const dataLines = raw
    .split("\n")
    .filter((l) => l.startsWith("data:"))
    .map((l) => l.slice(5).trimStart());
  if (!dataLines.length) return null;
  const data = dataLines.join("\n");
  if (data === "[DONE]") return { type: "done" };
  try {
    const json = JSON.parse(data) as any;
    if (json?.type === "status") return { type: "status", label: json.label };
    if (json?.type === "sources") return { type: "sources", sources: json.sources ?? [] };
    if (json?.type === "delta") return { type: "delta", content: json.content ?? "" };
    return null;
  } catch {
    return { type: "delta", content: data };
  }
}

export async function sendChatMessage(payload: ChatRequest): Promise<ChatResponse> {
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) throw new Error("chat_request_failed");
  return (await res.json()) as ChatResponse;
}

export async function* streamChatMessage(payload: ChatRequest): AsyncGenerator<StreamEvent> {
  const res = await fetch("/api/chat?stream=1", {
    method: "POST",
    headers: {
      "content-type": "application/json",
      accept: "text/event-stream",
    },
    body: JSON.stringify(payload),
  });

  const ct = res.headers.get("content-type") ?? "";
  if (!res.ok) throw new Error("chat_request_failed");

  if (!ct.includes("text/event-stream") || !res.body) {
    const json = (await res.json()) as ChatResponse;
    yield { type: "delta", content: json.content };
    if (json.sources?.length) yield { type: "sources", sources: json.sources };
    yield { type: "done" };
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const { events, remainder } = parseSseLines(buffer);
    buffer = remainder;
    for (const raw of events) {
      const ev = parseSseEvent(raw);
      if (!ev) continue;
      yield ev;
      if (ev.type === "done") return;
    }
  }

  yield { type: "done" };
}

