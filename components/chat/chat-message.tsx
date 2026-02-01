"use client";

import * as React from "react";

import type { ChatMessageModel } from "@/components/chat/types";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { ChatMarkdown } from "./chat-markdown";

function splitSummary(content: string): { summary?: string; rest: string } {
  const re = /^###\s*(síntese|sintese)\s*$/gim;
  const m = re.exec(content);
  if (!m || m.index == null) return { rest: content };

  const start = m.index + m[0].length;
  const after = content.slice(start);
  const next = after.search(/^###\s+/m);
  const rawSummary = (next === -1 ? after : after.slice(0, next)).trim();
  const rest = (next === -1 ? "" : after.slice(next)).trim();

  if (!rawSummary) return { rest: content };
  return { summary: rawSummary, rest: rest ? rest : content };
}

export function ChatMessage({ message }: { message: ChatMessageModel }) {
  const isUser = message.role === "user";
  const parts = !isUser ? splitSummary(message.content) : { rest: message.content };

  return (
    <div className={cn("flex w-full", isUser ? "justify-end" : "justify-start")}>
      <div className={cn("w-full max-w-3xl", isUser ? "pl-10" : "pr-10")}>
        {isUser ? (
          <div className="ml-auto w-fit max-w-full rounded-2xl border bg-muted px-4 py-3 text-foreground shadow-sm">
            <ChatMarkdown content={message.content} className="[&_*]:break-words prose-sm" />
          </div>
        ) : (
          <Card className="px-5 py-4 shadow-sm">
            {parts.summary ? (
              <div className="mb-4 rounded-lg border bg-muted/40 px-4 py-3">
                <div className="mb-2 text-xs font-medium text-muted-foreground">
                  📊 Síntese
                </div>
                <ChatMarkdown content={parts.summary} className="prose-sm [&_*]:break-words" />
              </div>
            ) : null}

            <ChatMarkdown content={parts.rest} className="prose-sm [&_*]:break-words" />

            <div className="mt-5 rounded-lg border bg-muted/30 px-4 py-3">
              <div className="text-xs font-medium text-muted-foreground">📚 Fontes</div>
              {message.sources?.length ? (
                <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-muted-foreground">
                  {message.sources.map((s) => (
                    <li key={s}>Fonte: {s}</li>
                  ))}
                </ul>
              ) : (
                <div className="mt-2 text-xs text-muted-foreground">
                  Fontes não informadas nesta resposta.
                </div>
              )}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}

