"use client";

import * as React from "react";
import { Loader2, Send } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";

export function ChatInput({
  value,
  onChange,
  onSend,
  suggestions = [],
  onPickSuggestion,
  disabled,
  loading,
  placeholder = "Pergunte sobre indicadores de saúde do DATASUS…",
}: {
  value: string;
  onChange: (value: string) => void;
  onSend: () => void;
  suggestions?: string[];
  onPickSuggestion?: (text: string) => void;
  disabled?: boolean;
  loading?: boolean;
  placeholder?: string;
}) {
  const ref = React.useRef<HTMLTextAreaElement | null>(null);

  const resize = React.useCallback(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "0px";
    const next = Math.min(el.scrollHeight, 220);
    el.style.height = `${next}px`;
  }, []);

  React.useEffect(() => {
    resize();
  }, [value, resize]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!disabled && !loading) onSend();
    }
  };

  return (
    <div className="sticky bottom-0 w-full bg-background/80 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto w-full max-w-4xl px-4 pb-4 pt-3">
        {suggestions.length ? (
          <div className="mb-2 flex flex-wrap gap-2">
            {suggestions.map((s) => (
              <Button
                key={s}
                type="button"
                variant="secondary"
                size="sm"
                className="h-8 rounded-full px-3 text-xs"
                disabled={disabled || loading}
                onClick={() => onPickSuggestion?.(s)}
              >
                {s}
              </Button>
            ))}
          </div>
        ) : null}

        <div className="flex items-end gap-2 rounded-2xl border bg-card p-2 shadow-sm focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2 ring-offset-background">
          <Textarea
            ref={ref}
            value={value}
            onChange={(e) => onChange(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={disabled || loading}
            rows={1}
            className={cn(
              "max-h-[220px] min-h-[44px] resize-none border-0 bg-transparent px-3 py-2 shadow-none focus-visible:ring-0",
              "text-sm leading-6"
            )}
          />
          <Button
            type="button"
            size="icon"
            onClick={onSend}
            disabled={disabled || loading || value.trim().length === 0}
            className="h-10 w-10 rounded-xl"
            aria-label="Enviar"
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
          </Button>
        </div>
        <div className="mt-2 text-center text-xs text-muted-foreground">
          Este assistente fornece análises baseadas em dados públicos do DATASUS e não
          substitui orientação médica profissional.
        </div>
      </div>
    </div>
  );
}

