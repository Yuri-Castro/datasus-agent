"use client";

import * as React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { cn } from "@/lib/utils";

export function ChatMarkdown({ content, className }: { content: string; className?: string }) {
  return (
    <div
      className={cn(
        "prose prose-zinc dark:prose-invert max-w-none",
        "prose-headings:scroll-mt-24",
        "prose-h1:text-xl prose-h2:text-lg prose-h3:text-base",
        "prose-p:leading-7",
        className
      )}
    >
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          a: ({ className, ...props }) => (
            <a
              className={cn("underline underline-offset-4", className)}
              target="_blank"
              rel="noreferrer"
              {...props}
            />
          ),
          pre: ({ className, ...props }) => (
            <pre
              className={cn(
                "overflow-x-auto rounded-lg border bg-muted px-4 py-3 text-sm",
                className
              )}
              {...props}
            />
          ),
          code: ({ className, ...props }) => (
            <code
              className={cn(
                "rounded bg-muted px-1 py-0.5 font-mono text-[0.9em]",
                className
              )}
              {...props}
            />
          ),
          table: ({ className, ...props }) => (
            <div className="my-4 w-full overflow-x-auto rounded-lg border">
              <table
                className={cn("w-full border-collapse text-sm", className)}
                {...props}
              />
            </div>
          ),
          th: ({ className, ...props }) => (
            <th
              className={cn(
                "sticky top-0 z-10 border-b bg-muted px-3 py-2 text-left font-medium",
                className
              )}
              {...props}
            />
          ),
          thead: ({ className, ...props }) => (
            <thead className={cn("[&_th]:bg-muted", className)} {...props} />
          ),
          tbody: ({ className, ...props }) => (
            <tbody className={cn("[&_tr:nth-child(even)]:bg-muted/30", className)} {...props} />
          ),
          tr: ({ className, ...props }) => (
            <tr
              className={cn("border-b last:border-b-0 [&_td]:border-r last:[&_td]:border-r-0", className)}
              {...props}
            />
          ),
          td: ({ className, ...props }) => (
            <td className={cn("px-3 py-2 align-top", className)} {...props} />
          ),
          ul: ({ className, ...props }) => (
            <ul className={cn("my-3 list-disc pl-5", className)} {...props} />
          ),
          ol: ({ className, ...props }) => (
            <ol className={cn("my-3 list-decimal pl-5", className)} {...props} />
          ),
          blockquote: ({ className, ...props }) => (
            <blockquote
              className={cn("border-l-2 pl-4 italic text-muted-foreground", className)}
              {...props}
            />
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}

