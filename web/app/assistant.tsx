"use client";

import {
  AssistantRuntimeProvider,
  useLocalRuntime,
  type ChatModelAdapter,
} from "@assistant-ui/react";
import { Bot, ShieldCheck, Sparkles } from "lucide-react";
import { Thread } from "@/components/assistant-ui/elements/thread.aui";

// One session id per page load; the backend is stateless per message, so this
// only scopes the server-side conversation store.
const sessionId =
  typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `web-${Date.now()}`;

const adapter: ChatModelAdapter = {
  async run({ messages, abortSignal }) {
    const lastUser = [...messages].reverse().find((m) => m.role === "user");
    const text =
      lastUser?.content
        .filter((p): p is { type: "text"; text: string } => p.type === "text")
        .map((p) => p.text)
        .join("") ?? "";

    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: text }),
      signal: abortSignal,
    });

    if (!res.ok) {
      const detail = await res.text().catch(() => "");
      throw new Error(detail || `Backend responded ${res.status}`);
    }

    const data = (await res.json()) as { reply: string };
    return { content: [{ type: "text", text: data.reply }] };
  },
};

const Header = () => (
  <header className="border-b border-white/10 bg-black/20 backdrop-blur-md">
    <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-4 sm:px-6">
      <div className="flex items-center gap-3">
        <div className="flex size-9 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400 ring-1 ring-emerald-500/30">
          <Bot className="size-5" aria-hidden="true" />
        </div>
        <div className="leading-tight">
          <p className="text-sm font-semibold tracking-tight text-white">
            Agent Core
          </p>
          <p className="text-xs text-zinc-400">Asistente conversacional</p>
        </div>
      </div>
      <div className="hidden items-center gap-4 text-xs text-zinc-400 sm:flex">
        <span className="inline-flex items-center gap-1.5">
          <ShieldCheck
            className="size-3.5 text-emerald-400"
            aria-hidden="true"
          />
          Respuestas aprobadas
        </span>
        <span className="inline-flex items-center gap-1.5">
          <Sparkles className="size-3.5 text-emerald-400" aria-hidden="true" />
          Demo en vivo
        </span>
      </div>
    </div>
  </header>
);

export const Assistant = () => {
  const runtime = useLocalRuntime(adapter);
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <div className="flex h-dvh flex-col bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-emerald-950/30 via-zinc-950 to-zinc-950 text-zinc-100">
        <Header />
        <main className="mx-auto flex min-h-0 w-full max-w-5xl flex-1 flex-col px-2 sm:px-4">
          <div className="min-h-0 flex-1 overflow-hidden">
            <Thread />
          </div>
        </main>
      </div>
    </AssistantRuntimeProvider>
  );
};
