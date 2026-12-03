"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowDownToLine, ArrowLeft, RefreshCw } from "lucide-react";

type LeadStatus = "active" | "handoff" | "do_not_contact";
type ContactCaptureStatus =
  | "not_requested"
  | "awaiting"
  | "captured"
  | "declined";

type LeadInboxItem = {
  session_id: string;
  last_activity: string;
  status: LeadStatus;
  contact_capture_status: ContactCaptureStatus;
  name: string | null;
  email: string | null;
  phone: string | null;
  objective: string | null;
  level: string | null;
  availability: string | null;
  deadline: string | null;
  decision_maker: string | null;
  budget: string | null;
  last_message: string | null;
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function isLeadInboxItem(value: unknown): value is LeadInboxItem {
  if (!isRecord(value)) return false;
  return (
    typeof value.session_id === "string" &&
    typeof value.last_activity === "string" &&
    ["active", "handoff", "do_not_contact"].includes(String(value.status)) &&
    ["not_requested", "awaiting", "captured", "declined"].includes(
      String(value.contact_capture_status),
    ) &&
    [
      "name",
      "email",
      "phone",
      "objective",
      "level",
      "availability",
      "deadline",
      "decision_maker",
      "budget",
      "last_message",
    ].every((key) => value[key] === null || typeof value[key] === "string")
  );
}

function csvCell(value: string | null): string {
  const normalized = value ?? "";
  const safe = /^[\t\r\n ]*[=+\-@]/.test(normalized)
    ? `'${normalized}`
    : normalized;
  return `"${safe.replaceAll('"', '""')}"`;
}

function exportCsv(items: LeadInboxItem[]) {
  const columns: Array<[string, (item: LeadInboxItem) => string | null]> = [
    ["ID de sesión", (item) => item.session_id],
    ["Última actividad", (item) => item.last_activity],
    ["Estado", (item) => item.status],
    ["Estado del contacto", (item) => item.contact_capture_status],
    ["Nombre", (item) => item.name],
    ["Email", (item) => item.email],
    ["Teléfono", (item) => item.phone],
    ["Objetivo", (item) => item.objective],
    ["Nivel", (item) => item.level],
    ["Disponibilidad", (item) => item.availability],
    ["Plazo", (item) => item.deadline],
    ["Decisor", (item) => item.decision_maker],
    ["Presupuesto", (item) => item.budget],
    ["Último mensaje", (item) => item.last_message],
  ];
  const csv = [
    columns.map(([label]) => csvCell(label)).join(","),
    ...items.map((item) =>
      columns.map(([, value]) => csvCell(value(item))).join(","),
    ),
  ].join("\r\n");
  const blob = new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "script9-leads.csv";
  anchor.click();
  URL.revokeObjectURL(url);
}

function statusLabel(status: LeadStatus): string {
  if (status === "handoff") return "Requiere seguimiento";
  if (status === "do_not_contact") return "No contactar";
  return "En conversación";
}

function contactStatusLabel(status: ContactCaptureStatus): string {
  if (status === "awaiting") return "Contacto pendiente";
  if (status === "captured") return "Contacto recibido";
  if (status === "declined") return "No compartido";
  return "No solicitado";
}

function LeadValue({ children }: { children: string | null }) {
  return <span>{children || "—"}</span>;
}

export function LeadsInbox() {
  const [items, setItems] = useState<LeadInboxItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch("/api/leads", { cache: "no-store" });
      const payload: unknown = await response.json().catch(() => null);
      if (!response.ok) {
        const detail =
          isRecord(payload) && typeof payload.error === "string"
            ? payload.error
            : `Error al cargar leads (${response.status})`;
        throw new Error(detail);
      }
      if (
        !isRecord(payload) ||
        !Array.isArray(payload.items) ||
        !payload.items.every(isLeadInboxItem)
      ) {
        throw new Error("La respuesta de leads tiene un formato inesperado.");
      }
      setItems(payload.items);
    } catch (reason) {
      setError(
        reason instanceof Error
          ? reason.message
          : "No se pudo cargar la bandeja.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return (
    <main className="min-h-dvh bg-zinc-950 px-4 py-8 text-zinc-100 sm:px-8">
      <div className="mx-auto max-w-7xl">
        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <Link
              href="/"
              className="mb-3 inline-flex items-center gap-2 text-sm text-zinc-400 hover:text-white"
            >
              <ArrowLeft className="size-4" aria-hidden="true" />
              Volver al chat
            </Link>
            <h1 className="text-2xl font-semibold tracking-tight">
              Bandeja de leads
            </h1>
            <p className="mt-1 text-sm text-zinc-400">
              Script9 · Revisión manual · No se conecta a ningún CRM
            </p>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => void refresh()}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg border border-white/10 px-4 py-2 text-sm hover:bg-white/5 disabled:opacity-50"
            >
              <RefreshCw
                className={`size-4 ${loading ? "animate-spin" : ""}`}
                aria-hidden="true"
              />
              Actualizar
            </button>
            <button
              type="button"
              onClick={() => exportCsv(items)}
              disabled={loading || items.length === 0}
              className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-zinc-950 hover:bg-emerald-400 disabled:opacity-50"
            >
              <ArrowDownToLine className="size-4" aria-hidden="true" />
              Exportar CSV
            </button>
          </div>
        </header>

        <section className="rounded-xl border border-white/10 bg-white/[0.03]">
          <div className="border-b border-white/10 px-5 py-4">
            <p className="text-sm text-zinc-300">
              {loading ? "Cargando…" : `${items.length} conversaciones`}
            </p>
            <p className="mt-1 text-xs text-zinc-500">
              Los contactos solo se guardan si la persona pide seguimiento y
              comparte un email o teléfono.
            </p>
          </div>

          {error ? (
            <p
              role="alert"
              className="m-5 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-200"
            >
              {error}
            </p>
          ) : loading ? (
            <p
              className="p-8 text-center text-sm text-zinc-400"
              aria-live="polite"
            >
              Cargando leads…
            </p>
          ) : items.length === 0 ? (
            <p className="p-8 text-center text-sm text-zinc-400">
              Todavía no hay conversaciones para mostrar.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[1100px] text-left text-sm">
                <thead className="bg-white/[0.03] text-xs tracking-wide text-zinc-500 uppercase">
                  <tr>
                    <th scope="col" className="px-4 py-3">
                      Estado
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Contacto
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Cualificación
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Última actividad
                    </th>
                    <th scope="col" className="px-4 py-3">
                      Último mensaje
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {items.map((item) => {
                    const doNotContact = item.status === "do_not_contact";
                    return (
                      <tr
                        key={item.session_id}
                        className={doNotContact ? "text-zinc-500" : ""}
                      >
                        <td className="px-4 py-4 align-top">
                          <span
                            className={`inline-flex rounded-full px-2.5 py-1 text-xs ${
                              doNotContact
                                ? "bg-red-500/10 text-red-300"
                                : item.status === "handoff"
                                  ? "bg-amber-500/10 text-amber-200"
                                  : "bg-zinc-500/10 text-zinc-300"
                            }`}
                          >
                            {statusLabel(item.status)}
                          </span>
                          <p className="mt-2 text-xs text-zinc-500">
                            {contactStatusLabel(item.contact_capture_status)}
                          </p>
                          <p className="mt-2 max-w-36 font-mono text-[10px] break-all text-zinc-600">
                            {item.session_id}
                          </p>
                        </td>
                        <td className="px-4 py-4 align-top">
                          <p className="font-medium text-zinc-100">
                            {item.name || "Sin nombre"}
                          </p>
                          {item.email && !doNotContact ? (
                            <a
                              className="mt-1 block text-emerald-300 hover:underline"
                              href={`mailto:${item.email}`}
                            >
                              {item.email}
                            </a>
                          ) : item.email ? (
                            <p className="mt-1">{item.email}</p>
                          ) : null}
                          {item.phone && !doNotContact ? (
                            <a
                              className="mt-1 block text-emerald-300 hover:underline"
                              href={`tel:${item.phone}`}
                            >
                              {item.phone}
                            </a>
                          ) : item.phone ? (
                            <p className="mt-1">{item.phone}</p>
                          ) : null}
                        </td>
                        <td className="max-w-64 px-4 py-4 align-top text-xs leading-5 text-zinc-400">
                          <p>
                            <span className="text-zinc-500">Objetivo:</span>{" "}
                            <LeadValue>{item.objective}</LeadValue>
                          </p>
                          <p>
                            <span className="text-zinc-500">Nivel:</span>{" "}
                            <LeadValue>{item.level}</LeadValue>
                          </p>
                          <p>
                            <span className="text-zinc-500">
                              Disponibilidad:
                            </span>{" "}
                            <LeadValue>{item.availability}</LeadValue>
                          </p>
                          <p>
                            <span className="text-zinc-500">Plazo:</span>{" "}
                            <LeadValue>{item.deadline}</LeadValue>
                          </p>
                          <p>
                            <span className="text-zinc-500">Decisor:</span>{" "}
                            <LeadValue>{item.decision_maker}</LeadValue>
                          </p>
                          <p>
                            <span className="text-zinc-500">Presupuesto:</span>{" "}
                            <LeadValue>{item.budget}</LeadValue>
                          </p>
                        </td>
                        <td className="px-4 py-4 align-top text-xs whitespace-nowrap text-zinc-400">
                          {new Date(item.last_activity).toLocaleString("es-ES")}
                        </td>
                        <td className="max-w-72 px-4 py-4 align-top text-xs text-zinc-400">
                          {item.last_message || "—"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
