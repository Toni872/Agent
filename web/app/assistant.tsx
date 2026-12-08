"use client";

import { ArrowUpRight } from "lucide-react";
import { useEffect, useRef, useState } from "react";

// One session id per page load; the backend scopes the server-side conversation store.
const sessionId =
  typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `web-${Date.now()}`;

type ChatLink = { label: string; url: string };
type Line = {
  role: "user" | "agent" | "error";
  text: string;
  links?: ChatLink[];
};

const PROMPTS = [
  "¿Qué hace Script9?",
  "¿Cómo funciona el agente?",
  "Quiero que me llame una persona",
];

export const Assistant = () => {
  const [lines, setLines] = useState<Line[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [lines, busy]);

  async function send(text: string) {
    const message = text.trim();
    if (!message || busy) return;
    setInput("");
    setLines((l) => [...l, { role: "user", text: message }]);
    setBusy(true);
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message }),
      });
      if (!res.ok) {
        const detail = await res.text().catch(() => "");
        throw new Error(detail || `Backend respondió ${res.status}`);
      }
      const data = (await res.json()) as { reply: string; links?: ChatLink[] };
      setLines((l) => [
        ...l,
        { role: "agent", text: data.reply, links: data.links },
      ]);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Error desconocido";
      setLines((l) => [...l, { role: "error", text: msg }]);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-dvh bg-[#0b1120] px-3 py-4 sm:px-6 sm:py-8">
      <div className="mx-auto flex min-h-[calc(100dvh-2rem)] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-[#1f2937] bg-[#111827] shadow-[0_24px_60px_-24px_rgba(0,0,0,0.6)] sm:min-h-[calc(100dvh-4rem)]">
        <header className="bg-gradient-to-br from-[#003d82] to-[#0056b3] px-5 py-4 text-white sm:px-6">
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-[18px] font-extrabold tracking-[0.02em]">
                Script<span className="text-[#10b981]">9</span>
              </p>
              <p className="mt-0.5 text-[11px] font-semibold tracking-[0.08em] text-[#a7c4ff]">
                AGENTE COMERCIAL 360
              </p>
            </div>
            <span className="rounded-full border border-white/25 bg-white/10 px-3 py-1 text-[11px] font-semibold text-white/90">
              Demo privada
            </span>
          </div>
        </header>

        <div className="border-b border-[#1e293b] px-5 py-4 sm:px-6">
          <div className="flex items-start gap-3">
            <span
              className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-full bg-emerald-500/10 text-[11px] font-extrabold tracking-wider text-emerald-400"
              aria-hidden="true"
            >
              S9
            </span>
            <div>
              <h1 className="text-[15px] font-bold text-white">
                Agente comercial
              </h1>
              <p className="mt-1 text-[13px] leading-5 text-[#94a3b8]">
                Pregúntame sobre Script9: qué hacemos, cómo funciona el agente
                comercial y si encaja en tu caso. Si lo necesitas, te derivo a
                una persona del equipo.
              </p>
            </div>
          </div>
        </div>

        <main
          className="min-h-0 flex-1 space-y-3 overflow-y-auto bg-[#0b1120] px-4 py-5 sm:px-6"
          aria-live="polite"
        >
          {lines.length === 0 && !busy && (
            <div className="rounded-xl border border-[#1e293b] bg-[rgba(30,41,59,0.5)] px-4 py-5">
              <p className="text-[15px] leading-6 text-[#e2e8f0]">
                Hola. Soy el agente comercial de Script9 y, para que lo sepas
                desde el principio, soy una IA. Ayudo a academias a responder
                consultas de admisión y organizar oportunidades que llegan por
                su web. ¿Qué te trae por aquí?
              </p>
              <div className="mt-3 flex flex-wrap gap-2">
                {PROMPTS.map((p) => (
                  <button
                    key={p}
                    type="button"
                    onClick={() => void send(p)}
                    className="rounded-full border border-[#334155] bg-[#111827] px-3.5 py-1.5 text-[13px] font-medium text-emerald-400 transition-colors hover:border-emerald-500 hover:bg-emerald-500/10"
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>
          )}

          {lines.map((line, i) => {
            if (line.role === "user") {
              return (
                <div key={i} className="flex justify-end">
                  <p className="max-w-[85%] rounded-2xl rounded-br-md bg-[#003d82] px-4 py-2.5 text-[15px] leading-6 break-words whitespace-pre-wrap text-white">
                    {line.text}
                  </p>
                </div>
              );
            }
            if (line.role === "agent") {
              return (
                <div key={i} className="flex justify-start">
                  <div className="max-w-[85%]">
                    <p className="rounded-2xl rounded-bl-md border border-[#1e293b] bg-[rgba(30,41,59,0.5)] px-4 py-2.5 text-[15px] leading-6 break-words whitespace-pre-wrap text-[#e2e8f0] shadow-[0_1px_2px_rgba(0,0,0,0.3)]">
                      {line.text}
                    </p>
                    {line.links && line.links.length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-2">
                        {line.links.map((link) => (
                          <a
                            key={link.url}
                            href={link.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1.5 rounded-full border border-[#334155] bg-[#111827] px-3 py-1.5 text-[13px] font-semibold text-emerald-400 transition-colors hover:border-emerald-500 hover:bg-emerald-500/10"
                          >
                            {link.label}
                            <ArrowUpRight
                              className="size-3.5"
                              aria-hidden="true"
                            />
                          </a>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              );
            }
            return (
              <div key={i} className="flex justify-start">
                <p
                  className="max-w-[85%] rounded-xl border border-red-500/30 bg-red-900/25 px-4 py-2.5 text-[13px] leading-5 text-red-300"
                  role="alert"
                >
                  No se pudo completar la respuesta: {line.text}
                </p>
              </div>
            );
          })}

          {busy && (
            <div className="flex justify-start">
              <div
                className="flex items-center gap-1.5 rounded-2xl rounded-bl-md border border-[#1e293b] bg-[rgba(30,41,59,0.5)] px-4 py-3"
                aria-label="El asistente está escribiendo"
              >
                <span className="size-1.5 animate-bounce rounded-full bg-[#64748b] [animation-delay:-0.24s]" />
                <span className="size-1.5 animate-bounce rounded-full bg-[#64748b] [animation-delay:-0.12s]" />
                <span className="size-1.5 animate-bounce rounded-full bg-[#64748b]" />
              </div>
            </div>
          )}
          <div ref={endRef} />
        </main>

        <form
          className="border-t border-[#1e293b] bg-[#111827] px-4 py-4 sm:px-6"
          onSubmit={(e) => {
            e.preventDefault();
            void send(input);
          }}
        >
          <label htmlFor="chat-input" className="sr-only">
            Escribe tu mensaje
          </label>
          <div className="flex items-center gap-2">
            <input
              id="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Escribe tu pregunta…"
              className="min-w-0 flex-1 rounded-xl border border-[#334155] bg-[#0b1120] px-4 py-3 text-[15px] text-[#e2e8f0] transition-colors outline-none placeholder:text-[#64748b] focus:border-[#003d82] focus:ring-2 focus:ring-[#003d82]/35"
              autoComplete="off"
              disabled={busy}
            />
            <button
              type="submit"
              disabled={busy || !input.trim()}
              className="rounded-xl bg-[#003d82] px-5 py-3 text-[14px] font-bold text-white transition-colors hover:bg-[#0069ff] disabled:cursor-not-allowed disabled:opacity-40"
            >
              Enviar
            </button>
          </div>
          <p className="mt-3 text-[12px] leading-5 text-[#64748b]">
            Usa contenido aprobado y no inventa datos. Si hace falta, deriva a
            una persona.
          </p>
        </form>
      </div>

      <p className="mx-auto mt-3 max-w-3xl text-center text-[11px] leading-5 text-[#64748b]">
        Demo privada preparada por Script9. Soy una IA y no sustituyo a una
        persona del equipo.
      </p>
    </div>
  );
};
