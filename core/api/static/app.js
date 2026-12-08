"use strict";

const PROMPTS = [
  "¿Qué hace Script9?",
  "¿Cómo funciona el agente?",
  "Quiero que me llame una persona",
];

const sessionId =
  typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : "web-" + Date.now();

const chat = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendButton = document.getElementById("send");

let busy = false;

function scrollToEnd() {
  chat.scrollTop = chat.scrollHeight;
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

function externalLinkIcon() {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "2.2");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");
  const line = document.createElementNS(ns, "path");
  line.setAttribute("d", "M7 17 17 7");
  const arrow = document.createElementNS(ns, "path");
  arrow.setAttribute("d", "M7 7h10v10");
  svg.appendChild(line);
  svg.appendChild(arrow);
  return svg;
}

function addLine(role, text, links) {
  const row = element("div", "row " + role);
  if (role === "agent" && links && links.length > 0) {
    const wrap = element("div", "bubble-group");
    wrap.appendChild(element("p", "bubble", text));
    const linksRow = element("div", "links");
    links.forEach((link) => {
      const a = element("a", "link");
      a.href = link.url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.appendChild(document.createTextNode(link.label));
      a.appendChild(externalLinkIcon());
      linksRow.appendChild(a);
    });
    wrap.appendChild(linksRow);
    row.appendChild(wrap);
  } else {
    row.appendChild(element("p", "bubble", text));
  }
  chat.appendChild(row);
  scrollToEnd();
}

function showTyping() {
  const row = element("div", "row agent");
  const bubble = element("div", "bubble typing");
  for (let i = 0; i < 3; i++) bubble.appendChild(element("span"));
  row.appendChild(bubble);
  chat.appendChild(row);
  scrollToEnd();
  return row;
}

function renderWelcome() {
  const welcome = element("div", "welcome");
  const text = element(
    "p",
    "",
    "Hola. Soy el agente comercial de Script9 y, para que lo sepas desde el principio, soy una IA. Ayudo a academias a responder consultas de admisión y organizar oportunidades que llegan por su web. ¿Qué te trae por aquí?"
  );
  const chips = element("div", "chips");
  PROMPTS.forEach((prompt) => {
    const chip = element("button", "chip", prompt);
    chip.type = "button";
    chip.addEventListener("click", () => send(prompt));
    chips.appendChild(chip);
  });
  welcome.appendChild(text);
  welcome.appendChild(chips);
  chat.appendChild(welcome);
}

function setBusy(value) {
  busy = value;
  input.disabled = value;
  sendButton.disabled = value || !input.value.trim();
}

async function send(text) {
  const message = (text || "").trim();
  if (!message || busy) return;
  input.value = "";
  addLine("user", message);
  setBusy(true);
  const typing = showTyping();
  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message }),
    });
    if (!res.ok) {
      const detail = await res.text().catch(() => "");
      throw new Error(detail || "El servidor respondió " + res.status);
    }
    const data = await res.json();
    typing.remove();
    addLine("agent", data.reply, data.links);
  } catch (err) {
    typing.remove();
    addLine(
      "error",
      "No se pudo completar la respuesta: " + (err && err.message ? err.message : err)
    );
  } finally {
    setBusy(false);
  }
}

input.addEventListener("input", () => {
  sendButton.disabled = busy || !input.value.trim();
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  send(input.value);
});

renderWelcome();
setBusy(false);
input.focus();
