// The home page as an app: its icon on a phone or a computer, and notices
// that show with the page closed. The worker (sw.js) does the showing;
// Dvara (its webpush.py) keeps which browsers asked and sends to them.
//
// A browser allows a worker, and so these notices, only over https or from
// the computer the page runs on. At the house's plain http address the
// icon still works and the ntfy app carries the notices, so every place
// that can't do it says why and what does.
"use strict";

const WAIT = 30000;      // a browser that can't reach its push server says nothing

const appState = { prompt: null, worker: null };

const standalone = () => window.matchMedia("(display-mode: standalone)").matches
  || navigator.standalone === true;
const onApple = () => /iPhone|iPad|iPod/.test(navigator.userAgent)
  || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();      // offered from the menu, not over the chat
  appState.prompt = event;
});
window.addEventListener("appinstalled", () => { appState.prompt = null; if (me) drawAccount(); });

if (window.isSecureContext && "serviceWorker" in navigator) {
  appState.worker = navigator.serviceWorker.register("/sw.js").catch(() => null);
  navigator.serviceWorker.addEventListener("message", (event) => {
    if (event.data && event.data.go === "notices") location.hash = "notices";
  });
}

// "Install as an app", in the menu at your name: the browser's own question
// when it has one ready, else the steps for this device.
function installItem() {
  if (standalone()) return null;
  return menuItem("Install as an app", "Its own icon and window", async () => {
    const ready = appState.prompt;
    if (ready) {
      appState.prompt = null;      // good for one question
      ready.prompt();
      return;
    }
    document.getElementById("install-steps").replaceChildren(...installSteps());
    document.getElementById("install").showModal();
  });
}

function installSteps() {
  if (onApple()) {
    return [h("li", {}, "Open this page in Safari."),
      h("li", {}, "Press Share, then “Add to Home Screen”, then Add."),
      h("li", {}, "Open the new icon and sign in once more: it starts with nothing Safari knew.")];
  }
  if (/Android/.test(navigator.userAgent)) {
    return [h("li", {}, "Open this page in Chrome."),
      h("li", {}, "Press ⋮, then “Add to Home screen”, then Add."),
      ...(window.isSecureContext ? [] : [h("li", {}, "At this address (http, not https) " +
        "the icon opens in an ordinary Chrome tab.")])];
  }
  return [h("li", {}, "In Chrome or Edge, press the install mark at the right of the " +
      "address bar, or ⋮ → “Cast, save and share” → “Install page as app”."),
    h("li", {}, "Firefox has no apps of this kind: bookmark the page there.")];
}

/* -- notices in this browser ------------------------------------------------- */

async function subscription() {
  const worker = appState.worker && await appState.worker;
  if (!worker || !worker.pushManager) return null;
  return worker.pushManager.getSubscription();
}

async function markOf(endpoint) {
  const sum = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(endpoint));
  return [...new Uint8Array(sum)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 16);
}

// why this browser can't, in words; "" when it can
function cannot() {
  if (!window.isSecureContext) {
    return "This browser shows notices only from an https address, or on the computer " +
      "Sarathi runs on. This address is plain http.";
  }
  if (onApple() && !standalone()) {
    return "On an iPhone or iPad, install this page first (your name → Install as an app), " +
      "then turn notices on from the new icon.";
  }
  if (!appState.worker || !("PushManager" in window) || !("Notification" in window)) {
    return "This browser can't show notices with the page closed.";
  }
  return "";
}

async function turnOn(key) {
  if (await Notification.requestPermission() !== "granted") {
    throw new Error("your browser didn't allow it");
  }
  const worker = await navigator.serviceWorker.ready;
  const old = await worker.pushManager.getSubscription();
  if (old) await old.unsubscribe();      // it may be for a key the house no longer has
  const signUp = Promise.race([
    worker.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: Uint8Array.from(
        atob(key.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0)),
    }),
    new Promise((_, no) => setTimeout(() => no(new Error(
      "your browser couldn't reach its maker's push server")), WAIT)),
  ]);
  const sub = await signUp.catch((err) => {
    // Brave comes with this off, and says only "push service error"
    throw navigator.brave ? new Error("Brave has this turned off. In its settings, under " +
      "Privacy and security, turn on “Use Google services for push messaging”, restart " +
      "Brave, and press the button again.") : err;
  });
  try {
    await api("/api/chat/push/device", { subscription: sub.toJSON() });
  } catch (err) {
    await sub.unsubscribe().catch(() => {});
    throw err;
  }
}

async function turnOff() {
  const sub = await subscription();
  if (!sub) return;
  try { await api("/api/chat/push/forget", { endpoint: sub.endpoint }); }
  finally { await sub.unsubscribe(); }
}

// what "Notices on this device" says about this browser (page.js draws the rest)
async function browserNotices(got) {
  if (!got.key) return null;
  const why = cannot();
  if (why) return h("p.meta", {}, why + (got.on ? " The ntfy app, below, works from here." : ""));
  const sub = await subscription().catch(() => null);
  const on = Boolean(sub && Notification.permission === "granted"
    && (got.devices || []).includes(await markOf(sub.endpoint)));
  const box = h("div.push-here", {});
  const said = h("p.meta", { role: "status" }, on
    ? "Notices show on this device, with this page closed too."
    : Notification.permission === "denied"
      ? "This browser was told not to show notices from here. Allow them in its settings " +
        "for this site, then press the button."
      : "Show them on this device, with this page closed too. Nothing to install.");
  const button = h(`button.${on ? "no" : "yes"}`, { type: "button" },
    on ? "Turn off on this device" : "Turn on on this device");
  button.addEventListener("click", async () => {
    button.disabled = true;
    said.textContent = on ? "Turning them off…" : "Asking your browser, then sending a first one…";
    try {
      await (on ? turnOff() : turnOn(got.key));
      drawPush();
    } catch (err) {
      said.textContent = `That didn't work: ${err.message}`;
      button.disabled = false;
    }
  });
  box.append(said, button, h("p.meta", {}, "They come by way of your browser maker's push " +
    "server, sealed: it sees that a notice came, never the words."));
  return box;
}

/* -- the owner's key, typed in: an icon can't be handed "#token=" ------------ */

function keyIn(text) {
  const found = /[#&?]token=([^&\s]+)/.exec(text);
  return found ? decodeURIComponent(found[1]) : text.trim();
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("install-close").addEventListener("click",
    () => document.getElementById("install").close());
  document.getElementById("key-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const box = document.getElementById("signin-key");
    const said = document.getElementById("key-problem");
    said.hidden = true;
    try {
      const key = keyIn(box.value);
      const res = await fetch("/api/me", { cache: "no-store",
        headers: { Authorization: `Bearer ${key}` } });
      if (!res.ok || !(await res.json()).owner) throw new Error("That isn't this house's key.");
      box.value = "";
      keep(KEY, key);
      token = key;
      refresh();
    } catch (err) {
      said.textContent = err.message;
      said.hidden = false;
    }
  });
});
