"use strict";
// The owner's Settings: every settings file as forms, and each as text.
// Uses page.js's h(), api() and show(). Every value goes in as text.
// Nothing is decided here: each change goes to the program whose file it
// is (editing.py on the server), which checks it before writing.

const sets = { data: null, tab: "people", editing: null, checked: null };

const TABS = [["people", "People", "Who can talk to your agents"],
              ["household", "Household", "What every agent knows about home"],
              ["agents", "Agents", "Tools, models and memory"],
              ["rules", "Rules", "What may happen without asking"],
              ["accounts", "Accounts", "What sign-ins may do"],
              ["sarathi", "Sarathi", "Models, addresses and programs"],
              ["keys", "Keys", "Passwords and tokens"],
              ["vaani", "Voice", "Each puck, and who it answers"],
              ["check", "Check", "What's wrong, backups, versions"]];

const RUNGS = { "": "Not set: asked before anything changes", read_only: "Read only: never asked",
                ask: "Asked before anything changes", yolo: "Never asked: anything" };

function said(text, bad) {
  const el = document.getElementById("settings-said");
  el.textContent = text || "";
  el.classList.toggle("warn", !!bad);
}

async function drawSettings() {
  show("settings", true);
  try {
    sets.data = await api("/api/settings");
    document.getElementById("settings-state").textContent = "";
  } catch (err) {
    document.getElementById("settings-state").textContent = `Couldn't read them: ${err.message}`;
    return;
  }
  drawTabs();
}

function drawTabs() {
  const bar = document.getElementById("settings-tabs");
  // Vaani's tab only where Vaani is on
  const tabs = TABS.filter(([id]) => id !== "vaani" || sets.data.sarathi.vaani?.on);
  if (!tabs.some(([id]) => id === sets.tab)) sets.tab = "people";
  document.body.dataset.tab = sets.tab;
  document.getElementById("settings-title").textContent = tabs.find(([id]) => id === sets.tab)[1];
  bar.replaceChildren(...tabs.map(([id, label, hint]) => {
    const b = h("button.tab", { type: "button", role: "tab",
                                "aria-selected": sets.tab === id ? "true" : "false" },
                h("span", {}, label), h("span.hint", {}, hint));
    b.addEventListener("click", () => { sets.tab = id; sets.editing = null; said(""); drawTabs(); });
    return b;
  }));
  const draw = { people: drawPeopleTab, household: drawHouseholdTab, agents: drawAgentsTab,
                 rules: drawRulesTab,
                 accounts: drawAccountsTab, sarathi: drawSarathiTab, keys: drawKeysTab,
                 vaani: drawVaaniTab, check: drawCheckTab };
  document.getElementById("settings-body").replaceChildren(
    ...[draw[sets.tab]()].flat().filter((kid) => kid != null));
}

// After an agent is added: whether you can talk to it already. Dvara lets
// you use only the agents ticked for you under People, unless you have
// every agent; one button adds it to your own list, so nobody needs a
// second trip to People to find that out.
function offerUse(name) {
  const d = sets.data.dvara;
  const owner = sets.data.sarathi.dvara?.owner;
  const me = d && d.people.find((x) => x.id === owner);
  if (!me || !me.agents || me.agents.includes(name)) {
    return said(`${name} is added. Pick it in the chat to talk to it.`);
  }
  const el = document.getElementById("settings-said");
  el.classList.remove("warn");
  el.replaceChildren(`${name} is added, but you can't talk to it yet: under People, ` +
    `you may use only ${me.agents.join(", ")}. `,
    button("Let me use it", () => save(`/api/settings/person/${encodeURIComponent(owner)}`,
      { agents: [...me.agents, name] },
      () => said(`You can use ${name} now. Pick it in the chat.`))));
}

// A change, sent; the result said; everything read again.
async function save(path, body, after) {
  said("Saving…");
  try {
    const got = await api(path, body);
    sets.editing = null;
    if (got.restart) needsApply();
    await drawSettings();
    said(got.said || "Saved.");
    if (after) after(got);
  } catch (err) {
    said(err.message, true);
  }
}

function needsApply() {
  const box = document.getElementById("settings-apply");
  const go = h("button.open", { type: "button" }, "Apply: start everything again");
  go.addEventListener("click", async () => {
    go.disabled = true;
    try {
      const got = await api("/api/settings/apply", {});
      box.replaceChildren(got.said);
    } catch (err) { box.replaceChildren(`That didn't work: ${err.message}`); }
  });
  box.replaceChildren(h("span", {}, "Some of this takes effect when everything starts again. "), go);
  box.hidden = false;
}

// ---- small pieces ------------------------------------------------------------------

function field(label, input, hint) {
  const id = `f-${Math.random().toString(36).slice(2, 9)}`;
  input.id = id;
  return h("div.field", {}, h("label", { for: id }, label), input,
           hint ? h("div.hint", {}, hint) : null);
}

function text(value, attrs) {
  const el = h("input", { type: "text", ...(attrs || {}) });
  el.value = value == null ? "" : String(value);
  return el;
}

function check(on) {
  const el = h("input", { type: "checkbox" });
  el.checked = !!on;
  return el;
}

function pick(options, value) {
  const el = h("select", {});
  for (const [v, label] of options) {
    const o = h("option", { value: v }, label);
    if (String(value ?? "") === v) o.selected = true;
    el.append(o);
  }
  return el;
}

function lines(list) {
  const el = h("textarea", { rows: "3" });
  el.value = (list || []).join("\n");
  return el;
}

const listOf = (el) => el.value.split(/[\n,]/).map((s) => s.trim()).filter(Boolean);
const numOr = (el) => (el.value.trim() === "" ? null : Number(el.value));

function row(...kids) { return h("div.buttons", {}, ...kids); }

function button(label, onClick, kind = "open") {
  const b = h(`button.${kind}`, { type: "button" }, label);
  b.addEventListener("click", onClick);
  return b;
}

// "Edit as text": the whole file, checked by its program before it's saved.
function asText(kind, name, body, path) {
  const area = h("textarea.file", { rows: "16", spellcheck: "false" });
  area.value = body || "";
  const go = button("Save the file", () => save(`/api/settings/text/${kind}`,
                                                 { text: area.value, name }));
  return h("details.astext", {}, h("summary", {}, "Edit as text"),
           path ? h("div.hint", {}, path) : null, area, row(go));
}

function warnBox(textValue) {
  return textValue ? h("div.warn", {}, textValue) : null;
}

// ---- People ------------------------------------------------------------------------

function dvaraOff() {
  return [h("p.meta", {}, sets.data.dvara_problem ||
    "Dvara is off. Turn it on under Sarathi to give other people your agents.")];
}

function drawPeopleTab() {
  const d = sets.data.dvara;
  if (!d) return dvaraOff();
  const owner = sets.data.sarathi.dvara?.owner;
  const out = [warnBox(d.actors_problem)];
  if (sets.data.strangers.length) {
    out.push(h("div.card", {}, h("div.meta", {}, "Messaged your Telegram bot, but not on the list:"),
      ...sets.data.strangers.map((id) => row(h("span.mono", {}, id),
        button("Add as a new person", () => { sets.editing = { new: true, telegram: [id] };
                                              drawTabs(); })))));
  }
  if (sets.editing && sets.editing.new) out.push(personForm(sets.editing, true));
  else out.push(row(button("Add a person", () => { sets.editing = { new: true }; drawTabs(); })));
  for (const p of d.people) {
    if (sets.editing && sets.editing.id === p.id) { out.push(personForm(p, false)); continue; }
    const agents = p.agents ? p.agents.join(", ") : "every agent";
    const accounts = p.setu === "none" ? "no accounts" : p.setu === "own" ? "their own accounts"
      : `accounts in ${p.setu}${p.setu_manage ? " (may change them)" : ""}`;
    // a role's values count as theirs here (Dvara fills them in), the boxes stay blank
    const eff = (k) => p[k] ?? (p.role_fills || {})[k];
    const bits = [p.role && p.role !== "adult" ? `a ${p.role}` : null, agents, accounts,
                  p.connectors ? `only ${p.connectors.join(", ")}` : null,
                  eff("max_usd_per_day") != null ? `$${eff("max_usd_per_day")} a day` : "no daily limit",
                  eff("hours") ? `answers ${eff("hours")}` : null,
                  p.zone ? `on ${p.zone} time` : null,
                  eff("max_turns_per_day") != null ? `${eff("max_turns_per_day")} messages a day` : null,
                  eff("permissions") === "read_only" ? "only looks, never changes anything" : null,
                  p.approver ? `${p.approver} says yes to changes`
                    : p.role === "child" && owner && p.id !== owner ? `${owner} says yes to changes`
                    : null,
                  p.trusted ? `trusts ${p.trusted.join(", ")}` : null,
                  p.speak === "off" ? "answers not read aloud"
                    : p.speak === "always" ? "every answer read aloud" : null,
                  p.voice ? `read in ${p.voice}` : null,
                  p.telegram.length ? `Telegram ${p.telegram.join(", ")}` : "no Telegram",
                  p.phones ? `phones: ${p.phones.join(", ")}`
                    : p.phone ? "the phone" : null].filter(Boolean);
    out.push(h("article.card", {},
      h("div.card-head", {}, h("h3", {}, p.id + (p.id === owner ? " (you)" : ""))),
      h("div.meta", {}, bits.join(" · ")),
      row(button("Change", () => { sets.editing = p; drawTabs(); }),
              p.id === owner ? null : button("Remove", () => {
                if (confirm(`Remove ${p.id}? They lose their chat and sign-in here. ` +
                            "Their folder and history are kept.")) {
                  save(`/api/settings/person/${encodeURIComponent(p.id)}`, { remove: true });
                }
              }, "no"))));
  }
  out.push(asText("actors", "", d.actors.text, d.actors.path));
  return out;
}

function personForm(p, isNew) {
  const d = sets.data.dvara;
  const ownerSetu = (d.people.find((x) => x.id === sets.data.sarathi.dvara?.owner) || {}).setu;
  const shared = ownerSetu && !["own", "none"].includes(ownerSetu) ? ownerSetu
    : "~/.local/state/setu";
  const name = text(p.id || "", { autocapitalize: "none", placeholder: "priya" });
  // Dvara's role =: a child's or a guest's safe settings in one word. It
  // fills only the boxes left blank, and its values show in them greyed.
  const role = pick([["", "Set everything by hand"], ["adult", "An adult"],
                     ["child", "A child: 7 am to 9 pm, 60 messages and $1 a day, you say yes to changes"],
                     ["guest", "A guest: looks, never changes anything, 30 messages and $0.25 a day"]],
                    p.role || "");
  const rf = p.role_fills || {};
  const theRoles = (k) => rf[k] != null ? `${rf[k]} (the ${p.role}'s)` : null;
  const allAgents = check(!p.agents);
  const agentBoxes = d.agents.map((a) => {
    const c = check(p.agents ? p.agents.includes(a.name) : false);
    c.dataset.agent = a.name;
    return h("label.inline", {}, c, ` ${a.name}`);
  });
  const setu = pick([["none", "None"], ["own", "Their own (they connect them from the chat)"],
                     [shared, "This computer's accounts (yours)"]],
                    p.setu && !["own", "none"].includes(p.setu) ? shared : (p.setu || "none"));
  const manage = check(p.setu_manage);
  // Dvara's connectors =: which of those sign-ins their agents may use,
  // and which /connect signs in to (a child: their school site, not the
  // shops). Setu's names for them; blank is every one an agent asks for.
  const sites = text((p.connectors || []).join(", "), { autocapitalize: "none",
                                                         placeholder: "every one their agents ask for" });
  const rung = pick(Object.entries(RUNGS), p.permissions || "");
  const day = text(p.max_usd_per_day ?? "", { inputmode: "decimal",
                                             placeholder: theRoles("max_usd_per_day") || "no limit" });
  const turn = text(p.max_usd_per_turn ?? "", { inputmode: "decimal", placeholder: "the agent's own" });
  const receipt = pick([["", "Nothing"], ["cost", "What it cost"], ["remaining", "What's left today"]],
                       p.receipt || "");
  const hours = text(p.hours || "", { placeholder: theRoles("hours")
                                                  || "every hour (or 07:00-21:00)" });
  // Dvara's zone =: their clock, for someone who isn't where this computer
  // is. The browser knows every zone's name; Dvara checks the one typed.
  const zone = text(p.zone || "", { autocapitalize: "none", list: "zones",
                                    placeholder: "this computer's" });
  const zones = h("datalist", { id: "zones" }, ...(Intl.supportedValuesOf
    ? Intl.supportedValuesOf("timeZone") : []).map((z) => h("option", { value: z })));
  const turns = text(p.max_turns_per_day ?? "", { inputmode: "numeric",
                                                 placeholder: theRoles("max_turns_per_day") || "no limit" });
  const approver = pick([["", "They do"], ...d.people.filter((x) => x.id !== p.id)
                           .map((x) => [x.id, x.id + (x.id === sets.data.sarathi.dvara?.owner
                                                      ? " (you)" : "")])],
                        p.approver || "");
  // Whose voice (Dvara's voice =): the voices Dvara finds here, and on the
  // Podman road the image's ([dvara] voices); blank is the house's.
  const known = [...new Set([...(d.voices || []).map((v) => v.name),
                             ...(sets.data.sarathi?.dvara?.voices || [])])];
  const ownVoice = pick([["", "The house's (the first voice)"],
                         ...known.map((n) => [n, n]),
                         ...(p.voice && !known.includes(p.voice) ? [[p.voice, `${p.voice} (not here)`]] : [])],
                        p.voice || "");
  // Dvara's speak (spoken.py); blank is its default, when they spoke.
  const speak = pick([["", "When they sent a voice note"], ["always", "Every answer"],
                      ["off", "Never"]], p.speak === "when-spoken" ? "" : (p.speak || ""));
  const phone = check(p.phone);
  // With several phones named (Settings → Sarathi → Your phone), a box
  // for each: whose each is, said here (Dvara's phones = [...]).
  const named = sets.data.sarathi?.phone?.named || [];
  const phoneBoxes = named.map((n) => {
    // phone = true is every phone: each ticked, so a Save keeps them all
    const c = check(p.phone || (p.phones || []).includes(n.name));
    c.dataset.phone = n.name;
    return h("label.inline", {}, c, ` ${n.name} (${n.kind})`);
  });
  // Dvara's trusted =: servers whose answers are their own words (their
  // schedules, their lights), so a change after reading one isn't asked
  // about again. Dvara checks the names; a wildcard is refused there.
  const trusted = text((p.trusted || []).join(", "), { autocapitalize: "none",
                                                       placeholder: "samay, homeassistant-home" });
  const telegram = text((p.telegram || []).join(", "), { inputmode: "numeric",
                                                          placeholder: "8675309" });
  const go = button(isNew ? "Add" : "Save", () => {
    const who = isNew ? name.value.trim() : p.id;
    if (!who) return said("Give them a name (letters and numbers).", true);
    const agents = allAgents.checked ? null
      : agentBoxes.map((l) => l.querySelector("input")).filter((c) => c.checked)
          .map((c) => c.dataset.agent);
    save(`/api/settings/person/${encodeURIComponent(who)}`, {
      role: role.value || null, agents, setu: setu.value, setu_manage: setu.value !== "own" && setu.value !== "none"
        && manage.checked,
      connectors: setu.value === "none" || !listOf(sites).length ? null : listOf(sites),
      permissions: rung.value || null, max_usd_per_day: numOr(day),
      max_usd_per_turn: numOr(turn), receipt: receipt.value || null,
      hours: hours.value.trim() || null, zone: zone.value.trim() || null,
      max_turns_per_day: numOr(turns),
      approver: approver.value || null, speak: speak.value || null,
      voice: ownVoice.value || null, trusted: listOf(trusted),
      phone: named.length ? false : phone.checked,
      phones: named.length ? phoneBoxes.map((l) => l.querySelector("input"))
        .filter((c) => c.checked).map((c) => c.dataset.phone) : null,
      telegram: listOf(telegram) });
  });
  return h("article.card.form", {},
    isNew ? field("Name", name, "The name they sign in with. Letters, numbers, - and _.")
          : h("h3", {}, p.id),
    field("Who they are", role, "A child or a guest fills in the safe settings below for " +
          "you; anything you type in a box wins over it. A child's questions come to you."),
    h("div.field", {}, h("span.label", {}, "Agents they may use"),
      h("label.inline", {}, allAgents, " Every agent"), h("div.checks", {}, ...agentBoxes)),
    field("Accounts their agents use", setu),
    h("label.inline", {}, manage, " They may connect and disconnect those from the chat"),
    field("Sites and accounts they may use", sites, "Comma-separated, by Setu's names: " +
          "gmail, google, amazon, or a server of their own by its name. Their agents use " +
          "only these, and /connect signs them in to only these. Blank: every one their " +
          "agents ask for."),
    field("Asking before changes", rung,
          rf.permissions ? `The ${p.role}'s: ${RUNGS[rf.permissions]}. Pick one to change it.` : null),
    field("Daily allowance (US dollars)", day),
    field("Most per message (US dollars)", turn),
    field("Under each answer", receipt),
    field("Their time zone", zone, "For someone who isn't where this computer is, like " +
          "Europe/London: the time their agents are told, when their schedules run, and " +
          "their hours. Blank: this computer's."), zones,
    field("Hours their agents answer", hours, "On their clock, like 07:00-21:00; " +
          "a schedule of theirs outside them doesn't run. Blank: every hour."),
    field("Messages a day", turns, "What they send that reaches an agent; schedules don't " +
          "count. Blank: no limit."),
    field("Who says yes to changes", approver, "Someone else, and the question goes to them " +
          "(a parent for a child) — a spend too. Pair it with Asked before anything changes."),
    field("Answers read aloud", speak, "A voice note after the words, made on this " +
          "computer; on the home page a ▶ on every answer. Every answer includes what's " +
          "sent unasked, like a morning brief. They can change it with /voice."),
    field("Their voice", ownVoice, "An answer in another language is read in a voice for " +
          "it, when there's one. They can change it with /voice use."),
    field("Sources they trust", trusted, "Servers whose answers are their own words, " +
          "comma-separated: samay (their schedules), homeassistant-home (their lights). " +
          "Exact names only: the part after mcp__ in a tool's name, as Steps show it; a " +
          "near miss matches nothing. After reading one, a change isn't asked about again. Never anything that reads the " +
          "web or someone else's mail. Blank: trust nothing."),
    field("Telegram ids", telegram, "Their numbers, comma-separated. Someone who messages the " +
          "bot and isn't on the list shows above, to add."),
    named.length
      ? h("div.field", {}, h("span.label", {}, "Their phones (each is one person's)"),
          h("div.checks", {}, ...phoneBoxes))
      : h("label.inline", {}, phone, " Their agents may work the phone on this computer"),
    row(go, button("Cancel", () => { sets.editing = null; drawTabs(); }, "linkish")));
}

// ---- Household ----------------------------------------------------------------------

// What everyone's agents know: written by you, offered by anyone in the
// chat (/remember for everyone …), shown whole in every agent's turn.
function drawHouseholdTab() {
  const d = sets.data.dvara;
  if (!d) return dvaraOff();
  const house = d.household || { facts: [], offered: [] };
  const fact = text("", { placeholder: "The bins go out Tuesday night" });
  const out = [h("p.meta", {}, "Things every agent here is told, whoever it's talking to. " +
                 "Anyone can offer one from the chat with /remember for everyone …; " +
                 "it's kept when you say yes. Everyone's own memories stay theirs."),
               h("article.card.form", {}, field("Add one", fact),
                 row(button("Keep for everyone", () => {
                   if (fact.value.trim()) save("/api/settings/household", { add: fact.value.trim() });
                 })))];
  if (house.offered.length) {
    out.push(h("div.card", {}, h("div.meta", {}, "Offered, waiting on you:"),
      ...house.offered.map((f) => row(h("span", {}, `${f.text} — from ${f.by}`),
        button("Keep", () => save("/api/settings/household", { yes: f.id })),
        button("Not this", () => save("/api/settings/household", { no: f.id }), "no")))));
  }
  out.push(house.facts.length
    ? h("div.card", {}, ...house.facts.map((f) => row(h("span", {}, f.text),
        button("Forget", () => save("/api/settings/household", { forget: f.id }), "no"))))
    : h("p.meta", {}, "Nothing kept for everyone yet."));
  return out;
}

// ---- Agents ------------------------------------------------------------------------

function drawAgentsTab() {
  const d = sets.data.dvara;
  if (!d) return dvaraOff();
  const out = [];
  const newName = text("", { autocapitalize: "none", placeholder: "helper" });
  const example = pick(d.examples.map((e) => [e, e]), d.examples[0]);
  if (d.examples.length) {
    out.push(h("div.card", {}, h("h3", {}, "Add an agent"),
      field("Name", newName), field("Start from", example, "One of Dvara's examples, " +
            "copied; change it after."),
      row(button("Add", () => {
        const name = newName.value.trim();
        save(`/api/settings/agent/${encodeURIComponent(name)}`, { from_example: example.value },
             () => offerUse(name));
      }))));
  }
  for (const a of d.agents) {
    if (sets.editing && sets.editing.name === a.name) { out.push(agentForm(a)); continue; }
    const t = a.tables || {};
    const bits = [t.agent?.description, t.model?.model ? `model ${t.model.model}` : "Sarathi's model",
                  t.memory?.via && t.memory.via !== "off" ? "remembers people" : null,
                  (t.connections?.needs || []).length ? `accounts: ${t.connections.needs.join(", ")}` : null,
                  (t.tools?.allow || []).length ? `tools: ${t.tools.allow.join(", ")}` : null]
      .filter(Boolean);
    out.push(h("article.card", {}, h("div.card-head", {}, h("h3", {}, a.name)),
      warnBox(a.problem), h("div.meta", {}, bits.join(" · ")),
      learnedList(a),
      row(button("Change", () => { sets.editing = a; drawTabs(); }),
              button("Remove", () => {
                if (confirm(`Remove ${a.name}? Its folder is moved aside, not deleted.`)) {
                  save(`/api/settings/agent/${encodeURIComponent(a.name)}`, { remove: true });
                }
              }, "no"))));
  }
  return out;
}

function agentForm(a) {
  const t = a.tables || {};
  const desc = text(t.agent?.description || "");
  const provider = pick([["", "Sarathi's"], ...sets.data.sarathi.providers.map((p) => [p, p])],
                        t.model?.provider || "");
  const model = text(t.model?.model || "", { placeholder: "Sarathi's model" });
  const memory = pick([["", "Doesn't remember people"], ["local", "Remembers each person"]],
                      t.memory?.via && t.memory.via !== "off" ? "local" : "");
  const picker = toolPicker(a);
  // How many tools a message is sent: automatic sends, past twenty, only
  // the ones the message points at (a local model's window overflows
  // otherwise); 0 sends every tool, every time.
  const perTurn = t.tools?.per_turn;
  const sent = pick([["", "Automatic: past 20, the ones the message needs"],
                     ["0", "Every tool, every message"],
                     ...(perTurn > 0 ? [[String(perTurn), `${perTurn} per message`]] : [])],
                    perTurn == null ? "" : String(perTurn));
  const needs = lines(t.connections?.needs);
  const budget = text(t.budget?.max_usd_per_turn ?? "", { inputmode: "decimal",
                                                         placeholder: "no limit" });
  const mode = pick([["", "The package's default"], ["read_only", RUNGS.read_only],
                     ["ask", RUNGS.ask], ["yolo", RUNGS.yolo]], t.permissions?.mode || "");
  const prompt = h("textarea", { rows: "8" });
  prompt.value = a.prompt || "";
  const go = button("Save", () => {
    const allow = picker.allow();
    if (allow && !allow.length) {
      return said("Tick at least one tool, or \"Every tool it has\".", true);
    }
    // a package's own list is how a reader agent is kept to reading: taking
    // it away gives it bash and everything else, so it is asked, not done
    const had = t.tools?.allow;
    if (allow === null && Array.isArray(had) && had.length && !confirm(
        `${a.name} is kept to ${had.length} tool name${had.length > 1 ? "s" : ""} ` +
        `(${had.join(", ")}). "Every tool it has" takes that list away, so it can ` +
        "also run commands and change files. Save anyway?")) {
      return;
    }
    save(`/api/settings/agent/${encodeURIComponent(a.name)}`, {
    tables: {
      agent: { description: desc.value.trim() || null },
      model: { provider: provider.value || null, model: model.value.trim() || null },
      memory: { via: memory.value || null },
      tools: { allow, per_turn: sent.value === "" ? null : Number(sent.value) },
      connections: { needs: listOf(needs).length ? listOf(needs) : null },
      budget: { max_usd_per_turn: numOr(budget) },
      permissions: { mode: mode.value || null },
    },
    prompt: prompt.value });
  });
  return h("article.card.form", {}, h("h3", {}, a.name),
    field("What it does", desc),
    field("Provider", provider), field("Model", model, "Empty: the one Sarathi uses."),
    field("Memory", memory),
    picker.el,
    field("Tools sent each message", sent, "Automatic keeps a local model's window from overflowing as accounts are added; nothing to change when you connect one."),
    field("Accounts it needs", needs, "One per line, connector:level, e.g. gmail:read; *:read is every account."),
    field("Most per message (US dollars)", budget),
    field("Asking before changes", mode),
    field("Its instructions (" + a.prompt_file + ")", prompt),
    row(go, button("Cancel", () => { sets.editing = null; drawTabs(); }, "linkish")),
    asText("agent", a.name, a.text, a.path));
}

// Type to filter a long list, the same box as on Yantra's page: only the
// rows holding every typed word stay, any case, and "3 of 51" says rows
// are hidden. Rows are only hidden, never redrawn, so a ticked box that's
// filtered out stays ticked and is saved. Short lists get no box.
const FILTER_MIN = 6;

function filterBox(list, rowSel, what, groupSel) {
  const rows = [...list.querySelectorAll(rowSel)];
  if (rows.length < FILTER_MIN) return null;
  const input = h("input", { type: "search", placeholder: `Type to filter ${what}`,
                             "aria-label": `Filter ${what}`, spellcheck: "false" });
  const count = h("span.count", { "aria-live": "polite" }, String(rows.length));
  input.addEventListener("input", () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const r of rows) {
      const text = (r.textContent + " " + (r.title || "")).toLowerCase();
      const hit = words.every((w) => text.includes(w));
      r.classList.toggle("filtered-out", !hit);
      if (hit) shown++;
    }
    // a group whose every row is hidden goes too, heading and all
    for (const g of groupSel ? list.querySelectorAll(groupSel) : []) {
      g.classList.toggle("filtered-out",
        ![...g.querySelectorAll(rowSel)].some((r) => !r.classList.contains("filtered-out")));
    }
    count.textContent = words.length ? `${shown} of ${rows.length}` : String(rows.length);
  });
  return h("div.list-filter", {}, input, count);
}

// What this agent's people kept as skills (Dvara's promoting.py). A skill
// with one script can become a tool: its script runs once as a test, and
// it's kept, for that person only, if the test passes.
function learnedList(a) {
  const rows = a.learned || [];
  if (!rows.length) return null;
  const list = h("div.learned", {}, h("div.label", {}, "Skills its people kept"),
    ...rows.map((r) => {
      const how = `worked ${r.worked}, failed ${r.failed}` +
        (r.in_a_row ? `, ${r.in_a_row} in a row` : "");
      const can = r.script && !r.tool && !r.stale;
      const make = can ? button(r.suggest ? "Make it a tool (it's earned it)" : "Make it a tool",
        () => {
          if (!confirm(`Make ${r.name} a tool for ${r.person}? Its script runs once now as ` +
                       "a test, and it's kept only if the test passes. This takes up to a " +
                       "few minutes.")) return;
          save(`/api/settings/tool/${encodeURIComponent(a.name)}`,
               { person: r.person, skill: r.name });
        }, r.suggest ? "open" : "linkish") : null;
      const undo = r.tool ? button("Stop using as a tool", () => {
        if (!confirm(`Stop using ${r.tool} as a tool? ${r.name} stays, as written steps ` +
                     "the agent reads, and keeps its record.")) return;
        save(`/api/settings/tool/${encodeURIComponent(a.name)}`,
             { person: r.person, skill: r.name, remove: true });
      }, "linkish") : null;
      return h("div.learned-row", {},
        h("span", {}, h("b", {}, r.name), ` — ${r.person} · ${how}` +
          (r.tool ? ` · a tool: ${r.tool}` : "") + (r.stale ? " · set aside after failing" : "") +
          (!r.script && !r.tool ? " · written steps, no script" : "")),
        make, undo);
    }));
  const box = filterBox(list, ".learned-row", "skills");
  if (box) list.children[0].after(box);
  return list;
}

// The boxes come from Dvara (its toolbox.py): Yantra's own tools, Dvara's,
// and the families Samay and Sparsh bring, each saying whether it asks.
// What no box stands for stays as written, under Advanced.
function toolPicker(a) {
  const rows = sets.data.dvara.toolbox || [];
  const has = a.tools || { every: true, ticked: [], advanced: [], seen: [] };
  const every = check(has.every);
  const boxes = [];
  const groups = new Map();
  for (const r of rows) {
    const c = check(has.every || has.ticked.includes(r.name));
    c.dataset.tool = r.name;
    boxes.push(c);
    const members = (r.members || []).map((m) => m.name.split("__").pop());
    const line = h("label.tool", { title: r.name }, c,
      h("span", {}, r.said, " ",
        h("span.asks", {}, r.asks ? "asks you first" : "runs unasked")),
      members.length ? h("div.hint", {}, members.join(", ")) : null);
    if (!groups.has(r.group)) groups.set(r.group, []);
    groups.get(r.group).push(line);
  }
  const advanced = lines(has.advanced);
  const list = h("div.tools", {}, ...[...groups].map(([g, kids]) =>
    h("div.toolgroup", {}, h("div.label", {}, g), ...kids)));
  const box = filterBox(list, "label.tool", "tools", ".toolgroup");
  if (box) list.prepend(box);
  const sync = () => { list.hidden = every.checked; };
  every.addEventListener("change", sync);
  sync();
  const el = h("div.field", {}, h("span.label", {}, "Tools it may use"),
    h("label.inline", {}, every, " Every tool it has (no list)"), list,
    h("details", {}, h("summary", {}, "Advanced: other names"),
      advanced, h("div.hint", {}, "One per line, for tools no box stands for, e.g. " +
                  "amazon_*. Accounts come with \"Accounts it needs\" below, not here.")),
    h("div.hint", {}, "\"Asks you first\" is a question on the person's chat unless a " +
      "standing answer on the Rules tab says otherwise."));
  return { el, allow: () => every.checked ? null
    : [...boxes.filter((c) => c.checked).map((c) => c.dataset.tool), ...listOf(advanced)] };
}

// ---- Rules -------------------------------------------------------------------------

function drawRulesTab() {
  const d = sets.data.dvara;
  if (!d) return dvaraOff();
  const rows = (d.rules || []).map((r) => ({ ...r }));
  const list = h("div.rules");
  const redraw = () => list.replaceChildren(...rows.map((r, i) => ruleRow(r, i, rows, redraw)));
  redraw();
  return [warnBox(d.policy_problem),
    h("p.meta", {}, "A standing answer for a tool, so nobody is asked each time. The " +
      "strictest matching rule wins. An Allow takes exact values only: a * in it is refused. " +
      "A rule with an Until day stops answering after it, and you're asked again."),
    list,
    row(button("Add a rule", () => { rows.push({ tool: "", args: {}, verdict: "ask" }); redraw(); },
                   "linkish"),
            button("Save the rules", () => save("/api/settings/rules", { rules: rows.map((r) => ({
              tool: r.tool, verdict: r.verdict, reason: r.reason || null,
              until: r.until || null,
              args: Object.keys(r.args || {}).length ? r.args : null })) }))),
    asText("policy", "", d.policy.text || "", d.policy.path)];
}

function ruleRow(r, i, rows, redraw) {
  const tool = text(r.tool, { placeholder: "bash" });
  tool.addEventListener("input", () => { r.tool = tool.value.trim(); });
  const args = text(Object.entries(r.args || {}).map(([k, v]) => `${k} = ${v}`).join("; "),
                    { placeholder: "command = git status" });
  args.addEventListener("input", () => {
    r.args = {};
    for (const part of args.value.split(";")) {
      const [k, ...v] = part.split("=");
      if (k.trim() && v.length) r.args[k.trim()] = v.join("=").trim();
    }
  });
  const verdict = pick([["allow", "Allow"], ["ask", "Ask"], ["deny", "Deny"]], r.verdict);
  verdict.addEventListener("change", () => { r.verdict = verdict.value; });
  const reason = text(r.reason || "", { placeholder: "why (shown when refused)" });
  reason.addEventListener("input", () => { r.reason = reason.value; });
  const until = text(r.until || "", { type: "date" });
  until.addEventListener("input", () => { r.until = until.value; });
  return h("div.rule", {}, field("Tool", tool), field("When", args), field("Answer", verdict),
           field("Why", reason), field("Until", until),
           button("Remove", () => { rows.splice(i, 1); redraw(); }, "linkish"));
}

// ---- Accounts (Setu) ---------------------------------------------------------------

const SETU_WORDS = {
  "client-file": ["Google client file", "The Desktop-app client file you made once in " +
                  "Google Cloud (its path on this computer)."],
  "homeassistant-url": ["Home Assistant address", "e.g. http://homeassistant.local:8123"],
  browser: ["Browser for sites without an API", "Empty: Chrome on this computer."],
  "share-installs": ["Count my installs in the catalog", "on or off"],
  "people-page": ["People's own accounts pages", "on or off: the My accounts link for " +
                  "each person"],
};

function drawAccountsTab() {
  const s = sets.data.setu;
  if (!s.found) return [h("p.meta", {}, "Setu wasn't found on this computer.")];
  const out = [h("p.meta", {}, "Your accounts themselves are on Setu's own page (House, " +
                 "above). These are Setu's settings.")];
  for (const [name, [label, hint]] of Object.entries(SETU_WORDS)) {
    const value = s.settings[name];
    const input = ["share-installs", "people-page"].includes(name)
      ? pick([["", "(not set)"], ["on", "on"], ["off", "off"]], value || "")
      : text(value || "");
    out.push(h("div.card", {}, field(label, input, hint),
      row(button("Save", () => save(`/api/settings/setu/${name}`, { value: input.value })))));
  }
  if (s.sites.length) {
    out.push(h("h3.sub", {}, "Sites you added"));
    for (const site of s.sites) {
      out.push(h("div.card", {}, h("div.card-head", {}, h("h3", {}, site.id)),
        h("div.meta", {}, "Its rules: which pages spend money, how fast to go, its guide."),
        asText("site", site.id, site.text, "")));
    }
  }
  return out;
}

// ---- Sarathi -----------------------------------------------------------------------

function drawSarathiTab() {
  const s = sets.data.sarathi;
  const agents = (sets.data.dvara?.agents || []).map((a) => [a.name, a.name]);
  const people = (sets.data.dvara?.people || []).map((p) => [p.id, p.id]);
  const provider = pick(s.providers.map((p) => [p, p]), s.model.provider);
  const model = text(s.model.model || "", { placeholder: "the provider's default" });
  const base = text(s.model.base_url || "", { placeholder: "the usual address" });
  const ctx = text(s.model.context_window || "", { inputmode: "numeric", placeholder: "8192" });
  const spare = text(s.model.fallback || "", { placeholder: "anthropic:claude-sonnet-5-5" });
  const dayUsd = text(s.usage?.day_usd || "", { inputmode: "decimal", placeholder: "no limit" });
  const dayMin = text(s.usage?.day_minutes || "", { inputmode: "numeric", placeholder: "no line" });
  const samayOn = check(s.samay.on);
  const prahariOn = check(s.prahari ? s.prahari.on : true);
  const vidhiOn = check(s.vidhi ? s.vidhi.on : true);
  const vidhiMarketUrl = text(s.vidhi?.market_url || "",
                              { placeholder: "https://computer.tailnet.ts.net:10000" });
  const vaaniOn = check(s.vaani ? s.vaani.on : false);
  const prahariPublic = text(s.prahari?.public_url || "",
                             { placeholder: "https://beast.tail1234.ts.net:8443" });
  const prahariPeople = text((s.prahari?.people || []).join(", "),
                             { placeholder: "everyone in Dvara's list" });
  const prahariSee = text(s.prahari?.see_model || "", { placeholder: "the model above" });
  const road = pick([["process", "Plain programs"], ["podman", "Containers (Podman)"]], s.run.road);
  const pagesOn = check(s.pages.on);
  const dv = s.dvara || {};
  const dvaraOn = check(!!s.dvara);
  const bot = pick([["", "No Telegram bot"], ...agents], dv.telegram || "");
  const owner = pick(people.length ? people : [[dv.owner || "owner", dv.owner || "owner"]],
                     dv.owner || "owner");
  const house = text(dv.window_host || "", { placeholder: "192.168.1.44" });
  const ntfy = check(dv.ntfy);
  const ntfyAt = text(dv.ntfy_url || "", { placeholder: "http://192.168.1.44:8793" });
  const iphones = check(!!dv.ntfy_upstream);
  const yolo = check(dv.yolo);
  const whisper = text(dv.whisper || "", { placeholder: "http://127.0.0.1:11435" });
  const voices = text((dv.voices || ["en_US-lessac-medium"]).join(", "),
                      { autocapitalize: "none", placeholder: "none: answers stay words" });
  const lanName = text(s.house?.name || "", { placeholder: "beast.local" });
  const lanAt = text(s.house?.address || "", { placeholder: "what the name finds" });
  const phoneOn = check(!!s.phone);
  const phoneAt = text(s.phone?.address || "", { placeholder: "192.168.1.23:41234" });
  const wdaAt = text(s.phone?.wda || "", { placeholder: "http://127.0.0.1:8100" });
  const awake = pick([["", "Kept on while working"], ...s.awake.map((a) => [a, a])],
                     s.phone?.awake || "");
  const ports = {
    yantra: text(s.yantra.port), samay: text(s.samay.port),
    prahari: text(s.prahari ? s.prahari.port : 8782),
    prahariInlet: text(s.prahari?.inlet_port || "", { placeholder: "none" }),
    vidhi: text(s.vidhi ? s.vidhi.port : 8786),
    vidhiMarket: text(s.vidhi?.market_port || "", { placeholder: "none" }),
    vaani: text(s.vaani ? s.vaani.port : 8799),
    vaaniPage: text(s.vaani ? s.vaani.page_port : 8797),
    home: text(s.pages.sarathi_port),
    setu: text(s.pages.setu_port), dvaraPage: text(s.pages.dvara_port),
    sparsh: text(s.pages.sparsh_port || 8794),
    dvara: text(dv.port || 8770), ntfy: text(dv.ntfy_port || 8793),
  };
  const go = button("Save", () => save("/api/settings/sarathi", {
    model: { provider: provider.value, model: model.value.trim(), base_url: base.value.trim(),
             context_window: ctx.value.trim() || null, fallback: spare.value.trim() },
    usage: { day_usd: dayUsd.value.trim() || 0, day_minutes: dayMin.value.trim() || 0 },
    yantra: { port: ports.yantra.value },
    samay: { on: samayOn.checked, port: ports.samay.value },
    prahari: { on: prahariOn.checked, port: ports.prahari.value,
               inlet_port: ports.prahariInlet.value.trim() || 0,
               public_url: prahariPublic.value.trim(), people: prahariPeople.value,
               see_model: prahariSee.value.trim() },
    vidhi: { on: vidhiOn.checked, port: ports.vidhi.value,
             market_port: ports.vidhiMarket.value.trim() || 0,
             market_url: vidhiMarketUrl.value.trim() },
    vaani: { on: vaaniOn.checked, port: ports.vaani.value, page_port: ports.vaaniPage.value },
    run: { road: road.value },
    pages: { on: pagesOn.checked, sarathi_port: ports.home.value, setu_port: ports.setu.value,
             dvara_port: ports.dvaraPage.value, sparsh_port: ports.sparsh.value },
    dvara: dvaraOn.checked ? { on: true, telegram: bot.value, owner: owner.value,
                               window_host: house.value.trim(), ntfy: ntfy.checked,
                               ntfy_url: ntfyAt.value.trim(),
                               ntfy_upstream: iphones.checked
                                 ? (dv.ntfy_upstream || "https://ntfy.sh") : "",
                               voices: voices.value, whisper: whisper.value.trim(),
                               yolo: yolo.checked,
                               port: ports.dvara.value, ntfy_port: ports.ntfy.value }
                           : { on: false },
    phone: phoneOn.checked ? { on: true, address: phoneAt.value.trim(),
                               wda: wdaAt.value.trim(), awake: awake.value }
                           : { on: false },
    house: { name: lanName.value.trim(), address: lanAt.value.trim() },
  }));
  return [
    h("div.card.form", {}, h("h3", {}, "Which model answers"),
      field("Provider", provider, "ollama: a model on this computer. anthropic, openai: a cloud " +
            "key, under Keys."),
      field("Model", model), field("Address", base),
      field("Tokens your model holds", ctx, "A 64k Ollama model: 64000."),
      field("When it doesn't answer", spare, "Models to try instead, in order, like " +
            "anthropic:claude-sonnet-5-5 or ollama:gemma4:12b@http://other-box:11434/v1. " +
            "The answer says which one did. A cloud one needs its key under Keys. Empty: " +
            "say the model is down and do nothing."),
      field("Most a day for billed models (US dollars)", dayUsd, "Every program " +
            "together. Once it's reached, a billed model isn't asked until midnight: a " +
            "local model standing by answers, or the answer says why. Empty: no limit. " +
            "Needs Apply."),
      field("Minutes of answering a day", dayMin, "Local models too. Nothing is " +
            "stopped: Check says when a day went past it. Empty: no line.")),
    h("div.card.form", {}, h("h3", {}, "Dvara: your agents for other people, and your phone"),
      h("label.inline", {}, dvaraOn, " On"),
      field("A Telegram bot answers as", bot, "The bot's token goes under Keys."),
      field("You, in the people list", owner),
      field("This computer's address at home", house, "Phones at home reach the home page, " +
            "Setu's page and ntfy here. Your home network's address, or Tailscale's."),
      h("label.inline", {}, ntfy, " Notices on phones, through ntfy in the house"),
      field("The address your phones subscribe with", ntfyAt, "As in the ntfy app (an " +
            "iPhone's Default Server). Empty: this computer's name at home, with ntfy's port."),
      h("label.inline", {}, iphones, " Wake iPhones through ntfy.sh"),
      h("p.meta", {}, "An iPhone shows nothing from ntfy here until the app is opened: iOS " +
        "wakes an app only through Apple, which only ntfy.sh can ask. On, ntfy.sh is told " +
        "a notice came (its number and a scrambled topic, never the words), and the " +
        "iPhone fetches the words from this house. Needs Apply."),
      h("label.inline", {}, yolo, " Let \"Never asked\" work"),
      h("p.meta", {}, "Off, Dvara asks you before every change, whatever a person's " +
        "\"Asking before changes\" or an agent says. On, someone set to Never asked " +
        "isn't asked; someone not set is asked. A spend, and a change after reading " +
        "something you didn't write, are asked about either way. Needs Apply."),
      field("Voices for answers read aloud", voices, "Names from " +
            "huggingface.co/rhasspy/piper-voices, with commas: en_US-lessac-medium, " +
            "hi_IN-pratham-medium, es_MX-claude-high. An answer is read in a voice for " +
            "its language. " +
            "Containers: `sarathi image` after a change; plain programs: " +
            "`sarathi dvara --voices …` fetches them."),
      field("Whisper, for voice notes", whisper, "A Whisper here that writes speech down " +
            "(faster-whisper-server's address): Telegram voice notes and the 🎤 are heard " +
            "there first. Empty: a local Ollama model that can hear.")),
    h("div.card.form", {}, h("h3", {}, "Every page on your home network"),
      field("This computer's name at home", lanName, "Every page opens from your other " +
            "devices too, and every link says this name: <hostname>.local, or your " +
            "router's name for this computer. Empty: this computer alone."),
      field("Its address", lanAt, "Where they are published. Empty: what the name finds."),
      h("p.meta", {}, "Yantra's page then wants its token; the Yantra card here carries it.")),
    h("div.card.form", {}, h("h3", {}, "The rest"),
      h("label.inline", {}, samayOn, " Samay: things done later, on a schedule"),
      h("label.inline", {}, prahariOn, " Prahari: tells you when something happens"),
      field("Prahari's watches are for", prahariPeople, "Names from Dvara's people list, " +
            "with commas. Empty: everyone; each person's watch looks with their own accounts."),
      field("Model that looks at camera pictures", prahariSee, "For a watch on a camera " +
            "(\"is there a package at the door?\"). One that can see, like gemma4:12b; " +
            "empty: the model above."),
      field("Prahari's inlet from outside", prahariPublic, "Its Tailscale Funnel address " +
            "(Prahari's deploy/public-inlet-tailscale.sh prints it), for a webhook or " +
            "Gmail's push. Needs the inlet's own port, under Ports."),
      h("label.inline", {}, vidhiOn, " Vidhi: routines you draw once (a morning brief), " +
        "started by a schedule, a watch, a button or a chat"),
      field("Vidhi's marketplace", vidhiMarketUrl, "Where routines and readings are " +
            "fetched from (its address). Running your own: its port under Ports, then " +
            "Vidhi's deploy/public-market-tailscale.sh prints the address to put here."),
      h("label.inline", {}, vaaniOn, " Vaani: a voice puck you talk to (its pucks: " +
        "`vaani init`; it answers through Dvara)"),
      h("label.inline", {}, pagesOn, " The pages (Setu's, Dvara's, this one)"),
      field("How it runs", road)),
    s.prahari?.on ? floorsCard() : null,
    phoneCard(phoneOn, phoneAt, wdaAt, awake, s.run.road, s.phone?.named || []),
    h("details.card", {}, h("summary", {}, "Ports"),
      field("Yantra", ports.yantra), field("Samay", ports.samay),
      field("Prahari (its page and its inlet)", ports.prahari),
      field("Prahari's inlet alone (the public road)", ports.prahariInlet),
      field("Vidhi's page", ports.vidhi),
      field("Vidhi's marketplace alone (the public road)", ports.vidhiMarket),
      field("This home page", ports.home), field("Setu's page", ports.setu),
      field("Dvara's page", ports.dvaraPage), field("Sparsh's page", ports.sparsh),
      field("Dvara", ports.dvara),
      field("ntfy", ports.ntfy),
      field("Vaani (where a puck fetches the answer; open it to your network)", ports.vaani),
      field("Vaani's page", ports.vaaniPage)),
    h("p.meta", {}, "Memory is switched on the Memory card above."),
    row(go),
    asText("sarathi", "", s.text, "~/.config/sarathi/sarathi.toml"),
  ];
}

// Prahari's site floors: how often one site may be called, for the whole
// house (Prahari's floors.py, the same as `prahari floor`). Asked of the
// running Prahari after the card is drawn; Prahari checks every change and
// slows what already calls faster, saying which.
function floorsCard() {
  const list = h("div", { "aria-live": "polite" }, h("p.meta", {}, "Asking Prahari…"));
  const site = text("", { autocapitalize: "none", placeholder: "api.open-meteo.com" });
  const every = text("", { autocapitalize: "none", placeholder: "15m" });
  const why = text("", { placeholder: "its free tier asks this" });
  const add = button("Add", () => save("/api/settings/floor", {
    site: site.value.trim(), every: every.value.trim(), why: why.value.trim() }));
  api("/api/settings/floors").then((data) => {
    const floors = data.floors || [];
    list.replaceChildren(...(floors.length ? floors.map((f) => h("div.row",
      { style: "gap: .75rem; align-items: center" },
      h("span", {}, h("b", {}, f.site), ` — once every ${f.every} at most`,
        f.why ? ` (${f.why})` : ""),
      button("Remove", () => save("/api/settings/floor", { remove: f.site }))))
      : [h("p.meta", {}, "None yet: every site is called at most once every five minutes.")]));
  }).catch((err) => list.replaceChildren(h("p.meta", {}, `Couldn't ask Prahari: ${err.message}`)));
  return h("div.card.form", {}, h("h3", {}, "Prahari: how often a site may be called"),
    h("p.meta", {}, "For the whole house. A watch or a reading asking more often is refused; " +
      "one already asking more often is slowed to it, and you're told which."),
    list,
    field("Site", site, "A web address's host (its subdomains too), or a tool's name " +
          "(mcp__homeassistant-home__get_state)."),
    field("At most once every", every, "15m, 1h, 6h…"),
    field("Why (optional)", why), row(add));
}

// The phone: its settings (saved with the rest), and the steps that reach it
// from this computer, where its USB cable is. Each step is Sparsh's own,
// run here; the address that answered is saved (editing.py, phone_step).
function phoneCard(phoneOn, phoneAt, wdaAt, awake, road, named) {
  const step = (label, body) => button(label, () => save("/api/settings/phone", body()));
  if (named.length) return namedPhonesCard(phoneOn, named, step);
  const now = h("p.phone-now", { "aria-live": "polite" });
  const fromCable = step("Turn on Wi-Fi from the cable", () => ({ do: "tcpip" }));
  const connect = step("Connect", () => ({ do: "connect", address: phoneAt.value.trim() }));
  const pairAt = text("", { placeholder: "192.168.1.23:37000" });
  const code = text("", { inputmode: "numeric", placeholder: "123456" });
  const pair = step("Pair", () => ({ do: "pair", address: pairAt.value.trim(),
                                     code: code.value.trim() }));
  return h("div.card.form", {}, h("h3", {}, "Your phone"),
    h("label.inline", {}, phoneOn, " Your phone, through Sparsh"),
    field("The phone's Wi-Fi address", phoneAt,
          road === "podman" ? "The containers reach the phone only over Wi-Fi."
                            : "Empty: a phone on a USB cable."),
    field("Its screen while an agent works it", awake),
    h("p.meta", {}, "Plug the phone into this computer with USB debugging on, then turn on " +
      "Wi-Fi: it finds the phone's address and saves it. Do it again whenever the phone " +
      "restarts: a phone stops listening over Wi-Fi when it's switched off, and its " +
      "address can change. Any Android works this way."),
    now, row(fromCable, connect),
    h("details", {}, h("summary", {}, "No cable? Android 11 and newer: pair once"),
      h("p.meta", {}, "On the phone: Developer options → Wireless debugging → Pair device " +
        "with pairing code. Type the address and six digits it shows, then Pair. Then put " +
        "the address on the Wireless debugging page itself above, and Connect."),
      field("Pairing address", pairAt), field("Pairing code", code), row(pair)),
    iphoneSteps(wdaAt, step), addPhone(step, true), phonesNow({ one: now }));
}

// Connected or not, as each phone is NOW: asked of Sparsh after the card is
// drawn (an iPhone's answer can take seconds), and again on Check again.
// Returns the button; fills ``where`` (``one``: the single phone's line;
// ``rows``: name -> its span) when the answer comes.
function phonesNow(where) {
  const say = (el, p) => {
    el.className = "phone-now " + (p.connected ? "up" : "down");
    el.textContent = p.connected ? `connected now${p.model ? ` (${p.model})` : ""}`
                                 : `not connected: ${p.why}`;
  };
  const ask = () => {
    const all = [where.one, ...Object.values(where.rows || {})].filter(Boolean);
    all.forEach((el) => { el.className = "phone-now"; el.textContent = "checking…"; });
    api("/api/settings/phones-now").then((data) => {
      if (where.one && data.one) say(where.one, data.one);
      (data.phones || []).forEach((p) => { const el = (where.rows || {})[p.name];
                                            if (el) say(el, p); });
    }).catch((err) => all.forEach((el) => {
      el.className = "phone-now down"; el.textContent = `couldn't ask: ${err.message}`; }));
  };
  ask();
  return row(button("Check again", ask));
}

// Several phones, each by a name ([phone.NAME]): the list, each one's Remove,
// and Add -- the same steps as one phone, with a name. Whose each is, People
// says (editing.py, _named_step).
// Spare: a phone nobody carries, where a watch may read a page unasked when
// this computer's browser is turned away (Sparsh's open_url). A chat asks.
function namedPhonesCard(phoneOn, named, step) {
  const nowOf = {};
  const rows = named.map((n) => {
    const now = nowOf[n.name] = h("span.phone-now", { "aria-live": "polite" });
    const spare = check(n.spare);
    spare.addEventListener("change", () =>
      save("/api/settings/phone", { do: "spare", name: n.name, on: spare.checked }));
    return h("div.row", { style: "gap: .75rem; align-items: center" },
      h("span", {}, h("b", {}, n.name), ` — ${n.kind} at `, h("code", {}, n.where),
        n.awake ? ` · awake ${n.awake}` : "", " · ", now),
      h("label.inline", { title: "Nobody carries it: a watch may open a page on it " +
        "without asking, when this computer's browser is turned away" }, spare, " Spare"),
      step("Remove", () => ({ do: "remove", name: n.name })));
  });
  return h("div.card.form", {}, h("h3", {}, "Your phones"),
    h("label.inline", {}, phoneOn, " Your phones, through Sparsh"),
    ...rows, phonesNow({ rows: nowOf }),
    h("p.meta", {}, "Spare: a phone nobody carries. When this computer's browser is " +
      "turned away from a page, a watch may read it on a spare phone without asking you; " +
      "in a chat you're always asked first."),
    addPhone(step, false));
}

function addPhone(step, first) {
  const name = text("", { autocapitalize: "none", placeholder: "nexus" });
  const at = text("", { placeholder: "192.168.1.23:5555" });
  const wda = text("", { placeholder: "http://127.0.0.1:8100" });
  const named = (body) => () => ({ ...body(), name: name.value.trim() });
  return h("details", first ? {} : { open: true },
    h("summary", {}, first ? "Several phones? Name each" : "Add a phone"),
    h("p.meta", {}, "A name is your word for it: lower case, digits and dashes. Then, in " +
      "People, tick whose it is: each phone is one person's, and their agents reach their " +
      "phones only."),
    field("Its name", name),
    row(step("The phone on the cable", named(() => ({ do: "cable" }))),
        step("Wi-Fi, from the cable", named(() => ({ do: "tcpip" })))),
    field("Or its Wi-Fi address", at), row(step("Connect", named(() => ({
      do: "connect", address: at.value.trim() })))),
    field("Or an iPhone's WebDriverAgent", wda), row(step("Use the iPhone", named(() => ({
      do: "iphone", wda: wda.value.trim() })))));
}

// An iPhone too: WebDriverAgent's address, checked by Sparsh before it's
// saved, beside any Android. The one plugged in is the one used.
function iphoneSteps(wdaAt, step) {
  const useIt = step("Use the iPhone", () => ({ do: "iphone", wda: wdaAt.value.trim() }));
  return h("details", {}, h("summary", {}, "An iPhone"),
    h("p.meta", {}, "Plug the iPhone into this computer and unlock it, then Use the " +
      "iPhone: Sparsh starts WebDriverAgent on it (a minute; longer the first time after " +
      "an iOS update), checks it answers, and it's saved beside any Android: whichever " +
      "phone is plugged in is the one used, so swapping them needs nothing here. Apply " +
      "hands it to Yantra and Dvara. Unplugged, restarted or updated, press it again: it " +
      "comes back by itself when plugged in while it runs. WebDriverAgent is built on a " +
      "Mac once a week (Sparsh's SETUP.md, Part C). Keep the iPhone unlocked while an " +
      "agent works it."),
    field("WebDriverAgent's address", wdaAt, "Empty: http://127.0.0.1:8100."),
    row(useIt));
}

// ---- Keys --------------------------------------------------------------------------

const KEY_WORDS = {
  ANTHROPIC_API_KEY: "Anthropic (Claude) key", OPENAI_API_KEY: "OpenAI key",
  TELEGRAM_TOKEN: "Telegram bot's token (from @BotFather)",
};

// ---- Check: `sarathi doctor`, asked from here ------------------------------------

const CHECK_WORDS = { red: "Needs fixing", amber: "Worth a look", green: "Fine" };

function drawCheckTab() {
  const out = h("div.doctor", { "aria-live": "polite" });
  const go = button("Check everything", () => runCheck(go, out));
  const at = h("input", { type: "time", value: "07:30",
                          "aria-label": "Time of the morning check" });
  const morning = houseRun("doctor", "Check every morning at", "Checked by Samay",
                           "/api/doctor/morning", at);
  const intro = h("p.meta", {}, "Asks every program how it's doing: what's running, " +
    "the image, the firewall, your accounts and when a Google sign-in ends, phones, " +
    "the model, last day's schedules, disk. Nothing changes until you press a fix. " +
    "It takes a few seconds. Every morning: Samay asks the same at the time beside " +
    "the button (07:30 unless you change it) and tells you only what's new. To move " +
    "it, change the time and press the button again.");
  if (sets.checked) drawCheck(out, sets.checked);
  return [intro, row(go, ...morning.slice(0, 1), at, ...morning.slice(1)), out,
          usageCard(), versionCard(), backupsCard()];
}

// ---- Version: `sarathi version`, which commit of each project runs -----------------

// The footer's one line, owner only; pressing it opens the card below.
async function drawVersionLine() {
  const line = document.getElementById("version");
  try {
    line.textContent = (await api("/api/version")).said;
    line.hidden = false;
  } catch (_) { line.hidden = true; return; }
  if (line.dataset.wired) return;
  line.dataset.wired = "1";
  line.addEventListener("click", () => {
    sets.tab = "check";
    location.hash = "#settings";
    if (sets.data) drawTabs();
  });
}

function versionCard() {
  const body = h("div", { "aria-live": "polite" }, h("p.meta", {}, "…"));
  showVersion(body);
  return h("div.card.form", {}, h("h3", {}, "Version"),
    h("p.meta", {}, "A version is the day of a project's last commit and that day's " +
      "count: 2026.10.25.3 is the third commit of 25 October. On containers, what the " +
      "image was built from, against each checkout now: newer commits are in the next " +
      "rebuild. On plain programs, each running program on the commit it started " +
      "with, against its checkout now: a restart takes in the newer ones. The same as ",
      h("code", {}, "sarathi version"), " in a terminal."),
    body);
}

// What the newer commits are, by name: what the next rebuild or restart
// takes in. Folded, so a long list doesn't push the buttons off the screen.
function newerList(p) {
  const day = (unix) => new Date(unix * 1000).toLocaleString([], {
    weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const more = p.newer - p.changes.length;
  return h("details.version-changes", {},
    h("summary", {}, `What's in the ${p.newer} newer`),
    h("ul", {}, ...p.changes.map((c) => h("li", {}, h("code.meta", {}, c.commit), " ",
      h("span.meta", {}, day(c.date)), " ", c.subject)),
      more > 0 ? h("li.meta", {}, `and ${more} older: git log in the checkout`) : null));
}

async function showVersion(body) {
  let got;
  try { got = await api("/api/version"); }
  catch (err) { body.replaceChildren(h("p.warn", {}, err.message)); return; }
  const podmanRoad = got.road === "podman";
  const notes = [];
  if (got.image && got.image.exists && !got.image.stamped) {
    notes.push(h("p.meta", {}, "This image was built before images said their " +
                 "commits: rebuild once to see them."));
  }
  if (got.image && got.image.behind && got.image.behind.length) {
    notes.push(h("p.warn", {}, `Still on an older image: ${got.image.behind.join(", ")}.`));
  }
  const rows = got.projects.map((p) => {
    const run = p.running;
    if (!run) {
      const unsaid = got.image && got.image.exists && !got.image.stamped && p.now;
      return h("div.version-row", {}, h("strong", {}, p.name),
        h("span.version-note", {}, unsaid ? `the image doesn't say; the checkout is on ${p.now.commit} now`
          : podmanRoad ? "not in the image" : "no checkout here"));
    }
    const extra = [];
    if (run.left_out) {
      extra.push(podmanRoad && !p.here ? `${run.left_out} uncommitted change(s) left out`
                            : `+${run.left_out} uncommitted change(s)`);
    }
    if (p.newer && p.started) {
      extra.push(`running since ${new Date(p.started).toLocaleString([], {
        weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit",
      })}, ${p.newer} newer in the checkout`);
    } else if (p.newer) extra.push(`${p.newer} newer in the checkout`);
    if (p.here) extra.push("this page, run from its checkout");
    return h("div.version-row", {}, h("strong", {}, p.name),
      h("code.version-number", {}, run.version || "?"), h("code.meta", {}, run.commit),
      h("span.version-subject", {}, run.subject),
      extra.length ? h("span.version-note", {}, extra.join(" · ")) : null,
      p.changes && p.changes.length ? newerList(p) : null);
  });
  const acts = [];
  if (podmanRoad && (got.projects.some((p) => p.newer) || (got.image && !got.image.exists)
                     || (got.image && got.image.exists && !got.image.stamped))) {
    const re = button("Rebuild and restart (minutes)", async () => {
      re.disabled = true;
      try { said((await api("/api/settings/image", {})).said); }
      catch (err) { said(err.message, true); re.disabled = false; }
    });
    acts.push(re);
  }
  if (got.image && got.image.behind && got.image.behind.length) {
    const up = button("Restart them on the newest image", async () => {
      up.disabled = true;
      try { said((await api("/api/settings/apply", {})).said); }
      catch (err) { said(err.message, true); up.disabled = false; }
    }, "quiet");
    acts.push(up);
  }
  // replaceChildren, unlike h(), would print a null as the word "null"
  body.replaceChildren(h("p.doctor-head", {}, got.said), ...notes,
    h("div.versions", {}, ...rows), ...(acts.length ? [row(...acts)] : []));
}

// ---- A run of the house's own that Samay keeps (the morning check, the night's
// backup): the button says when it's on already, and its answer is said beside
// it -- the Settings line at the foot of the page is off screen from here. With
// a time box (the morning check), the time is sent, and pressing again with
// another time moves it.

function houseRun(runner, label, onWords, path, at = null) {
  const b = button(label, async () => {
    b.disabled = true;
    try {
      note.textContent = (await api(path, at ? { at: at.value } : {})).said;
      note.classList.remove("warn");
    } catch (err) { note.textContent = err.message; note.classList.add("warn"); }
    b.disabled = false;
    showHouseRun(runner, b, onWords, at);
  }, "quiet");
  const note = h("span.meta", { role: "status" });
  showHouseRun(runner, b, onWords, at);
  return [b, note];
}

async function showHouseRun(runner, b, onWords, at = null) {
  let got;
  try { got = await api("/api/schedules/house"); } catch { return; }
  const run = got[runner];
  if (run && run.state === "active") {
    if (at && run.at) {
      at.value = run.at;
      b.textContent = `✓ ${onWords}, every day at`;
      b.title = `Samay's schedule ${run.id}: change the time and press to move it`;
    } else {
      b.textContent = `✓ ${onWords}, ${run.when}`;
      b.title = `Samay's schedule ${run.id}: stop or change it on Samay's page`;
    }
  }
}

// ---- Model use today: `sarathi usage`, from here ------------------------------------

function usageCard() {
  const out = h("div", { "aria-live": "polite" }, h("p.meta", {}, "…"));
  showUsage(out);
  return h("div.card.form", {}, h("h3", {}, "Model use today"),
    h("p.meta", {}, "Every program's turns since midnight: which model, local or " +
      "billed, minutes of answering, dollars where there's a price. Words never are. " +
      "The most a day: Settings → Sarathi → Which model answers."),
    out, row(button("Look again", () => showUsage(out), "linkish")));
}

const money = (usd) => (usd ? `$${usd < 0.01 ? usd.toFixed(4) : usd.toFixed(2)}` : "");

async function showUsage(out) {
  try {
    const u = await api("/api/usage");
    const a = u.against, t = u.total;
    const head = [`${t.turns} turns, ${Math.round(t.seconds / 60)} minutes of answering`];
    if (a.day_usd) head.push(`${money(a.billed_usd) || "$0.00"} billed of $${a.day_usd.toFixed(2)} a day`);
    else if (t.usd) head.push(`${money(t.usd)} billed`);
    else head.push("nothing billed");
    if (a.day_minutes) head.push(`the line is ${a.day_minutes} minutes`);
    const warn = a.usd_reached ? "The billed models reached today's most: billed turns " +
      "wait for midnight." : a.usd_near ? "Close to today's most for billed models." :
      a.minutes_passed ? "Past today's minutes of answering." : "";
    const rows = Object.entries(u.programs).sort((x, y) => y[1].turns - x[1].turns)
      .map(([name, b]) => h("li", {}, h("strong", {}, name), ` ${b.turns} turns, ` +
        (b.local === b.turns ? "local" : b.local ? `${b.local} local` : "billed") +
        `, ${(b.seconds / 60).toFixed(1)} min` +
        (b.usd ? `, ${money(b.usd)}` : "") + (b.unpriced ? ` (+${b.unpriced} with no price)` : "") +
        ` · ${Object.keys(b.models).join(", ")}`));
    for (const m of u.memory) {
      rows.push(h("li", {}, h("strong", {}, "smritikosh"),
        ` ${m.calls} calls filing memories · ${m.model}` + (m.usd ? `, ${money(m.usd)}` : "")));
    }
    out.replaceChildren(h("p", {}, head.join(" · ") + "."),
      ...(warn ? [h("p.meta", {}, warn)] : []),
      rows.length ? h("ul", {}, ...rows)
        : h("p.meta", {}, "No turns yet today. Programs write theirs as each one ends."),
      ...(u.memory_why ? [h("p.meta", {}, `Smritikosh: ${u.memory_why}`)] : []));
  } catch (err) { out.replaceChildren(h("p.meta", {}, err.message)); }
}

// ---- Backups: `sarathi backup`, from here -------------------------------------------

function backupsCard() {
  const state = h("p.meta", {}, "…");
  const now = button("Back up now", async () => {
    now.disabled = true;
    state.textContent = "Backing up: a minute or more, most of it the browser profiles…";
    try {
      const made = await api("/api/backup", {});
      said(made.problems.length ? `Made, but not in it: ${made.problems.join("; ")}`
        : `Made: ${made.file} (${sizeOf(made.bytes)}, ${made.seconds}s)`, !made.ok);
    } catch (err) { said(err.message, true); }
    finally { now.disabled = false; showBackups(state); }
  });
  const nightly = houseRun("backup", "Back up every night", "Backed up by Samay",
                           "/api/backup/nightly");
  showBackups(state);
  return h("div.card.form", {}, h("h3", {}, "Backups"),
    h("p.meta", {}, "One locked file of everything here: your accounts and sign-ins, " +
      "everyone's conversations, schedules, watches, phone rules, learned skills, " +
      "memories and every setting. Only your backup passphrase opens it; ",
      h("code", {}, "sarathi restore FILE"), " puts it all back, here or on a new " +
      "computer. Where it goes and how many are kept: Settings → Sarathi, [backup]."),
    state, row(now, ...nightly));
}

async function showBackups(state) {
  try {
    const b = await api("/api/backup");
    if (!b.key) {
      state.replaceChildren("No passphrase yet: run ", h("code", {}, "sarathi backup"),
        " once in a terminal on this computer to choose it. After that, these buttons " +
        "and Samay need no passphrase to make one.");
      return;
    }
    state.textContent = b.newest
      ? `Newest: ${b.newest.name}, ${sizeOf(b.newest.bytes)}, ${b.newest.made}. ` +
        `${b.count} in ${b.folder}` + (b.keep ? `, the newest ${b.keep} kept.` : ".")
      : `None yet. They go in ${b.folder}.`;
  } catch (err) { state.textContent = err.message; }
}

function sizeOf(n) {
  for (const unit of ["bytes", "KB", "MB", "GB"]) {
    if (n < 1024 || unit === "GB") return unit === "bytes" ? `${n} bytes` : `${n.toFixed(1)} ${unit}`;
    n /= 1024;
  }
}

async function runCheck(go, out) {
  go.disabled = true;
  out.replaceChildren(h("p.meta", {}, "Checking…"));
  try {
    sets.checked = await api("/api/doctor");
    drawCheck(out, sets.checked);
  } catch (err) {
    out.replaceChildren(h("p.warn", {}, `The check didn't finish: ${err.message}`));
  } finally {
    go.disabled = false;
  }
}

// A line's fix, done by a button the page already has elsewhere.
async function doFix(act, btn) {
  btn.disabled = true;
  try {
    if (act.do === "tidy") {
      const list = h("div.tidy");
      drawTidy(list, await api("/api/tidy"));
      btn.replaceWith(list);
      return;
    }
    if (act.do === "page") {
      const pieces = (await api("/api/pieces")).pieces || [];
      const page = pieces.find((p) => p.name === act.page);
      if (!page || !page.up) throw new Error(`${act.page}'s page isn't running`);
      window.open(page.open, "_blank", "noopener");
      said("");
      return;
    }
    const got = act.do === "up" ? await api("/api/settings/apply", {})
      : act.do === "image" ? await api("/api/settings/image", {})
      : act.do === "phone" ? await api("/api/settings/phone",
                                       { do: "tcpip", name: act.name })
      : act.do === "window" ? await api("/api/settings/sarathi",
                                        { model: { context_window: String(act.value) } })
      : null;
    if (got === null) throw new Error(`no button for ${act.do}`);
    if (act.do === "window") {
      said((await api("/api/settings/apply", {})).said);
    } else {
      said(got.said || "Done.");
    }
  } catch (err) {
    said(err.message, true);
  } finally {
    btn.disabled = false;
  }
}

// What looks finished with: nothing ticked, so nothing goes by a slip.
function drawTidy(out, got) {
  const rows = got.stale.map((s) => {
    const tick = h("input", { type: "checkbox" });
    return { key: s.key, tick, el: h("label.tidy-row", {}, tick,
      h("span", {}, h("strong", {}, s.name), h("span.meta", {}, ` ${s.what}: ${s.why}`))) };
  });
  const act = (what) => async () => {
    const keys = rows.filter((r) => r.tick.checked).map((r) => r.key);
    if (!keys.length) return said("Tick at least one first.", true);
    try {
      const after = await api("/api/tidy", { [what]: keys });
      said(after.said);
      drawTidy(out, after);
    } catch (err) {
      said(err.message, true);
    }
  };
  out.replaceChildren(
    ...(rows.length ? rows.map((r) => r.el) : [h("p.meta", {}, "Nothing left to tidy.")]),
    ...got.unread.map((u) => h("p.warn", {}, `Couldn't look: ${u}`)),
    ...(rows.length ? [row(
      button("Tick all", () => rows.forEach((r) => { r.tick.checked = true; })),
      button("Remove ticked", act("remove")),
      button("Keep ticked", act("keep")))] : []));
}

function drawCheck(out, got) {
  const head = h("p.doctor-head", {},
    `${got.red} to fix, ${got.amber} worth a look, ${got.green} fine`);
  out.replaceChildren(head, ...got.lines.map((line) => {
    let fixBtn = null;
    if (line.act) {
      fixBtn = h("button.open.doctor-act", { type: "button" }, line.act.label);
      fixBtn.addEventListener("click", () => doFix(line.act, fixBtn));
    }
    return h(`div.doctor-line.${line.level}`, {},
      h("span.doctor-mark", {}, CHECK_WORDS[line.level]),
      h("div", {}, h("strong", {}, line.about), " ", line.said,
        line.fix ? h("code.doctor-fix", {}, line.fix) : null, fixBtn));
  }));
}

function drawKeysTab() {
  const keys = sets.data.sarathi.keys;
  return [h("p.meta", {}, "Typed in once and kept in secrets.env, readable only by you. " +
                          "This page never shows a key back."),
    ...Object.entries(keys).map(([name, isSet]) => {
      const input = h("input", { type: "password", autocomplete: "off",
                                 placeholder: isSet ? "set: type a new one to replace it"
                                                    : "not set" });
      return h("div.card", {}, field(KEY_WORDS[name] || name, input),
        row(button("Save", () => save(`/api/settings/key/${name}`, { value: input.value }))));
    })];
}
