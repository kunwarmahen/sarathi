// The home page's worker: what the browser keeps running when the page is
// closed. It does two things. It shows a notice Dvara sent to this browser
// (Dvara's webpush.py: sealed for it alone, opened by the browser), with
// the buttons that came with it. And when the house can't be reached it
// says so, where the browser would show its own error page.
//
// IT KEEPS NOTHING. No page, answer or key is stored here: every request
// but the page itself goes past this worker, and a house that is off shows
// one line of words, never yesterday's chat. It holds no key either: a
// button sends the mark it came with, good for that one answer.
"use strict";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

const AWAY = `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Sarathi</title>
<style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;max-width:26rem;
margin:20vh auto;padding:0 1.25rem}a{color:#a3500a}@media(prefers-color-scheme:dark){a{color:#ffb877}}</style>
<h1>Can't reach the house</h1><p>Sarathi runs on a computer at home. Either this device isn't
on a network that reaches it, or that computer is off.</p><p><a href="/">Try again</a></p></html>`;

self.addEventListener("fetch", (event) => {
  const { pathname, origin } = new URL(event.request.url);
  if (event.request.mode !== "navigate" || origin !== self.location.origin
      || !["/", "/index.html"].includes(pathname)) return;
  event.respondWith(fetch(event.request).catch(() => new Response(AWAY, {
    status: 503, headers: { "Content-Type": "text/html; charset=utf-8" } })));
});

const LOOK = { icon: "/icons/app-192.png", badge: "/icons/app-192.png" };

self.addEventListener("push", (event) => {
  let got = {};
  try { got = event.data ? event.data.json() : {}; } catch (_) { /* not ours: say little */ }
  const buttons = Array.isArray(got.buttons) ? got.buttons : [];
  event.waitUntil(self.registration.showNotification("Your agents", {
    ...LOOK,
    body: String(got.text || "Something for you on the page."),
    silent: Boolean(got.quiet),
    requireInteraction: buttons.length > 0,
    // a browser draws two at most, an iPhone none; a tap opens the page
    actions: buttons.slice(0, 2).map((b, n) => ({ action: String(n), title: String(b.label) })),
    data: { presses: buttons.map((b) => b.press) },
  }));
});

async function open() {
  const pages = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
  const page = pages.find((c) => new URL(c.url).pathname === "/");
  if (!page) return self.clients.openWindow("/#notices");
  page.postMessage({ go: "notices" });
  return page.focus();
}

async function press(one) {
  let said;
  try {
    const res = await fetch("/api/push/answer", { method: "POST", cache: "no-store",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...one, via: "page" }) });
    const got = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(got.detail || `status ${res.status}`);
    // a slash word went into the chat, and its answer is there
    said = String(got.said || "").startsWith("/") ? "Sent. The answer is in your chat."
                                                  : String(got.said || "Done.");
  } catch (err) {
    said = `That wasn't sent: ${err.message}. Answer it on the page.`;
  }
  return self.registration.showNotification("Your agents", { ...LOOK, body: said, silent: true });
}

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const one = ((event.notification.data || {}).presses || [])[Number(event.action || NaN)];
  event.waitUntil(one ? press(one) : open());
});
