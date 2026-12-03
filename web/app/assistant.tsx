"use client";

import Image from "next/image";
import {
  AuiConfig,
  AssistantRuntimeProvider,
  Suggestions,
  useLocalRuntime,
  type ChatModelAdapter,
} from "@assistant-ui/react";
import { ShieldCheck } from "lucide-react";
import { Thread } from "@/components/assistant-ui/elements/thread.aui";
import script9Logo from "./icon.png";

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

const runtimeConfig = AuiConfig({
  suggestions: Suggestions([
    {
      title: "Automatizar una tarea",
      label: "Reducir trabajo manual",
      prompt:
        "Quiero automatizar una tarea repetitiva en mi empresa. Ayúdame a identificar un buen primer paso.",
    },
    {
      title: "Mejorar el seguimiento",
      label: "Captación y gestión de leads",
      prompt:
        "Quiero mejorar cómo captamos y hacemos seguimiento a nuestros leads. ¿Por dónde empiezo?",
    },
    {
      title: "Conectar herramientas",
      label: "Simplificar el trabajo diario",
      prompt:
        "Quiero conectar las herramientas que ya usamos para evitar tareas duplicadas.",
    },
    {
      title: "Explorar una idea",
      label: "Convertirla en una solución digital",
      prompt:
        "Tengo una idea para una solución digital y quiero explorar cómo podría hacerla realidad.",
    },
  ]),
});

const Header = () => (
  <header className="relative z-10 border-b border-white/[0.08] bg-slate-950/75 backdrop-blur-2xl">
    <div className="mx-auto flex h-[88px] max-w-7xl items-center justify-between px-4 sm:px-8">
      <div className="flex items-center gap-3">
        <div className="group relative">
          <div className="absolute -inset-1 rounded-[1.4rem] bg-emerald-400/20 opacity-0 blur-lg transition-opacity group-hover:opacity-100 motion-reduce:transition-none" />
          <Image
            src={script9Logo}
            alt="Script9 — Automatización B2B"
            priority
            className="relative size-16 rounded-[1.2rem] border border-white/10 object-cover shadow-[0_8px_24px_rgba(0,0,0,0.28)] transition-transform duration-300 group-hover:scale-[1.04] motion-reduce:transition-none"
          />
        </div>
        <div className="leading-tight">
          <p className="text-base font-semibold tracking-tight text-white sm:text-lg">
            Script9 <span className="text-emerald-300">Agent</span>
          </p>
          <p className="mt-1 text-xs text-zinc-400">
            Asistente de automatización B2B
          </p>
        </div>
      </div>
      <div className="hidden items-center gap-3 text-xs text-zinc-300 sm:flex">
        <span className="inline-flex items-center gap-2 rounded-full border border-white/[0.08] bg-white/[0.03] px-3 py-2 transition-colors hover:border-emerald-400/20 hover:bg-emerald-400/[0.05]">
          <ShieldCheck
            className="size-3.5 text-emerald-400"
            aria-hidden="true"
          />
          Respuestas aprobadas
        </span>
        <span className="inline-flex items-center gap-2 rounded-full border border-white/[0.08] bg-white/[0.03] px-3 py-2 transition-colors hover:border-emerald-400/20 hover:bg-emerald-400/[0.05]">
          <span className="relative flex size-2">
            <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400/60 motion-reduce:animate-none" />
            <span className="relative inline-flex size-2 rounded-full bg-emerald-400" />
          </span>
          Demo en vivo
        </span>
      </div>
    </div>
  </header>
);

export const Assistant = () => {
  const runtime = useLocalRuntime(adapter);
  return (
    <AssistantRuntimeProvider runtime={runtime} config={runtimeConfig}>
      <div className="relative isolate flex h-dvh flex-col overflow-hidden bg-[#05080b] text-zinc-100">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 overflow-hidden"
        >
          <div className="absolute -top-56 left-1/2 h-[34rem] w-[56rem] -translate-x-1/2 rounded-full bg-emerald-500/[0.08] blur-[120px]" />
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_50%_0%,rgba(16,185,129,0.06),transparent_58%)]" />
        </div>
        <Header />
        <main className="relative mx-auto flex min-h-0 w-full max-w-6xl flex-1 flex-col px-2 sm:px-5">
          <div className="min-h-0 flex-1 overflow-hidden">
            <Thread />
          </div>
        </main>
      </div>
    </AssistantRuntimeProvider>
  );
};
