"use client";

import * as React from "react";
import { Loader2 } from "lucide-react";

import type { ChatMessageModel } from "@/components/chat/types";
import { ChatMessage } from "@/components/chat/chat-message";
import { ChatInput } from "@/components/chat/chat-input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { streamChatMessage } from "@/lib/api";

function createId() {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  return `${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

const SUGGESTIONS = [
  "Internações por dengue em 2023",
  "Mortalidade infantil por estado",
  "Comparar internações por região",
];

export function ChatContainer() {
  const [messages, setMessages] = React.useState<ChatMessageModel[]>([]);
  const [value, setValue] = React.useState("");
  const [loading, setLoading] = React.useState(false);
  const [statusLabel, setStatusLabel] = React.useState<string | null>(null);

  const bottomRef = React.useRef<HTMLDivElement | null>(null);
  const scrollToBottom = React.useCallback(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, []);

  React.useEffect(() => {
    scrollToBottom();
  }, [messages.length, scrollToBottom]);

  const sendText = async (text: string) => {
    const cleaned = text.trim();
    if (!cleaned || loading) return;

    const userMsg: ChatMessageModel = {
      id: createId(),
      role: "user",
      content: cleaned,
      createdAt: new Date(),
    };

    const assistantId = createId();
    const assistantMsg: ChatMessageModel = {
      id: assistantId,
      role: "assistant",
      content: "",
      createdAt: new Date(),
    };

    setValue("");
    setLoading(true);
    setStatusLabel("🔍 Consultando bases do DATASUS…");
    setMessages((prev) => [...prev, userMsg, assistantMsg]);

    try {
      let full = "";
      let sources: string[] | undefined;

      for await (const event of streamChatMessage({ message: cleaned })) {
        if (event.type === "status") {
          setStatusLabel(event.label ?? "🔍 Consultando bases do DATASUS…");
          continue;
        }
        if (event.type === "sources") {
          sources = event.sources;
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, sources } : m))
          );
          continue;
        }
        if (event.type === "delta") {
          full += event.content;
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, content: full } : m))
          );
        }
      }
    } catch {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? {
                ...m,
                content:
                  "Não foi possível obter resposta agora. Tente novamente em instantes.",
              }
            : m
        )
      );
    } finally {
      setLoading(false);
      setStatusLabel(null);
      scrollToBottom();
    }
  };

  const onSend = async () => {
    await sendText(value);
  };

  return (
    <div className="flex h-dvh flex-col">
      <header className="border-b bg-background">
        <div className="mx-auto w-full max-w-4xl px-4 py-5">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="text-base font-semibold tracking-tight">
                Assistente DATASUS
              </div>
              <div className="mt-1 text-sm text-muted-foreground">
                Análises baseadas em dados públicos de saúde
              </div>
            </div>

            {statusLabel ? (
              <div className="flex items-center gap-2 rounded-full border bg-muted px-3 py-1 text-xs text-muted-foreground">
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
                <span>{statusLabel}</span>
              </div>
            ) : null}
          </div>
        </div>
      </header>

      <div className="flex min-h-0 flex-1">
        <ScrollArea className="h-full w-full">
          <div className="mx-auto w-full max-w-4xl px-4 py-6">
            {messages.length === 0 ? (
              <div className="mx-auto max-w-2xl rounded-xl border bg-card px-6 py-6 text-sm shadow-sm">
                <div className="text-base font-semibold tracking-tight">
                  Comece com uma pergunta
                </div>
                <div className="mt-2 text-sm text-muted-foreground">
                  Exemplos de consultas para análises de indicadores, internações,
                  mortalidade, séries temporais e comparações regionais.
                </div>
                <ul className="mt-4 list-disc space-y-2 pl-5 text-sm">
                  {SUGGESTIONS.map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ul>
                <div className="mt-4 text-xs text-muted-foreground">
                  As respostas podem incluir tabelas e fontes (ex.: SIH/SUS, SIM, CNES).
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                {messages.map((m) => (
                  <ChatMessage key={m.id} message={m} />
                ))}
              </div>
            )}
              <div ref={bottomRef} />
          </div>
        </ScrollArea>
      </div>

      <ChatInput
        value={value}
        onChange={setValue}
        onSend={onSend}
        suggestions={SUGGESTIONS}
        onPickSuggestion={(text) => {
          if (loading) return;
          void sendText(text);
        }}
        loading={loading}
        disabled={loading}
      />
    </div>
  );
}

