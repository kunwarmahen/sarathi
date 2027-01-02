# sarathi — the one you install

[![tests](https://github.com/kunwarmahen/sarathi/actions/workflows/tests.yml/badge.svg)](https://github.com/kunwarmahen/sarathi/actions/workflows/tests.yml)

[Yantra](https://github.com/kunwarmahen/yantra) is an agent you can name,
hand to someone, meter and gate. Around it sit projects that each do one
job and stand on their own:

| | What it does |
|---|---|
| **Yantra** (यन्त्र, "machine") | the agent itself |
| **Setu** (सेतु, "bridge") | your accounts — Gmail, Home Assistant, X — signed in once, the key never shown to the model |
| **Samay** (समय, "time") | work done later, on a schedule, with a record of every run |
| **Prahari** (प्रहरी, "the sentinel") | tells your agent when something happens — a price, a mail, a phone's notification — looking with no model |
| **Vidhi** (विधि, "a procedure, step by step") | routines you draw once — a morning brief, a price check that asks you first — started by a schedule, a watch, a button or a chat |
| **Dvara** (द्वार, "door") | many people and many agents behind one always-on service, e.g. on Telegram |
| **Sparsh** (स्पर्श, "touch") | your phone, worked by the agent from a numbered list of what's on its screen, with a yes before Send |
| **Vaani** (वाणी, "speech") | a Home Assistant Voice puck you talk to, answered by your own agents, heard and spoken on this computer |
| **Smritikosh** (स्मृतिकोश, "store of memories") | a memory store an agent can use instead of Yantra's own |

Each is useful alone. Together they are a helper that knows your
accounts, remembers you, keeps time, keeps watch, runs your routines,
works your phone and answers out loud — but only if you know nine names,
nine installs, and how they find each
other. **Sarathi is the
part you install.** It finds the others, asks you once which model
should answer, and starts them together.

## The name

**sarathi** — सारथी (Sanskrit *sārathi*; said roughly *saa-ruh-thee*):
the charioteer, the one who drives. Krishna was Arjuna's. Sarathi drives
the machine for you.

## What Sarathi does not do

Sarathi has **no agent, tool, prompt or memory logic of its own**. It
holds only the wiring. If something wants to be written here, it belongs
in one of the projects above, where people who use that project alone
get it too. And it never becomes something those projects need: every
one of them works without Sarathi.

The one thing it keeps of its own is who may open its home page: your
key, and the sign-ins of the people in the house, each of them an id in
Dvara's actors file. Who they are, what they may use and what they may
spend stay Dvara's ([notes/14](notes/14-everyone-in-the-house.md)).

It also imports none of them. Each lives in its own environment, with
its own dependencies, so Sarathi runs each as a program and reads the
JSON it prints. Sarathi itself has one dependency, `cryptography`, for
locking a backup ([notes/01](notes/01-five-names-one-answer.md),
[notes/29](notes/29-the-house-in-one-file.md)).

## Setup

**New to all of this? [The quick start](QUICKSTART.md) is one page,** from
nothing to a helper that answers you. **[The tutorial](TUTORIAL.md)** goes
on from there: from choosing a model to a helper that reads your mail and keeps a schedule,
in plain English.

```bash
git clone https://github.com/kunwarmahen/sarathi
cd sarathi
uv sync
.venv/bin/sarathi status      # which pieces are here
.venv/bin/sarathi init        # which model answers (asked once)
.venv/bin/sarathi up          # start them
```

Yantra needs its web extra for the page: `uv sync --extra web` in
Yantra's checkout.

## Using it

### Once: `sarathi init`

The one question that matters is which model answers: one on your own
machine, or a cloud one. Both roads are treated the same:

```
$ sarathi init
Which model should answer?
  1) one on this machine, through Ollama -- free, private, needs a GPU or patience
  2) Anthropic's, with an API key
  3) OpenAI's, with an API key
Choose 1, 2 or 3 [1]: 1
Pulled models that can talk:
  1) qwen3.8:latest
  2) gemma4:12b
  ...
Choose one [1 = qwen3.8:latest]:
Where should what you tell it be remembered?
  1) Yantra's own file on this computer -- nothing to install
  2) Smritikosh, which finds a memory by meaning, not only its words --
     a database in a container, set up now (about a minute)
Choose 1 or 2 [1]:
wrote ~/.config/sarathi/sarathi.toml
  answering: ollama, qwen3.8:latest
  memory: Yantra's own file (`sarathi smritikosh` switches to Smritikosh)
next: `sarathi up`
```

On the local road, Ollama is asked which models are already pulled, so
the suggestion is one that answers today. Embedding models are never
offered. On a cloud road the key is typed at a hidden prompt and saved
to `secrets.env`, readable only by you. A key already in your
environment is used where it is and never copied.

The last question is where memories are kept. Enter keeps Yantra's own
file; **2** sets Smritikosh up there and then (`sarathi smritikosh`,
below), and leaves the file in place if it can't finish.

Every question has a flag, so a script can answer them all:
`sarathi init --provider ollama --model gemma4:12b --yantra-port 8400
--no-samay --memory local`.

The file it writes is short and meant to be edited:

```toml
[model]
provider = "ollama"
model = "qwen3.8:latest"

[yantra]
port = 8321

[samay]
on = true
port = 8780

[prahari]
on = true              # started when Prahari is on this computer; optional
port = 8782
# see_model = "gemma4:12b"   # the model a camera's picture is put to (a see pick)

[vidhi]
on = true              # started when Vidhi is on this computer; optional
port = 8786
# market_port = 8787   # run a marketplace ALONE here, for Tailscale Funnel
# market_url = "https://<computer>.<tailnet>.ts.net:10000"   # where to fetch from

[memory]
via = "local"          # or "smritikosh", once `sarathi smritikosh` set it up
```

A table or key Sarathi doesn't know (`[clok]`) stops `up` with its
name. Nothing is ignored quietly.

A model that holds more than Yantra's default 8192 tokens (a 64k Ollama
model, say) gets one more line under `[model]`:

```toml
context_window = 64000
```

Sarathi hands it to every piece as `OLLAMA_CONTEXT_WINDOW` (or the
cloud provider's own name). Without it, the model still answers, but
Yantra shortens a long chat much earlier than it needs to.

**When the model doesn't answer.** One more line names models standing
by, tried in order when yours doesn't answer (Ollama stopped, the
computer's GPU busy elsewhere). Every road (the page, the chat, Telegram,
schedules, watches) uses them, and each answer that came from one says so
under it:

```toml
fallback = "ollama:gemma4:12b@http://other-box:11434/v1, anthropic:claude-sonnet-5-5"
```

Settings → Sarathi → *When it doesn't answer* writes it. A cloud model
needs its key under Keys, and gets it beside the usual one. An agent whose
`agent.toml` says `when_down = "wait"` under `[model]` never switches.
Empty: a turn whose model is down says so in words, and nothing is done
(Yantra's notes/159).

### Every day: `sarathi up` and `sarathi down`

```
$ sarathi up
samay      up at http://127.0.0.1:8780/#token=…  (pid 3324159)
prahari    up at http://127.0.0.1:8782/#token=…  (pid 3324161)
vidhi      up at http://127.0.0.1:8786/#token=…  (pid 3324162)
yantra     up at http://127.0.0.1:8321/  (pid 3324163)
setu       up at http://127.0.0.1:8775/#token=…  (pid 3324170)
sarathi    up at http://127.0.0.1:8760/#token=…  (pid 3324178)
```

Each line names the project it started, its page's key hidden as `…`.
Run `sarathi home` and open the link it prints: that page links to all
the others, signed in (`sarathi up --keys` shows each page's own). With Dvara on, its line is the one without an
address to open, `dvara      up on 8770 (no page here; yours is
dvara-page, below)`, because Dvara's port answers Samay and its own
page, not a browser ([notes/09](notes/09-each-by-its-own-name.md)).

That starts **Samay's clock**, **Prahari's watch** and **Vidhi** (each
when it is on this computer) and **Yantra's page**, in that order, and then the pages
you look at: **Setu's page** (your
accounts), **Dvara's owner page** when Dvara is on, and **the home
page** that links them all. In the containers, Yantra's **connections**
panel shows Setu's page itself (`YANTRA_SETU_PAGE`, with Yantra's page
allowed to frame Setu's by `SETU_PAGE_EMBED`), here and under the house's
name. Bookmark the `sarathi` address. The page asks once, at start-up, whether Samay runs, so
Samay has to be there first. With `[memory] via = "smritikosh"`,
Smritikosh's database and server start before all of them
(`smritikosh  up at http://127.0.0.1:8080/`), since Yantra and Dvara
connect to it as they start, and its dashboard just after
(`smritikosh-ui up at http://127.0.0.1:3000/`). Setu isn't started: it runs only when
the agent uses an account. Both get the same model, so a scheduled run
is answered by the same model as the page. Each piece's output goes to
`~/.local/share/sarathi/logs/`.

Sarathi finds **Sparsh** the way it finds the others, a checkout beside
its own included, so it needs no link on your `PATH`; Yantra started on
its own does (Sparsh's README, "Letting an agent use it"). With Sparsh
found, the page is started with `--sparsh auto:<that sparsh>`: Yantra uses that program, but only once a phone is
attached and you say to use it (the phone panel's **use this phone**).
No phone at the start means no phone tools, the same as a Yantra you
start by hand ([notes/07](notes/07-the-phone-stays-on-the-cable.md)).

### Tell me when: Prahari

With [Prahari](https://github.com/kunwarmahen/prahari) beside the other
checkouts (or on your `PATH`), `up` starts it too, between the clock and
the page, and your agent can offer a watch: *"tell me when ALAB drops
under $50"*, *"tell me when a mail from the bank comes"*. Prahari looks
with no model, one tool call every so often, and the news comes to your
chat through Dvara like a schedule's answer. It's optional: without it,
nothing about it is started, and `[prahari] on = false` turns it off
when it is here.

### Routines: Vidhi

With [Vidhi](https://github.com/kunwarmahen/vidhi) beside the other
checkouts, `up` starts it too (its own container on the podman road),
Dvara gets `--vidhi`, and Vidhi's card is on the home page. A routine is
a few steps you draw once on Vidhi's page (a morning brief that fetches
the weather, your calendar, your mail and the headlines side by side and
writes them into one message), started by **Run now**, `/routines run 1` in a chat,
your agent, a Samay schedule (`--runner vidhi`) or a Prahari watch
(`--routine`); its card's **What starts it**, Samay's and Prahari's pages
and `/routines at` / `on` in a chat make those for you. A run that asks you puts the question in your chat with
buttons (Yes and No, or its choices), on the home page's bell (with a box for one that takes a few words) and on ntfy too; on Telegram a reply to the question answers it. Vidhi's folder (`~/.vidhi`) is mounted in every
container, since starting a run is adding it there; its page is
published on the house address with `[house]` (port 8786, in the
firewall line), and `sarathi backup` takes its folder. `[vidhi] on =
false` turns it off ([notes/35](notes/35-routines-in-the-house.md)).
`market_url` is the marketplace your Vidhi fetches routines (and Prahari
readings) from; `market_port = 8787` runs one of your own, alone (only
`/market/`) in `sarathi-vidhi-market`, on 127.0.0.1 where Vidhi's
`deploy/public-market-tailscale.sh` puts it on the internet. It keeps
`~/.vidhi-market`, and with no `market_url` the house fetches from it.
Both are under Settings. Every six hours the house's Vidhi reads the
reviews taken back on the marketplaces it fetched from, believes one
only when a reviewer you trust signed it, and pauses the routine it
names, saying why in your chat. The tutorial's *Your own marketplace,
step by step* puts one on the internet with its reviewers.

**Samay or Prahari?** Samay does things *at a time* ("every morning at
8", "on Friday"); Prahari waits for something *to happen* ("when the
price drops", "as soon as the bank writes"). Ask your agent in plain
words, and it picks; the tutorial's Step 8 has a table.

**One reading for many watches**: an *indriya* is a number Prahari keeps
up to date (the outside temperature every 15 minutes, a price), which
any number of watches use and your agent answers from, instead of each
looking it up. Prahari's page lists them under **Indriyas**, Yantra's
Watches panel lists them under the watches, `/indriyas` lists them in
any chat, and the home page's Prahari card counts them. Ask *"how cold
is it outside?"* and the agent reads the indriya instead of looking the
weather up again. A new watch on the same thing uses the indriya by
itself; watches you made before move onto it when you say so
(`prahari indriya add NAME --from-watch ID --move`), and back to their own
call with `prahari edit ID --look-itself`. A reading sped up for a watch
slows back down when that watch goes, and a site that wants fewer calls
gets a floor once for the house: Settings → Sarathi → *Prahari: how often a
site may be called* (or `prahari floor set open-meteo.com 15m`).
A number Home Assistant
already knows (a room's own thermometer) can be *sent in* instead:
`prahari indriya add guestroom-temp --pushed`, and a `rest_command` in
Home Assistant. The tutorial's Step 8 walks through it, `secrets.yaml`
to automation, with what to do when it doesn't arrive; a value may carry
the time it was measured, and one older than the kept value fires
nothing.

**Mail the moment it lands**: add the mail account on Setu's page (its
**Mail (IMAP)** card, with an app password), then `prahari mailbox add
work-mail --account mail:work`. The password stays in Setu; Prahari keeps
the folder open and asks Setu for the login each time it connects.

**A watch typed at your own terminal**, rather than asked for in a chat:
Prahari's watches are in `~/.prahari` on your machine, the same file
the container reads, so `prahari add` from Prahari's checkout is seen by
the container at once. A watch whose turn goes through Dvara (`--runner
dvara --as owner`) asks Dvara for its agents when it is made, so give it
Dvara's address and token for that command:

```bash
PRAHARI_DVARA_URL=http://127.0.0.1:8770 \
PRAHARI_DVARA_TOKEN=$(podman exec sarathi-prahari printenv PRAHARI_DVARA_TOKEN) \
~/agent/prahari/.venv/bin/prahari add "…" --runner dvara --agent minder --as owner …
```

`podman exec sarathi-prahari prahari add …` works too, with the image's
copy of Prahari, which is as new as your last `sarathi image`. Prahari's
README has a full example (*Both sides of a number*).

What `up` wires for you:

* **Yantra's page** gets `--prahari`, so the agent there can offer
  watches, and Prahari's own page is on the home page under **House**.
* **Prahari** gets the door's address, token and owner (`PRAHARI_DVARA_URL`,
  `PRAHARI_DVARA_TOKEN`, `PRAHARI_DVARA_ACTOR`), the same three Samay
  gets, so what a watch sees reaches you.
* **Dvara** gets `--prahari <it>`, so everyone in your house can ask
  for a watch in their chat, and each watch looks as its person, with
  their own accounts (Dvara's notes/56). `people = ["you", "asha"]` under
  `[prahari]` narrows that (`--prahari-for`).
* **The inlet.** Prahari's page shows an address and a key that can only
  knock: an Android phone's MacroDroid (a WhatsApp notification, say), a
  Home Assistant automation or a webhook sends there, and a watch that
  listens decides. With `[house]`, the inlet is on the house address too,
  and the firewall line names its port (8782). Each person has their own
  key, so their phone reaches only their watches
  ([notes/26](notes/26-the-watch-started-with-the-rest.md)).
* **The inlet from outside**, for Gmail's push or a webhook on the
  internet: `inlet_port = 8783` under `[prahari]` opens the inlet ALONE
  (no page, no API) on 127.0.0.1, Prahari's
  `deploy/public-inlet-tailscale.sh` gives it a public HTTPS name through
  Tailscale Funnel, and `public_url = "https://…:8443"` tells Prahari
  that name, so its page and your agent show it.
* **A camera as a reading**: with Home Assistant connected in Setu, a
  watch can ask a model what a camera sees (*"is there a package at the
  door?"*, Prahari's `see` pick). `see_model` under `[prahari]` (Settings →
  Sarathi → *Model that looks at camera pictures*) names a model that can
  see for it; empty, the house's model is used (TUTORIAL, *A camera as a
  reading*).

### A puck you talk to: Vaani

With [Vaani](https://github.com/kunwarmahen/vaani) beside the other
checkouts, a Home Assistant Voice puck answers with your agents: its
wake word, your question, the answer out of the puck. Its pucks, their
keys and who each answers as are Vaani's own (`vaani init`, `vaani key`,
`vaani check`: its TUTORIAL). Then:

```toml
[vaani]
on = true
port = 8799        # where the puck fetches the spoken answer
page_port = 8797   # Vaani's own page (its card under House)
```

and `sarathi up` (on the containers' road, `sarathi image` first). It is
off until you say so, and it needs Dvara: a puck's question goes to the
puck's person through Dvara, with their agents, accounts and rules.

What `up` wires for you:

* **Vaani** gets Dvara's address and token (`VAANI_DVARA_URL`,
  `VAANI_DVARA_TOKEN`), its port, and `[dvara] whisper` as its Whisper
  when that names one. On the containers' road it reaches this
  computer's Whisper and Piper as `host.containers.internal`
  (`VAANI_LOCALHOST`), its answers are published on every address at
  that port, and their links carry this computer's address on your
  network (`[house] address`, else the one it would send from). The
  image carries Vaani's voices extra, so a puck that lists `people`
  tells them apart; the speaker model is fetched once to this computer
  (`vaani voices fetch`) and mounted, with its settings and voice prints.
* **The firewall line** names its port: the puck fetches each answer
  from there (and, with `[house]`, the page's).
* **`sarathi status`** and **Settings → Check** say whether it's
  running and whether each puck is listening: a puck Vaani can't hold
  is red, with why (a puck with no key file is amber).
* **A backup** takes its settings folder: the pucks, their keys,
  Dvara's token, the voice prints and the PIN hashes.

Settings → Sarathi has it under *The rest* (on/off) and *Ports*
(`port`, the answers'; `page_port`, 8797, its page's).

* **Vaani's own page** has a card under House: the pucks'
  conversations read as a chat (Vaani's
  [notes/03](https://github.com/kunwarmahen/vaani/blob/main/notes/03-the-conversations-on-the-page.md)),
  the last questions **Step by step** (woken, heard, whose, the agent's
  time, played or not), a question still being worked on, **Pucks**
  (each listening or why not), and **People** (voices and spoken PINs). `vaani serve` serves it; the card opens it with the key
  Vaani keeps (`~/.local/state/vaani/page.token`). On 127.0.0.1, and on
  the house address too with `[house]`. The card's line is Vaani's own
  status: *kitchen listening · last question 2 min ago, played*.
* **Settings → Vaani** sets who each puck answers, which people it
  tells apart, the agent each of them asks there (*asha asks helper*),
  its wake word (from the ones the puck itself offers), the language
  it hears (English unless set; *Let Whisper guess* for a puck where
  people mix languages), and after how many quiet minutes its conversations start over, through
  `vaani puck`, which writes vaani.toml itself.

Timers, the time, the date, the temperature outside and "say that
again" the puck answers itself, with no model
([Vaani's notes/08](https://github.com/kunwarmahen/vaani/blob/main/notes/08-the-fast-lane.md)).
The rest goes to the agent.

At the puck, your agent's questions are asked out loud: a yes counts in
the asker's voice once the puck knows it, and buying, sending, or
acting on what a web page said needs their spoken PIN (Dvara's waiting
questions say which, as `always_ask`). A long job is finished by the
puck saying the answer when it's ready, and every question to an agent is in the
home page's list of conversations, marked with the puck's name, as soon as it's asked.

### Every page on your home network: `[house]`

Each piece listens on this computer alone unless you say otherwise. To
open them all from your phone or another computer at home, name this
computer in sarathi.toml (or under **Settings** on the home page):

```toml
[house]
name = "linux-al-ml-beast.local"   # what your other devices call it
address = "192.168.1.44"           # optional: what the name finds
```

`sarathi up` then publishes every page on that address too: Yantra's,
Samay's, Prahari's (with its inlet, where a phone app knocks), Vidhi's
(where a routine's question can be answered), Dvara's,
Setu's and its sign-in windows, the home page, and
Smritikosh's dashboard (and ntfy, as before). What isn't a page stays on
this computer: Dvara's own port, Smritikosh's server and its databases,
which only the pieces talk to.
Every link the pieces hand out says the name: a person's `/accounts
page` link, a sign-in window, an invite, ntfy, Samay's address.
`<hostname>.local` works on most home networks (Avahi answers it), and so
does your router's name for the computer. **Over a VPN, use the router's
name**: `.local` is found by asking around on the Wi-Fi itself, so a phone
coming in through the VPN never finds it, and every link it was handed
hangs. A router whose DNS serves the house (`resolvectl query
<hostname>.<its domain>` says *protocol DNS*) answers its name on the
Wi-Fi and through the VPN alike, so that one name works in both places
(here `linux-al-ml-beast.singhs`). On the plain-programs road the
pages listen on every address, and the firewall line below narrows
that. **Yantra's page then wants its token** (it runs a shell): Sarathi
keeps one in secrets.env (`YANTRA_WEB_TOKEN`), and the home page's
Yantra card carries it. Open the card once on each device, and that
device stays in. The home page's cards link by whatever name you opened
it at, so on your phone they say `linux-al-ml-beast.local` and here they
say `127.0.0.1`. With Dvara on, `[house]` also opens the sign-in window
on that address, and `/connect gmail` from Telegram streams Google's
page to your phone, so nothing has to be copied back. Yantra's page
gets a sign-in window of its own too (8792 on the Podman road, after
Dvara's 8790 and Setu's page's 8791): **connect** and **Another site?**
on its Connections panel, opened on your phone, show the sign-in there
instead of a command to type at the computer. `sarathi up` names every
port and the `ufw` line that opens them to your network
([notes/23](notes/23-every-server-by-one-name.md)).

### A memory by meaning: `sarathi smritikosh`

Yantra remembers you in a file of its own, which matches words: *"find
me flights"* never finds *"lives near RDU"*. Smritikosh finds it by
meaning. One command sets it up and switches to it:

```
$ sarathi smritikosh
checkout   ~/agent/smritikosh  (beside)
settings   wrote ~/agent/smritikosh/.env: ollama, nomic-embed-text, 768 dimensions
           (the tables are built for 768 now; another embedding model later means an empty database)
database   started smritikosh-postgres (docker.io/pgvector/pgvector:pg17, volume smritikosh-pgdata)
tables     30 step(s) run
dashboard  built; `sarathi up` starts it on 127.0.0.1:3000
server     started for these steps at http://127.0.0.1:8080 (able to make its first admin)
admin      made 'sarathi'; its password is in secrets.env
you        account 'asha' and its key (in secrets.env)
dvara      2 in the actors file: you as 'asha', 1 with an account of their own (priya new); keys in ~/dvara/state/memory.json
memory: smritikosh (in ~/.config/sarathi/sarathi.toml)
  what the built-in file holds stays there: type `/memory copy local` on Yantra's page once to bring it across
next: `sarathi up`
```

Run it again whenever you like. On the Podman road, with everything
already up, it uses Sarathi's own containers and starts and stops
nothing; the tables are left to the server, which brings them up to date
as it starts. Two databases are never run on one data folder: `restore`
asks for `sarathi down` first.

It does every step of Yantra's SMRITIKOSH.md, each skipped when already
done: Smritikosh's checkout (`SARATHI_SMRITIKOSH`, beside the others, or
cloned there), its programs, its `.env` (the local road with Ollama, or
the cloud road with OpenAI's embeddings, by `[model]`; `--local` for the
local one on a cloud model), a PostgreSQL container with pgvector (and,
with `--full`, Neo4j, MongoDB and Redis, below), its
tables, your account (named as Yantra knows you) with its own key, and
an account and key for each person in Dvara's actors file. Then
`sarathi up` starts Smritikosh before Yantra and Dvara and hands each the
way to reach it, on either road, bringing its tables up first
(`alembic upgrade head`), so a newer Smritikosh never meets an older
database ([note 13](notes/13-a-memory-by-meaning.md)).

**A Smritikosh you already have is used, not replaced.** With its
database container already here, Sarathi looks for the checkout whose
`.env` opens it (beside the others, the folder above them, `~/src`,
`~/Documents`, home), so a setup made by hand is found without being
named. It never clones around an existing database or writes a new `.env`
for it: a new one would hold another password and another `JWT_SECRET`.
Its `.env` is read, and only a missing secret is added. Its database container is
started as it is. A key in secrets.env or in Yantra's `.env` is checked
and kept, so no new account is made.

**Each person's memories are their own.** A Smritikosh key opens only
its own account's memories. Yours reaches only what runs as you:
Yantra's page, and Samay for a schedule made at this computer, so a
morning check knows what the page knows. Dvara starts the
server for each person's turn with that person's key, so one person's
facts can't reach another's agent. A person added to the actors file
later gets an account the next time you run `sarathi smritikosh`. Dvara
gives memory only to an agent whose package asks for it (`[memory] via`
in its agent.toml).

**Going back is one command:** `sarathi smritikosh --off`, or the
**Memory** card on the home page. Nothing is deleted either way.

**Neo4j, MongoDB and Redis only with `--full`.** Yantra's remember,
recall, list and forget need PostgreSQL alone, and Smritikosh says
"degraded" without the others, which is fine. `sarathi smritikosh --full`
adds Neo4j (linked facts), MongoDB (its audit trail) and Redis (its job
queue) the way it adds the database: the container already serving the
address your `.env` names is used, found by its published port, and one
is made (on 127.0.0.1) only when none is. Your `.env` gains only the lines
it lacks. `up` starts them first on both roads; on Podman each becomes a
unit copied from its container, with the same image (by id, never a
`latest` tag), the same data and the same ports. `--no-full` leaves them
out again, and nothing is deleted.

**Smritikosh's own dashboard** (its `ui/`, a Next.js app) is built by
`sarathi smritikosh` (`npm install`, `next build`, again whenever its
`ui/` has a newer commit than the build) and started by `sarathi up`,
which restarts one left running over a new build.
A build older than `ui/`'s last commit is not served: `sarathi up` stops
the dashboard and says `its build is older than the last commit to ui/`
until `sarathi smritikosh` builds it again — or `sarathi image`, which
builds it too when `ui/` has moved on (so an update with `sarathi image`
then `sarathi up` brings the dashboard with it; a build that fails is
said, and the image is still made). It is started
after Smritikosh, at **http://localhost:3000/dashboard/memories**, on this computer only (the home page
links there: the bare address can open blank in a browser).
On the Podman road it's a user service (`sarathi-smritikosh-ui.service`)
run with your machine's Node, so no Node goes into the image. The home
page's **Memory** card links to it. `[smritikosh] dashboard = false` stops
starting it, and `dashboard_port` moves it. It needs Node.js 20 or newer;
without npm, the setup says so and everything else still works.

**Signing in to the dashboard** takes a Smritikosh username and password,
never a key:

| Account | Its password |
|---|---|
| yours (named as Yantra knows you) | the one you chose, if you set Smritikosh up by hand; if Sarathi made it, in `~/.local/share/sarathi/smritikosh-accounts.json` |
| `dvara-<id>`, each person behind Dvara | `~/.local/share/sarathi/smritikosh-accounts.json` |
| `sarathi`, the admin Sarathi made (only if it had to) | `SMRITIKOSH_ADMIN_PASSWORD` in `~/.config/sarathi/secrets.env` |

To change one, sign in as that account and open **Settings → Password**;
it asks for the current password first. A password Sarathi wrote down is
not updated when you change it there, so the file then holds the old one.

**What your agents are told about you.** Signed in as an admin, **Admin →
Users** has **In the agent's prompt** for everyone, and each user's page
(each `dvara-<id>` too) has it for that person. It holds Facts, Beliefs
and Memories, each On, Off or Default, and *What keeps a memory*: Used
(the default) or Shown. Yantra and every Dvara agent read it at the start
of each conversation.

**Where the keys are.** You put none anywhere: `sarathi smritikosh` does.

| Whose | Where | Used by |
|---|---|---|
| yours | `SMRITIKOSH_API_KEY` in `~/.config/sarathi/secrets.env` | Yantra |
| yours, on Telegram | `"owner"` in `~/dvara/state/memory.json` | Dvara |
| each person behind Dvara | `"<id>"` in `~/dvara/state/memory.json` | Dvara, for that person's turns only |

To give someone an account you made yourself in the dashboard, sign in
as them, make a key under **Settings → API keys** (shown once), and add
them to `memory.json` by hand, with `user` exactly that account's name:

```json
{"people": {"owner": {"user": "asha", "key": "sk-smriti-…"},
            "priya": {"user": "priya", "key": "sk-smriti-…"}}}
```

Always the person's own key, never an admin's: a key opens only its own
account's memories, which is what keeps one person's memories away from
another's agent. ([notes/13](notes/13-a-memory-by-meaning.md))

### Your phone: `sarathi phone`

```bash
sarathi phone                                  # a phone on a USB cable (process road)
sarathi phone tcpip                            # the phone on the cable listens over Wi-Fi;
                                               #   its address found and saved (any Android)
sarathi phone pair 192.168.1.23:37000 123456   # once: trust this computer over Wi-Fi
sarathi phone 192.168.1.23:41234               # then: reach it over Wi-Fi
sarathi phone iphone                           # an iPhone too: its WebDriverAgent
                                               #   at http://127.0.0.1:8100, started first
                                               #   when it isn't answering
sarathi phone --awake always                   # its screen while an agent works it
sarathi phone --off
```

turns on `[phone]`. Dvara's agents may then work the phone for the
one person marked `phone = true` in its actors file (or, with several
phones named, for each person their own `phones = [...]`; dvara's
`--sparsh`), through a package whose `[tools] allow` names
`mcp__sparsh__*` (it says when the agent on Telegram doesn't), and Yantra's page reconnects to a Wi-Fi phone by itself.
On the Podman road an Android on this computer's cable reaches the
containers too: `up` starts `sarathi-adb`, which lends this computer's
adb to them through a file in `~/.sparsh` (Sparsh's `adb-share`), not a
port ([notes/20](notes/20-whichever-phone-is-plugged-in.md)).
On your phone: *Developer options → Wireless debugging*, then *Pair
device with pairing code* for the first two numbers, and the address on
the Wireless debugging page itself for the third. A wrong address is
said, not saved. Android 10 and older have no such page: plug the phone
in and run `sarathi phone tcpip` ([notes/10](notes/10-a-real-phone.md)).

**An iPhone too.** Sparsh drives an iPhone through WebDriverAgent,
an app on the phone that Sparsh's own scripts build (on a Mac, once a
week with a free Apple ID) and start (`sparsh iphone`, with the iPhone
on this computer's cable; Sparsh's SETUP.md, Part C). `sarathi phone
iphone` starts it when it isn't answering (`sparsh iphone --background`:
tunnel, developer image, port 8100, no `sudo`), checks that it answers,
and saves `[phone] wda`, beside any Android. `sarathi up` starts a
saved one again, after an unplug, a restart or an iOS update. `sparsh
iphone --stop` stops it, and `down` leaves it running. **Whichever
phone is plugged in is the one used**: Sparsh asks the iPhone and the
Androids alike and takes the one that answers, so swapping the iPhone
for an Android on the cable, or back, needs no setting changed. While an
Android answers, `up` starts the iPhone's unit without waiting for it.
Two unnamed phones that answer at once are said, not guessed
([notes/20](notes/20-whichever-phone-is-plugged-in.md)); to use both,
name them (*Several phones, each someone's*, below). The containers
reach the iPhone at `host.containers.internal:8100`.
Keep the iPhone unlocked while an agent works it; `--awake` can't change
an iPhone's Auto-Lock. The same step is **Use the iPhone** on the
**Your phone** card ([notes/19](notes/19-an-iphone-too.md)).

**Several phones, each someone's.** Name each phone, and Dvara's
actors file says whose it is:

```bash
sarathi phone add nexus                 # the Android on this computer's cable
sarathi phone add pixel emulator-5554   # one adb sees, by its serial
sarathi phone add asha 192.168.1.160:5555   # one over Wi-Fi (or: add NAME tcpip)
sarathi phone add iphone iphone         # an iPhone, its WebDriverAgent
sarathi phone list                      # each one, and whether it answers
sarathi phone remove pixel
```

A phone nobody carries (an old one in a drawer) can be marked
**spare**: `spare = true` in its table, or the *Spare* box beside it in
**Settings → Sarathi → Your phones**. When this computer's browser is
turned away from a page, a watch may read that page on a spare phone of
its person's without asking anyone (Sparsh's `open_url`, passed as
`SPARSH_SPARE`). In a chat, any of the person's phones can be used,
and they're asked every time.

Each is a `[phone.NAME]` table with one of `serial`, `address` or
`wda` (and its own `awake`), handed to Sparsh as `SPARSH_PHONES`, an
iPhone at `host.containers.internal` inside the containers. In Dvara's
actors file `phones = ["nexus"]` gives a person theirs, and their agents
reach their phones and no others. The same is **Settings → Sarathi →
Your phones** (each phone with whether it is connected *now*, and why
not when it isn't, asked of Sparsh as the card opens and on **Check
again**; Remove; Add a phone) and a box per phone
under each person in **Settings → People** (those boxes appear once
phones have names; before, People has the single *work the phone* box).
A phone already written down without a name is named first (`sarathi
phone add iphone iphone http://127.0.0.1:8100`; it needn't be plugged
in, and `list` says *not answering* until its WebDriverAgent runs;
`list` asks Sparsh with the names, as Yantra and Dvara do), and
one phone under two names is refused
([notes/25](notes/25-several-phones.md)). Names take effect at the next
`sarathi down && sarathi up` (or **Apply**): the containers are handed
`SPARSH_PHONES` when they start, and a running one keeps what it
started with.

**After the phone restarts.** A phone switched off and on stops
listening over Wi-Fi, and its address can change, so Yantra's phone
panel lists it as *not answering over Wi-Fi* with what to do. Plug it in
and run `sarathi phone tcpip` again, or press **Turn on Wi-Fi from the
cable** in **Settings → Sarathi → Your phone** on the home page. It
finds the new address and saves it. A new address shows **Apply**
(`sarathi up`); the same address needs nothing more. The same card has
**Connect** for an address you type, and **Pair** for Android 11 and
later ([notes/17](notes/17-the-phone-from-the-page.md)). A fixed address
for the phone in your router saves the restart.

**Its screen while an agent works it.** A local model can think for
longer than the phone's screen timeout between steps, and a dark screen
locks. Sparsh keeps it on while an agent works and puts your own timeout
back after (`working`, the default). `--awake always` keeps it on for
good, for a phone set aside for the agent; `--awake off` leaves it
alone. It becomes `[phone] awake` in sarathi.toml and Sparsh's
`SPARSH_AWAKE` in the containers and the plain programs, since Yantra's
`.env` never reaches a container (Sparsh's note 09).

**In the containers**, the phone is reached over Wi-Fi only: a container
can't reach a USB cable without being handed every device on the bus.
The image has `adb` and Sparsh; the page and Dvara mount `~/.android`
(so the key this computer paired with is theirs, and nothing is paired
twice) and `~/.sparsh` (so your rules hold inside), and Sparsh
reconnects to `[phone] address` whenever it looks for phones. The home
page's **Sparsh** card appears there once an address is set.
Rebuild the image (`sarathi image`) to get adb and Sparsh into it
([notes/08](notes/08-the-phone-over-wifi.md)).

A second `sarathi up` starts nothing new. A clock you already run some
other way (`samay unit`, a terminal) is left alone, because a second
clock would run every schedule twice. A port something else holds is
reported, not fought over. A piece that crashes on start is reported
with the last lines of its log, not as "started".

`sarathi down` stops what `up` started and nothing else.

That's the process road, plain programs. The same commands run
everything as containers instead, after `sarathi road podman` (below).

### For other people, and your phone: `sarathi dvara`

```bash
sarathi dvara                  # which agent a Telegram bot answers as; the bot's token
sarathi dvara --telegram greeter --telegram-id 8675309
sarathi dvara --ntfy           # notices on phones, through ntfy in the house (--no-ntfy)
sarathi dvara --ntfy-upstream https://ntfy.sh   # iPhones woken through ntfy.sh, words kept home
sarathi dvara --off
```

turns on **dvara** as a third piece. `up` then starts clock, door, page,
in that order:

```
dvara  dvara --root ~/dvara/agents --actors ~/dvara/actors.toml --state ~/dvara/state
             --ask [--yolo] --provider <model.provider> --model <model.model> --samay <samay>
             [--prahari <prahari> [--prahari-for <prahari.people>]] [--vidhi <vidhi>]
             serve --port <dvara.port> --web [--telegram <dvara.telegram>]
```

What a person would otherwise wire by hand in two places:

* **Samay and Dvara know each other.** Both get the same
  `SAMAY_DVARA_URL` (Dvara's address) and `SAMAY_DVARA_TOKEN` (Dvara's
  own token), so a schedule made in a chat is checked by Samay
  against the Dvara that made it. Samay also gets `SAMAY_DVARA_ACTOR`,
  your `[dvara] owner`: a schedule you make on Yantra's page still runs
  straight from Samay, but its answer reaches you through Dvara (on
  Telegram, and in the home page's chat), and so does any question it
  has: a write nobody allowed ahead of time is put to you there as a
  Yes/No (Dvara's `POST /ask`), waiting the schedule's wait, instead of
  being refused (Samay's notes/07).
* **A chat on the home page.** Dvara starts with `--web`, its web
  channel, and the home page shows it (below).
* **"Never asked" works only when you say so.** Dvara takes the
  strictest of the house, the person and the agent, and `--ask` alone
  makes the house "ask": every change is asked, whatever the People form
  says. `[dvara] yolo = true` (*Let "Never asked" work* on the home page)
  adds `--yolo`; someone saved with no setting of their own is then
  written as "ask", so nobody is lifted by it quietly
  ([notes/34](notes/34-never-asked-means-it.md)). It is part of how Dvara
  is started, so it takes effect after **Apply** (or `sarathi down &&
  sarathi up`), not on **Save**.
* **Tokens.** `DVARA_TOKEN` is made for you; `TELEGRAM_TOKEN` (from
  @BotFather) is typed at a hidden prompt. Both go to `secrets.env`, and
  from there **to Dvara alone**: the page never holds the bot's token,
  and Samay gets only Dvara's.
* **dvara's files, only when missing.** A starter `actors.toml` (you, as
  the owner) and dvara's own example agents. dvara's formats; Sarathi
  never touches them again, and ships no agent of its own.
* **The same model** as the page and Samay (`--provider`, `--model`).
* **Who may talk to it** is the actors file. Someone not in it gets
  silence, and `sarathi status` names their Telegram id, which is how
  you find your own:

  ```
    dvara      running on 8770 (no page here; yours is dvara-page, below)  (pid 3426486)
           messaged the bot but not in the actors file (telegram id): 8675309
  ```

**An MCP server of your own.** A server nobody wrote a Setu connector for
(a notes server at home, a docs server at work) is added on Setu's page,
under **Connect → Add a server**: its address, and its token if it needs
one. Or in a terminal, once, on this computer: `setu connect --server
URL --id docs`, plus `--ask-token` for one that wants a key (Setu asks
for it, hidden). One with its own sign-in page (Linear, Notion) opens it
in a browser instead. The containers never need the token; Setu adds it
([TUTORIAL, Step 2](TUTORIAL.md#step-2--connect-an-account)). From then on every road has it: Yantra's page, the home page's chat
and Telegram. A person adds one to their own folder from their page, or
from the chat with `/connect server URL` when it needs no token (one
with its own sign-in page opens it in the streamed window)
([Dvara's notes/48](https://github.com/kunwarmahen/dvara/blob/main/notes/48-a-server-of-their-own.md)). On
the Podman road, Setu runs inside the containers, so a server on this
computer is `http://host.containers.internal:PORT/mcp`, not `127.0.0.1`.

It won't appear among an agent's boxes under *Tools it may use*. Those
are Yantra's own tools, Samay and the phone. A Setu account, your own
server included, reaches a Telegram agent through *Accounts it needs*
(**Settings → Agents → Change**): `"*:read"` already gives it every
account's reading tools, and a line like `docs:write` adds that server's
writing ones. Which tools count as reading is Setu's to say, and yours
to change: on Setu's page (House → Setu), the server's card has
**Its tools: which only read**: open it, set a tool's drop-down to
*only reads — runs unasked*, press **Save** and say OK; or `setu site
tools docs NAME=read` in a terminal.

Adding accounts never needs a change to the agent for the model's sake.
Past twenty tools, each message is sent only the ones it points at, plus
a way to list the rest, so a local model's window doesn't overflow as
servers are added. *Tools sent each message* on the same form says so
(*Automatic*), or sends every tool every time.

**Amazon or X from someone's phone.** Those sites are signed in to in a
browser window on this computer. Give Dvara a window address and Setu
streams that window to their phone when they send `/connect amazon`
(dvara's note 22):

```bash
sarathi dvara --window-host 100.101.102.103      # your Tailscale address, say
sarathi dvara --window-host 127.0.0.1 --window-url https://door.example.net   # behind your HTTPS
```

They become `[dvara] window_host / window_port / window_url`, passed to dvara
as Setu's `SETU_WINDOW_*`. A home network address works for people at home
but is plain HTTP; Tailscale or your own HTTPS is the safe choice beyond it.
On the Podman road the window runs in Dvara's container: it listens
on a fixed port there (`window_port`, else 8790), published on
`window_host` alone, and the link says `window_url` or
`http://window_host:port`.

**Their own accounts page, from their phone.** When `window_host` is one
address (your Tailscale or home-network address, not `0.0.0.0`), Setu's
page listens there too, on its usual port, and Dvara builds people's
links with it: someone sends `/accounts page` and the link opens on
their phone. This computer still reaches the page at `127.0.0.1`. With
no `window_host`, or `0.0.0.0`, the page stays on this computer and the
link opens only here. Connecting Amazon or X from that page gets its own
streamed window on the same address, so it opens on their phone too. On
the Podman road that window is published on the port after Dvara's
(`window_port + 1`, else 8791). In its container even you, at this
computer, are "another device", so without a `window_host` it is
published on `127.0.0.1` for you alone. Behind a `window_url`, Setu's
page gets no window of its own: sign those sites in from the chat.

**A firewall is named, not opened.** These ports (8790, 8775, 8791 by
default, and the home page's 8760, where the people in the house sign
in) do nothing for a phone when ufw or firewalld drops them; the
page just keeps loading. When `window_host` is one address and either is
on, `sarathi up` ends with the ports and the command that opens them to
your network alone (`sudo ufw allow from 192.168.1.0/24 to any port
8760,8775,8790,8791 proto tcp`). It never runs it: that needs root and is
your call ([notes/11](notes/11-the-firewall-says-nothing.md)).

Your own phone can use the same sign-ins as this computer's page: under
`[actor.owner]`, `setu = "~/.local/state/setu"` with `setu_manage = true`,
so `/connect amazon` from the chat signs in there (dvara's note 27). The
image installs dvara with its browse extra, so an agent behind Dvara
can read Amazon or X when its package asks for them.

**Notices on a phone.** `sarathi dvara --ntfy` writes `[dvara] ntfy =
true` (and `ntfy_port`, 8793 by default), and `up` then starts ntfy, a
small push server, before Dvara, which gets `--ntfy <its address>` and
`DVARA_NTFY_CLICK`, the home page. Every notice for every person (a
schedule's answer, a sign-in that ran out, what a look back noticed) also
goes to their own topic there, for the ntfy app on their phone. Each
person finds their server and topic under **Notices on this device** on
the home page. A skill offered comes with **Keep** and **Not now**,
pressed on the phone: the ntfy app sends the press to the home page's
`POST /api/push/answer`, with no sign-in, and Dvara takes it only with
the mark it made for that one offer. On an iPhone the buttons show on a
long-press (or swipe left, **View**); a notification with buttons has no
link, so a tap opens the ntfy app, where they are drawn, not the home
page's sign-in. ntfy listens on `window_host` when that is one address,
so a phone at home reaches it, and otherwise on this computer alone. The
words never leave the house, so a phone hears them while it can reach
your house: home Wi-Fi, or Tailscale. An iPhone needs `[dvara]
ntfy_upstream = "https://ntfy.sh"`. iOS wakes an app only through Apple,
so ntfy.sh is told that a message came (its id and a hash of the topic,
never the words), and the iPhone fetches the words from the house. Set
`ntfy_url` to the iPhone app's Default Server, when that isn't the
house's name. Both are also set with `sarathi dvara --ntfy-upstream
https://ntfy.sh --ntfy-url http://192.168.1.44:8793` (`""` takes one
off), checked as addresses the same way Settings checks them. On plain programs, install ntfy
first (<https://docs.ntfy.sh/install/>, or set `SARATHI_NTFY`); on the
Podman road it is its own container, `sarathi-ntfy`, from ntfy's own
image (`docker.io/binwiederhier/ntfy:v2.11.0`), with its port added to
the firewall line ([notes/15](notes/15-notices-on-a-phone.md)).

**Notices without ntfy, and the page as an app.** The home page can be
installed: **Install as an app**, in the menu at your name, gives it an
icon and a window of its own. And under **Notices on this device** it can
show notices in the browser itself, with the page closed and nothing to
install, with the same Keep, Yes and No buttons (an iPhone draws none; a
tap opens the page). Each person turns it on for each device; signing out
turns it off there, and **Sign out everywhere** on all of them.

| where you open the page | icon | notices in the browser |
|---|---|---|
| on this computer (`127.0.0.1`) | yes | yes |
| at an https address | yes | yes (an iPhone: from the icon, not Safari) |
| at the house's `http://` address | yes (Android: opens as a Chrome tab) | no: use ntfy |

The last line is the browsers' own rule. Nothing in Sarathi makes an https
address yet, so phones keep using ntfy for now. An icon on an iPhone
starts with nothing Safari knew: sign in once more, or, if you run the
house, paste the `sarathi home` address under **Running this house?**.
The browser's maker passes the notices on, encrypted, and can't read them
([notes/44](notes/44-the-page-as-an-app.md), dvara's note 91).

Dvara also checks every Setu folder's sign-ins once a day and tells the
person when one stopped working, and looks back over a conversation
nobody has written in for 30 minutes (dvara's note 39). `/new` doesn't
wait for its look back either: "Starting fresh" comes at once, and what
the look noticed comes after as one of these notices (dvara's note 51).
Nothing to set: it comes with Dvara.

A door that can't start (no actors file, a bot with no token) says why,
and Samay and Yantra start anyway. On the Podman road it's a third
unit, `sarathi-dvara`, on a network shared with the others
(`sarathi.network`), where Samay reaches it as `sarathi-dvara`.
Each unit reads its own secrets from `~/.config/sarathi/units/<unit>.env`,
copied from `secrets.env` by `up`. The image includes dvara when its
checkout sits beside the others.

### Two ways to run it: plain programs, or containers

Everything above runs the same two ways, and you can switch whenever you
like. **The process road** (the default) starts plain programs from your
session, using what's on your computer. **The Podman road** runs them in
containers that systemd keeps running.

```bash
sarathi road                   # which one you're on
sarathi road podman            # containers (then `sarathi image` once, and `sarathi up`)
sarathi road process           # plain programs again (then `sarathi up`)
```

Switching stops what the other road started, and on leaving Podman it
removes the units, since both roads use the same ports and the units
would otherwise start again at your next login. It starts nothing new;
`sarathi up` does that.

| | process road | Podman road |
|---|---|---|
| how it starts | `sarathi up`, from your session | systemd units, also at every login |
| after a crash, a reboot, logging out | gone until the next `sarathi up` | started again on its own |
| what it needs | the checkouts (or installs) of each piece | Podman, and `sarathi image` (~2.6 GB) |
| after `git pull` in a checkout | nothing: it runs the checkout | `sarathi image` again, then `sarathi up` |
| Amazon and X | your own Chrome | Chrome in the image |
| connectors walled off | your bubblewrap (`sudo apt install bubblewrap`) | bubblewrap in the image |
| voice notes heard | your ffmpeg (`sudo apt install ffmpeg`), and your Whisper when `[dvara] whisper` names one (`sarathi dvara --whisper URL`), else an Ollama model listing "audio" | ffmpeg in the image; Whisper at `[dvara] whisper` (127.0.0.1 becomes `host.containers.internal`), else the model in your Ollama |
| answers read aloud | your Piper (`pipx install piper-tts`) and the voices in `~/.local/share/piper/voices` (`sarathi dvara --voices` fetches them) | Piper and `[dvara] voices` in the image (English unless you list more) |
| Dvara's streamed window | listens on `window_host` itself | published from Dvara's container |
| Setu's page's streamed window | on `window_host`, any free port | published from Setu's container on the next port (8791) |
| Yantra's page's streamed window | with `[house]`, on the house address, any free port | published from Yantra's container on the port after that (8792): on the house address with `[house]`, else on `127.0.0.1` for you (in its container even your own browser is "another device") |
| Setu's page for people's phones | `setu serve --also-host <window_host>` | published on `window_host` too; only the people's folders mounted |
| the pages | plain programs | Setu's, Dvara's and (with `[phone] on`) Sparsh's as containers, Sparsh's with the phones' adb and `~/.sparsh` as Yantra's has them; the home page, and Smritikosh's dashboard when it's on, as user services (`~/.config/systemd/user/sarathi-home.service`, `sarathi-smritikosh-ui.service`) |
| a cloud key | from `secrets.env`, or your shell | from `secrets.env` only |
| Ollama | as it is | must listen beyond 127.0.0.1 (`OLLAMA_HOST=0.0.0.0`) |
| Yantra's own `.env` | read, as in a terminal | not in the image: model settings come from `[model]` in sarathi.toml only |
| Smritikosh (`[memory] via = "smritikosh"`) | its database container, then its server in its checkout | two units on the same database volume (`sarathi-smritikosh-db`, `sarathi-smritikosh`); Smritikosh in the image; with `--full`, a unit each for Neo4j, MongoDB and Redis, copied from their containers; its dashboard a user service with your Node |

Your accounts, schedules and memories are the same files either way, so
switching loses nothing. A port something else already uses stops that
piece on either road, with the setting that moves it.

#### On the Podman road

```bash
sarathi road podman            # or  sarathi init --podman
sarathi image                  # build the image (a few minutes, once per update; ~2.6 GB)
sarathi up
```

On this road `up` writes Quadlet units (`sarathi-samay`, `sarathi-yantra`,
and `sarathi-dvara` when Dvara is on) into
`~/.config/containers/systemd/`, and systemd starts them. When
`sarathi.toml` changes a unit, or `sarathi image` built a newer image,
`up` restarts what's affected and leaves the rest running. The home
page's server runs from the checkout, so `up` restarts it when Sarathi's
own code is newer than it is. They come back on their own after a crash, and they start again
when you log in. `sarathi down` stops them (each under podman's small init,
so a page that doesn't catch SIGTERM still stops at once and its unit
reads stopped, not failed; [notes/03](notes/03-two-containers-one-clock.md));
`sarathi down --remove` also
takes the units out, so nothing starts at login.

What goes into the containers:

* **One image holding Yantra, Setu and Samay** (and Dvara, Sparsh,
  Prahari, Vidhi and Vaani when their checkouts are beside Sarathi's). They call each
  other as programs, so each container needs all of them. `sarathi image` builds
  it from the **committed** code of the checkouts beside Sarathi, and
  names any uncommitted changes it left out. It keeps the image it
  replaced as `sarathi:previous` (for `sarathi rollback`) and removes only
  older images of Sarathi's own. uv, adb and every project's packages are
  at fixed versions, so a rebuild changes what a commit changed
  ([notes/41](notes/41-the-same-house-each-time.md)).
* **A browser, and the wall around a connector.** Google Chrome at
  `/usr/bin/google-chrome`, where a desktop has it, so the Amazon and X
  profiles Setu already recorded open with the browser that wrote them;
  Xvfb for a site that wants a real window; bubblewrap, so Setu's
  connectors are walled off here as on your desktop; ssh-keygen, which
  checks the reviewer's signature on a routine from Vidhi's marketplace;
  ffmpeg, so a
  voice note can be heard; and Piper with the voices `[dvara] voices`
  names (English unless you list more, `hi_IN-pratham-medium` or
  `es_MX-claude-high` say), so an
  answer can be read aloud, in a voice for its language
  ([notes/30](notes/30-answers-read-aloud.md), [notes/31](notes/31-a-voice-for-each-language.md)). Chrome refuses a
  profile a newer Chrome wrote, so `up` says when your computer's Chrome
  has got ahead of the image's (`sarathi image` catches up: it tells the
  build which Chrome is here, so that step isn't taken from the cache;
  [notes/05](notes/05-a-browser-in-the-image.md)). Google ships
  Chrome for amd64 only; elsewhere the image gets Debian's Chromium.
* **Your data, at the same paths.** Samay's schedules, Prahari's
  watches, Vidhi's routines and runs, Setu's sign-ins and Yantra's memory are mounted from where they are on your machine,
  at the same paths, and the containers run as you. Nothing is copied,
  and the process road and the Podman road see the same things.
* **Smritikosh, when your memories are kept there.** Its database runs
  the pgvector image on the same volume as on the plain road (`up` stops
  the plain container first: two servers on one data folder would ruin
  it), and its server runs from Sarathi's image, which carries Smritikosh
  once `sarathi smritikosh` has recorded its checkout. Run `sarathi image`
  after `sarathi smritikosh`. Neither mounts anything of the others'.
  With `--full`, Neo4j, MongoDB and Redis are a unit each
  (`sarathi-smritikosh-neo4j`, `-mongodb`, `-redis`), copied from the
  container that holds their data, which `up` stops first.
* **Ollama stays on your machine.** The containers reach it at
  `host.containers.internal`, so Ollama has to listen on more than
  127.0.0.1 (`OLLAMA_HOST=0.0.0.0`). Where that name points is worked
  out each time a container starts: every unit wants the one-shot
  `sarathi-host-address`, which runs `sarathi host-address` and writes
  this computer's address now into a containers.conf module of Sarathi's
  own (`host-address.conf` in its state folder), and each unit loads it
  (`ContainersConfModule=`). A new address from the router is picked up
  at the next start. While running, the doctor says it and `up` restarts
  them with it. Your own containers.conf isn't touched, and the module
  wins over a pin left there
  ([notes/39](notes/39-where-the-containers-find-this-computer.md)).
* **A home folder Chrome can write to.** Inside a container your home's
  path would be a folder Podman made only to hold the mounts, owned by
  root, and Chrome dies at start there. So it's a scratch folder of
  yours, emptied at each start, with your data folders mounted inside it.
* **Google's client file, alone and read-only.** Setu keeps only the
  path of the file a Gmail sign-in uses, and it usually sits on your
  Desktop or in Downloads. That one file is mounted at the same path;
  the folder around it isn't.
* **A cloud key only from `secrets.env`.** A systemd unit can't see the
  shell you ran `sarathi up` from, so on this road a key there wouldn't
  arrive. `up` refuses to start rather than start without it. The unit
  files themselves hold no key.

Everything works on both roads: Gmail and Home Assistant through their
APIs, Amazon and X through your own Chrome or the one in the image
([notes/05](notes/05-a-browser-in-the-image.md)).

### Any time: `sarathi status`

```
$ sarathi status
yantra      ~/agent/yantra/.venv/bin/yantra  (beside)
            the machine: the agent itself
            yantra 2026.10.25.1; would ask ollama for qwen3.8:latest
setu        ~/.local/bin/setu  (path)
            the bridge: your accounts, signed in once
            2 accounts connected: gmail:mine, homeassistant:home
samay       ~/agent/samay/.venv/bin/samay  (beside)
            work done later, with receipts
            not running (start it: samay serve); schedules: 0 active, 0 paused
prahari     ~/agent/prahari/.venv/bin/prahari  (beside)
            the watch: tells your agent when something happens
            watching at http://127.0.0.1:8782/; watches: 2 active (1 at the inlet), 0 paused
dvara       ~/agent/dvara/.venv/bin/dvara  (beside)
            many people and agents behind one service
            door serving at http://127.0.0.1:8770 (dvara serve); 3 agents, 2 people
sparsh      ~/agent/sparsh/.venv/bin/sparsh  (beside)
            the hands: your phone, worked by number, with a yes before Send
            phone emulator-5554 (sdk_gphone64_x86_64) ready
smritikosh  ~/agent/smritikosh/.venv/bin/smritikosh-mcp  (sarathi.toml)
            a memory store (Yantra keeps its own without it)

memory: smritikosh at http://127.0.0.1:8080 -- postgres ok; degraded; 12 remembered for asha
  its dashboard: http://localhost:3000/dashboard/memories
```

Each line says **where** a piece was found and **which rule** found it.
The line under it is that piece's own account of itself: Yantra's
release and the model it would ask (asked with the model, Setu and
Samay `up` gives it, so a model Ollama hasn't pulled shows here with
the `ollama pull` that fixes it, and so does a sibling it can't find), Setu's connections (and any sign-in the site refused, with `setu connect …` to fix it), Samay's clock, the phones Sparsh can reach (with phones named, each
one *connected* or *not connected* and why, and a phone attached under
none of the names said to be out of the agents' reach; the home page's
phone card says the same), and
whether Dvara is serving (asked about the folders `[dvara]` names;
with Dvara off, dvara isn't asked). Sarathi repeats it and adds
nothing. Smritikosh has no status command, so its line is "found,
here", and the last line says where your memories are kept: Yantra's
own file, or Smritikosh with what its `/health` says and how many
memories are yours.

After `sarathi up`, `status` also lists what it started, and whether
each one is still running. If one has exited, it shows the end of its
log.

Each page's key is shown as `#token=…` by `up` and `status`, since what
they print gets pasted and logged. `sarathi home` prints the one link that
opens every page; `--keys` on either shows each page's own.

`sarathi status --json` prints the same as `sarathi.status.v1`, with each
sibling's own status object inside. The exit status is 0 when Yantra,
Setu and Samay are all found and readable, and 1 otherwise. Dvara,
Sparsh and Smritikosh are optional: a missing one is reported and never fails the
check.

### What looks finished with: `sarathi tidy`

```
$ sarathi tidy
3 things look finished with:

  1  watch     9:45 PM bus for Nov 29
               paused, and its last day was 32 days ago  (b34bb443)
  2  watch     Ice cream under $6.19
               paused, and it last looked 42 days ago  (5e527be3)
  3  schedule  Remind me to call the school
               it was for once, and ran 19 days ago  (b22e9db5)
```

`--remove 1 3` (or `1-3`, or `all`) removes them; `--keep 2` leaves one
and doesn't list it again. Listed: a schedule that ran its one time 14
days ago, a watch whose last day is 7 days past or that ended 14 days
ago, and anything paused that hasn't run for 30. Nothing active, no
routine, and nobody else's. What each one said is written to
`tidied.jsonl` in Sarathi's state folder before it goes. The doctor has
one amber line for the lot, with **Look through them** on the Check tab,
so the morning check tells you once and then weekly
([notes/43](notes/43-what-is-finished-with.md)).

### What the models did today: `sarathi usage`

```
$ sarathi usage
The house's models, today: 38 turns, 21 minutes of answering, nothing billed
  dvara       24 turns  local      310.2k in /   9.1k out   14.0 min
           qwen3.8-64k:latest ×24
           for owner ×20, asha ×4
  samay        9 turns  local       88.0k in /   2.2k out    5.1 min
  prahari      5 turns  local        6.3k in /     40 out    1.9 min
  smritikosh   51 calls  filing memories    10.7k in /    488 out
```

Every program's turns, from the one file they all write (Yantra's
`usage.jsonl`, shared by the containers; Yantra's notes/160), and
Smritikosh's own model calls, read with one `SELECT` from its
`llm_usage` table. Local turns show tokens and minutes; a billed one its
dollars; a cloud turn with no list price says *with no price*, never
$0. `--days 7` for the week, `--json` for `sarathi.usage.v1`. It reads
and changes nothing. Settings → Check → **Model use today** shows the
same for today.

A line for the whole house's day:

```toml
[usage]
day_usd = 2.50       # billed models' dollars a day, every program together; 0: no limit
day_minutes = 120    # minutes of answering a day, local models too; 0: no line
```

`day_usd` reaches every program as `YANTRA_HOUSE_DAY_USD`. Once the
day's billed dollars reach it, a billed model isn't asked until
midnight: a local model standing by answers, or the answer says *Nothing
was done: the house's $2.50 for today is spent…*. `day_minutes` stops
nothing. The doctor says when a day went past it. Check's `usage` line
is amber near the dollar line, at it, and the morning after a day that
reached it ([notes/38](notes/38-a-line-for-the-house-s-day.md)).

### When something's wrong: `sarathi doctor`

`status` says what each piece is doing. `doctor` says what's wrong, and
the line that fixes it:

```
$ sarathi doctor
0 to fix, 5 worth a look, 8 fine

! worth a look  image: the image is older than the code: dvara 4db57fa, yantra 2ecc3e4 came after it
      fix: sarathi image && sarathi up
! worth a look  phone: the iPhone's WebDriverAgent signature runs out Sat 24 Oct 14:49: ...
      fix: on the Mac: ./build-wda-on-mac.sh, then `sparsh iphone WDA.ipa`
! worth a look  firewall: ufw is on, and its rules need root to read; if a phone can't open a page ...
      fix: sudo ufw allow from 192.168.1.0/24 to any port 3000,8321,8760,... proto tcp
✓ fine  model: qwen3.8-64k:latest is pulled and answering; it holds 65536 tokens
✓ fine  setu: 13 accounts, none marked stopped (Setu tries each sign-in once a day)
✓ fine  running: 11 of 11 pieces `sarathi up` started are running
...
```

Every line comes from the program that knows: each sibling's own
`status --json` (Setu's stopped sign-ins and the day a Google sign-in
in Testing will end, a site that had you signed out, and since when a
connection's server hasn't answered, Yantra's kept tests that failed last
night, Samay's failed runs of the
last day, Sparsh's phones and the iPhone's signature, Yantra's model and
how many tokens it really holds, Dvara's problems and whether it can
read answers aloud in every voice `[dvara] voices` asks for), what `up` started,
Podman's image against each checkout's last commit (and containers still
on an older one, and an image built without a voice asked for since), the firewall's ports for the phones (`sudo -n ufw
status`, which never asks for a password; unreadable is amber, never
"open"), free disk, the newest backup (more than 30 hours old: last
night's didn't happen), Smritikosh's count of memories against the most
it held in two weeks (below 70%: red, a loss), and every watch or reading
Prahari paused by itself ([notes/36](notes/36-the-bad-days-the-doctor-sees.md)). **Red** is broken now, **amber** is worth a
look, **green** is fine. It changes nothing, and exits 1 when anything
is red. `--json` prints `sarathi.doctor.v1`. The same check is a
**Check** tab in the home page's Settings
([notes/28](notes/28-the-doctor.md), [notes/40](notes/40-what-stays-broken.md)).

On that tab a line gets a button when the page can already do its fix:
**Start everything again** (a stopped piece), **Rebuild and restart**
(an image older than the code; minutes, behind the answer), **Set it to
N and restart** (the model's window), **Bring it back** (a Wi-Fi phone,
plugged in first), **Open Setu's page** (a sign-in to renew), **Look
through them** (what looks finished with, to tick and remove). Firewall,
disk and the iPhone's signature need root or a Mac, so they stay lines
to type. **Check every morning at** asks Samay, once, for a schedule on
its doctor road at the time in the box beside it (07:30 unless changed;
another time later moves it, the old schedule removed and a new one
made, since Samay has no edit for a time): it asks the doctor with a key that opens that one
answer and nothing else, and tells you only what's newly wrong, and every
seventh day what has been wrong for a week or more (Samay's
notes/09). Both it and **Back up every night** ask `GET
/api/schedules/house` when the tab opens and say so on the button once
Samay has the schedule, with the answer to a press beside it; any other
Settings answer stays in view at the foot of the window.

Everyone else in the house has a check of their own: `/doctor` in their
chat (Telegram, or the home page) answers in the same red, amber and
green about only what is theirs: their accounts, their schedules' runs,
their watches, their phones, and today's allowance and hours, each
with a fix they can use from the chat (Dvara's notes/67).

### Going back: `sarathi rollback`

On the containers' road, when an update turns out bad:

```bash
sarathi rollback --show        # what would change, by commit; changes nothing
sarathi rollback               # the image before this one, and what runs it restarted
```

`sarathi image` keeps the image it replaced, one back. `rollback` swaps
the two, so running it again goes forward. Check says the house is rolled
back until you do that or build a newer image. Only the image goes back:
`sarathi.toml`, conversations and the `sarathi` command stay as they are.
When the newer image added tables to Smritikosh's memory, the older one
can't start it, and `rollback` stops and says so (`--anyway` goes back
without memory). [notes/42](notes/42-going-back.md)

### Which code is running: `sarathi version`

A version here is worked out from the history, never bumped by hand:
`YEAR.MONTH.DAY.N`, the day of the last commit and that day's count
(`2026.10.25.3` is the third commit of 25 October), with the commit
beside it:

```
$ sarathi version
Sarathi 2026.10.25.7, containers from the image of Sun 25 Oct 12:09
  yantra     2026.10.25.1  d73c5b8  docs(notes): a PDF where there is no print window…
  dvara      2026.10.25.1  a65654e  feat(remembering,telegram,printed): take back a "…  -- 1 newer in the checkout
  ...
the next `sarathi image && sarathi up` takes in the newer commits
$ dvara --version
dvara 2026.10.25.1 (a65654e)
```

Every program says its own the same way, in `--version` and as
`"version"` and `"commit"` in its `status --json`. On the containers'
road the versions are the image's own: `sarathi image` writes what it
built from as a label on the image (`sarathi.build`), read back with no
container started, and each checkout is shown against it ("1 newer in
the checkout"), with those commits listed under it by their first
lines, newest first. The image has no git, so the build also puts a `VERSION`
file at the top of each project in it, which each program reads there.
On plain programs, each running program on the commit its checkout was
on when `up` started it, against the checkout now (*running since Fri
30 Oct 09:12, 2 newer in the checkout*; a restart takes them in), and
one not running as its checkout is (`+dirty` with uncommitted changes). `--json` prints `sarathi.version.v1`. The home page shows the
first line in its footer and a **Version** card in Settings → Check,
with **Rebuild and restart** when the checkouts have moved on
([notes/32](notes/32-the-version-is-a-commit.md)).

### The house in one file: `sarathi backup`, `sarathi restore`

```
$ sarathi backup
yantra     state          ~/.local/state/yantra
setu       home           ~/.local/state/setu
...
written: ~/sarathi-backups/sarathi-beast-20261024-023000.sarathi-backup (512.3 MB, 41s), locked with your backup passphrase
$ sarathi restore ~/sarathi-backups/sarathi-beast-20261024-023000.sarathi-backup --list
$ sarathi down && sarathi restore FILE && sarathi up
```

One locked file of everything that is yours here: Setu's accounts, keys
and browser profiles, each person's conversations and own Setu folder in
Dvara's, Samay's schedules and logbook, Prahari's watches, Sparsh's
rules and adb's key, Yantra's History and learned skills, Smritikosh's
memories (`pg_dump`) and, with `[smritikosh] full`, its graph and audit
log (Neo4j's and MongoDB's folders, each stopped for the seconds they
take and started again; Redis left out, it's a job queue), and every
settings file. **Each program says what
it keeps** (`<program> keeps --json`, `<name>.keeps.v1`), and Sarathi
packs what it says. A program that can't say is named in the answer, and
the command exits 1. Browser caches are left out. SQLite files are
copied with SQLite's own backup, so a run finishing mid-copy is in it
whole.

The first backup asks for a passphrase twice and keeps a key pair in
`backup-key.json` (the private half sealed by the passphrase). Every
backup is sealed to the public half, so a night needs no passphrase, and
each file opens on a new computer with the file and the passphrase
alone. `restore` refuses while anything runs, puts each place back under
this computer's home (Sarathi's own `sarathi.toml` follows, and each
program that can moves the paths in its own files: `dvara keeps
--rehome`, `setu keeps --rehome`, so each person's accounts and browser
sign-ins point at this home), moves what
was there aside to `<name>.before-restore-<time>`, and puts the memories
back with `pg_restore --clean`. `--only NAME,...` puts back some of it,
and `--new-passphrase` chooses a new passphrase.

```toml
[backup]
folder = "~/sarathi-backups"   # where it is written; a USB disk's folder too
keep = 7                       # the newest N kept there; 0 keeps all
also = ["~/keys"]              # places of yours no program keeps
copy_to = ["pi.local:sarathi-backups"]  # each new one copied there too (SSH, by key; or a folder)
copy_keep = 7                  # the newest N kept in a copy_to folder here; 0 (unless set) keeps all
```

`sarathi backup set --folder F --keep N --also PATH --no-also PATH
--copy-to PLACE --no-copy-to PLACE --copy-keep N`
writes the same table, through the same check as Settings, and makes no
backup. A folder under `/media`, `/mnt` or `/run/media` whose disk
isn't mounted is refused at backup time ("is its disk plugged in?")
instead of being made on this computer's disk. A copy to a folder (a USB
disk) is read back and compared before it gets its name, so a disk pulled
out half way leaves no half backup that looks whole. `copy_keep` removes
only this computer's own older copies there. `sarathi backup list`
numbers what's there, newest first; `sarathi backup delete N|FILE...`
(or `--all-but N`) deletes after a yes, only `*.sarathi-backup` files,
only in that folder.

**A drill: does it come back?** `sarathi backup drill [N|FILE]` asks the
passphrase and opens the newest backup (or that one) in a throwaway
folder under Sarathi's state: every place counted, each SQLite file
checked (`PRAGMA quick_check`) and its schedules, runs, watches,
readings and conversations counted, and Smritikosh's dump restored
into a **new** container from the live database's image (`--network
none`, no volume, removed after), its memories counted against the
house's now. Nothing live is connected to. The answer is kept
(`drill.json`): Check shows it, red if it failed, amber after 35 days
([notes/37](notes/37-a-backup-that-comes-back.md)).

Settings → **Check** has a **Backups** card: the newest file, **Back up
now**, and **Back up every night**, which asks Samay once for a 02:30
schedule on its backup road. Samay asks with a key that makes a backup
and opens nothing, and you hear only when a night fails
([notes/29](notes/29-the-house-in-one-file.md)). The Check list says
whether last night's was made, and when a backup was last opened by
`sarathi backup drill` (amber after 35 days, red if one didn't come back;
[notes/37](notes/37-a-backup-that-comes-back.md)).

### Every page in one place: `sarathi home`

```
$ sarathi home
your home page:
  http://127.0.0.1:8760/#token=…
```

When `sarathi up` has already started it, `sarathi home` just prints
its links, with the one for your other devices under `[house]`:

```
$ sarathi home
your home page is already running:
  http://127.0.0.1:8760/#token=…
on your other devices:
  http://linux-al-ml-beast.local:8760/#token=…
```

One page for all of it. With Dvara on, it opens on the chat (below),
which fills the window beside the list of your conversations. The menu
beside every view, along the bottom on a phone, opens the rest:
**Notices**, **House**, each program by what it does (Schedules,
Watches, Accounts…), and **Settings**. Each view has its own address (`#pages`, `#settings`,
`#notices`), so a reload stays put, and Escape goes back to the chat
([notes/22](notes/22-the-chat-is-the-page.md),
[notes/33](notes/33-a-list-beside-the-chat.md),
[notes/45](notes/45-everything-hangs-from-a-line.md)). With Dvara off there is
no chat, and the page opens on House.

**House** links to each program's own page, named by its job with the
program's own name under it (**Schedules**, *Samay*): Yantra's, Samay's,
Prahari's (when it's here), Setu's (`setu serve`), with Dvara on,
Dvara's (`dvara page`), and with `[phone] on`, Sparsh's (`sparsh serve`).
Each card carries that program's own icon, the same one its browser tab
shows (Sarathi keeps a copy of each under `static/icons/`); the Memory card
carries Smritikosh's while your memories are kept there.
With Sparsh found (on the Podman road, once `[phone] address` or `wda` is set), a **Sparsh** card
(the line under it names your phones) opens Sparsh's own page. It shows
each phone, whether it answers and why not, its screen when you press
**Look**, and every step done on it **with who asked for it**: *Yantra's
page*, *Samay: Tell me my battery (bfaea182)*, *Prahari: Mayfield ice
cream*, *Telegram · asha*, *Vaani: kitchen puck · asha*. Samay and
Prahari say which schedule or watch; Dvara adds the person, and the
way the turn came in. A step done after a yes says where the yes came
from. The page can show one program's steps only. It only watches; it
never taps
([Sparsh's notes/20](https://github.com/kunwarmahen/sparsh/blob/main/notes/20-a-page-for-the-phones.md)).
With `[pages] on = false` nothing starts that page, so the card opens
the phone panel on Yantra's page instead. Each
card says whether that page is running, shows the program's own status
line (the one `sarathi status` prints), and has an **Open** link that
opens the page already signed in. A page that isn't running shows the
command that starts it.

A **Kept tests** card shows what the last night's run of your kept tests
said. These are conversations that went well, kept from History on
Yantra's page or with `/keep test` in a chat, and replayed with the
tools answering from what they said then, so nothing real runs (Yantra's
notes/141). It shows how many passed, what broke since the run before,
and any suite that couldn't run. It reads Yantra's own `last.json`. Its
one button, **Run them every night**, asks Samay's own API for Samay's
`tests` road at 03:00. Samay checks and keeps the schedule, and asked
twice it is asked once. **See and delete them on Yantra's page** opens
Yantra's own list of them (`#tests`), where each shows how it did and
**Delete** takes one back: they are Yantra's files, so Yantra's page
changes them. The tests run on the model `[model]` names,
because Samay's Yantra is given it like every other. You hear about a
night only when something broke ([notes/27](notes/27-kept-tests-every-night.md)).

`sarathi up` starts it, with Setu's page, (with Dvara on) Dvara's and
(with `[phone] on`) Sparsh's, unless `[pages] on = false` in sarathi.toml.
Sparsh's page is given the phones as Yantra's page is (`SPARSH_PHONES`,
`SPARSH_SPARE`, and on the Podman road the borrowed adb and
`~/.sparsh`), so it shows the same phones and reads the same step logs. With Dvara on, Setu's page
also knows where each person's own folder is (`--people`), for the
one-time link `/accounts page` sends them, and Dvara's page reads each
person's schedules from the Samay Sarathi found. A person's link opens
only on an address their phone can reach: with `[dvara] window_host` set
to one address, Setu's page listens there too and the links use it
(above); without it, they work only here. `sarathi home` runs it by
hand. `[pages]` also holds their ports (`sarathi_port`, `setu_port`,
`dvara_port`, `sparsh_port`: 8760, 8775, 8785, 8794), and `[dvara] owner` names your id in the actors file, which
Dvara's page shows and answers for. Dvara's page gets Dvara's token and
address from `up`, so your answers on it reach Dvara. No other page
gets that token.

The **Memory** card says where your memories are kept and, for
Smritikosh, whether it answers, with **Open Smritikosh's dashboard** when
the dashboard is running (or what starts it when it isn't). Once Smritikosh is set up, its button
switches between it and Yantra's own file: it writes `[memory] via` and
runs `sarathi up`, which starts Yantra and Dvara again with it.

Apart from that switch and Settings (below), it links, and nothing on it starts, stops or changes anything. Because
its links carry the other pages' keys, it has a key of its own (after the
`#`, kept in `~/.local/share/sarathi/home.token`, or
`$SARATHI_HOME_TOKEN`). It listens on this computer, and on `[dvara]
window_host` when that is one address, for the people in the house
(below). ([notes/06](notes/06-one-bookmark.md))

**Talk to your agents.** With Dvara on, the page opens on a chat, laid
out as a chat app: your conversations listed at the left, the one you're
in beside them, the box to write in at the foot. Pick an agent, write,
and the answer comes back a few seconds later. A question an agent asks
shows as a card with **Yes** and **No** above the box (and goes to
Telegram as well; the first answer counts). One asked only because the
agent read something you didn't write has **Yes to all for this task**
too (Dvara's notes/72), and so does a held job's card when everything it
waits on was asked for that reason. The chat holds no logic:
every word goes to Dvara's web channel and back, as you, the `[dvara]
owner`, with the same rules and allowance as on Telegram. Dvara's token
stays in the home page's process, never in the browser.
([notes/12](notes/12-a-chat-on-the-home-page.md))

**The list at the left** is every conversation you've had, with every
agent, on every road, each saying where it went on: This page, Telegram, Kitchen puck. It's grouped
Pinned / Today / Yesterday / Previous 7 days / Older and searched by what
was said, and it keeps up by itself (every 20 seconds while in sight),
so a conversation on Telegram or at the puck shows without a reload.
Pick one to read it in the chat's place; write under it to carry it on
here, even while another one is still answering: each conversation is
its own chat in Dvara, so both answer and the list marks the one still
*working…* (Dvara's notes/79), and the window goes on as you read it: its name, its tools, its
answers as written, a voice note as 🎤 "…". One begun on Telegram stays
open there too, and both carry it on; one you're reading grows as it
goes on there. Each row's ⋯ renames it, pins it, saves it as a PDF,
downloads or sends it, or deletes it for good. **New chat** at the top
starts over with a greeting; the button by the list hides it (kept in
this browser), and on a phone ☰ slides it over the chat. **Notices**, in the
menu, holds what was sent to you unasked (a schedule's answer, a
watch, a sign-in that stopped), with a count of what's unread (the same on every device: Dvara
keeps how far you've read) plus the questions waiting for your yes; a skill offered there has **Keep** and
**Not now**, and a routine's question its **Yes** and **No**, its choices, or a box for a few words. House, Settings and Notices are in the
menu beside every view (along the bottom on a phone), and Turned down opens from
your name there
([notes/33](notes/33-a-list-beside-the-chat.md); Dvara's
[notes/50](https://github.com/kunwarmahen/dvara/blob/main/notes/50-every-conversation-kept.md),
[notes/71](https://github.com/kunwarmahen/dvara/blob/main/notes/71-one-conversation-two-chats.md)).

It shows the work as it happens, as Yantra's page does: each step as a
line under the agent's name, then the answer as it is written, drawn as
formatted text. After a job of several steps it may offer to keep how
it was done, with **Keep** and **Not now**, saved for you alone. The +
beside the box holds the agent's words, the same list its Telegram `/`
menu has (Dvara hands it over: **Memory**, **Remember**, **Household**,
**Voice**, **Accounts**, **Skills**, **Tools**, **Schedules**, **Phone
screen**, **Check what's mine**, **Conversations** and the rest, as the
agent answers them), sent to Dvara as the words they are, and opens
**Teach…** and **Turned down…** (what the
person said no to with `/remember not`, each with an **Undo** that puts
it back on their list, not kept; Dvara's
[notes/68](https://github.com/kunwarmahen/dvara/blob/main/notes/68-what-you-turned-down.md)).
Typing `/` lists the same words as you type. What a look back noticed
about you comes as a notice with **Keep** and **No** beside each fact
([notes/33](notes/33-a-list-beside-the-chat.md)). On a phone the chat takes the whole screen too. A job can also be taught one step at a time:
**Teach…** behind the +, or `/learn start <what it's for>` and each step (the agent does only what
you say), or `/learn watch` and do each step on your phone yourself,
saying `next`; while it's open a bar shows how far it got, with
**Done** (keeps it as one skill) and **Stop** (`/learn clear` does the
same) (Dvara's
[notes/49](https://github.com/kunwarmahen/dvara/blob/main/notes/49-a-job-taught-step-by-step.md);
[notes/24](notes/24-teach-from-the-chat.md)). 🎤 records a voice note (on this computer, or a
page served over https), heard into words by a local model that can
hear, and shown on your own line as 🎤 *"…"* as soon as it's heard. The tools an answer used sit
folded above it, as in the list. **▶ Listen** under an answer reads it aloud, made on
this computer by Piper; an answer to a voice note plays by itself (Settings → People →
**Answers read aloud** sets who hears what, **Their voice** in whose; [notes/30](notes/30-answers-read-aloud.md),
[notes/31](notes/31-a-voice-for-each-language.md)). **Steps** under an answer opens what its
turn did: each tool, when, how long it waited for a yes and ran, a line of
what came back, any picture its tool returned (a screenshot, the phone's
screen; tap to open it whole), and **File for a bug report** (the person's own run only;
Dvara's [notes/60](https://github.com/kunwarmahen/dvara/blob/main/notes/60-a-run-step-by-step.md)).
`/doctor` in the chat is the person's own check (Dvara's notes/67). The paperclip beside **Send** adds pictures or
files to your next message (up to 20 MB together): Dvara keeps them in
your folder with that agent, and shows a picture to a model that can
see. When an answer tells you to send `/connect gmail`, it's a button
under the answer. ([notes/18](notes/18-a-chat-that-shows-its-work.md))

**Everyone in the house.** The other people in Dvara's actors file can
sign in to the same page and get their own chat, as themselves:

```
$ sarathi invite priya
priya's link, for one device, within 48 hours:
  http://192.168.1.44:8760/#invite=priya.…
```

They open the link (once, within two days), choose a password, and from
then on sign in with their name and that password. They see their chat
and nothing else: no cards, no keys, no memory switch. Each turn is
theirs in Dvara, with their own allowance, rules, folder, memories and
sign-ins. Dvara's page shows you who used which agent and what it cost,
never their words. **People in the house**, in **Settings** below its
tabs, lists
everyone in the actors file with **Invite** (the link to send) and
**Sign out everywhere**. `sarathi people` lists them in a terminal;
`--sign-out NAME` ends their devices, `--remove NAME` their sign-in. A
new link for someone already signed up resets their password. The link
opens on a phone when `[dvara] window_host` is one address (your home
network, or Tailscale), the same address Setu's page uses; without it,
on this computer only, and it says so. Signed in, they also get **My
accounts**, which opens their own Setu page by the same one-time link
`/accounts page` sends in the chat, and **Notices on this device**
(above). Passwords are kept as scrypt,
links and sessions only as hashes, in `~/.local/share/sarathi/people.json`.
([notes/14](notes/14-everyone-in-the-house.md))

**Every setting, on the page.** **Settings** (in the menu) changes
every file you'd otherwise edit by hand, in tabs: **People** (Dvara's
actors file: who, which agents, accounts, allowance, Telegram ids, and
anyone who messaged the bot unlisted; *Who they are* (a child or a
guest fills in the safe settings, Dvara's notes/87); for a child, the hours their
agents answer, messages a day, and who says yes to their changes,
Dvara's notes/61; for someone far away, their own time zone, Dvara's
notes/66), **Household** (what every agent is told whoever it's
talking to: kept by you, offered by anyone with `/remember for everyone`,
Dvara's notes/62), **Agents** (each agent's model,
memory, tools as checkboxes in plain words, each marked *asks you first*
or *runs unasked*, accounts, budget and instructions; add from an
example; the skills its people kept, and **Make it a tool** for one with
a script; a long list of boxes or skills gets a box above it that keeps
only what matches what you type, and a ticked tool stays ticked while
hidden),
**Rules** (Dvara's standing answers, each with an optional *Until* day
after which it asks again; every standing yes together is on Dvara's
page, tab *Who may do what*), **Accounts** (Setu's settings,
each added site's rules, and which tools of each MCP server of your own
only read), **Sarathi** (this file: the model and the one standing by
when it doesn't answer, Dvara and its bot, the house address, ntfy, road,
ports, the model that looks at camera pictures, and your phone, with
buttons that reach it from this computer's USB cable) and **Keys**
(typed in, never shown back). Each program checks a change the way it
reads its file at start-up, and refuses one it couldn't load in its own
words; the file before is kept as `.bak`. People, agents and rules take
effect from the next message; Sarathi's settings and keys show
**Apply**, which runs `sarathi up`. Every tab has **Edit as text** for the
whole file. You're in People too, and **My accounts** at the top opens
your own Setu page. Only your page has Settings; people signed in get
none of it ([notes/16](notes/16-every-setting-from-the-page.md)).

### Where it looks

In this order; the first hit wins:

| Rule | Where |
|---|---|
| `env` | a path you set: `SARATHI_YANTRA`, `SARATHI_SETU`, `SARATHI_SAMAY`, `SARATHI_PRAHARI`, `SARATHI_DVARA`, `SARATHI_SPARSH`, `SARATHI_SMRITIKOSH` |
| `path` | what your shell would run |
| `sarathi.toml` | Smritikosh, where `sarathi smritikosh` set it up (`[smritikosh] checkout`) |
| its database | Smritikosh only, while `sarathi smritikosh` sets it up: with its database container already here, the checkout whose `.env` holds that container's user and password (beside, the folder above, `~/src`, `~/Documents`, home). Nothing is cloned around an existing database |
| `beside` | `<dir>/<name>/.venv/bin/<program>`, for checkouts kept side by side. `<dir>` is `SARATHI_SIBLINGS`, or the folder this checkout of Sarathi sits in |

### Where its files live

| | |
|---|---|
| `~/.config/sarathi/sarathi.toml` | the settings (`$SARATHI_CONFIG` for another folder) |
| `~/.config/sarathi/secrets.env` | a cloud key, if you typed one, Dvara's two tokens, and Smritikosh's key and admin password; readable only by you |
| `~/.config/sarathi/units/` | the Podman road: each unit's own share of secrets.env, copied by `up`, and Smritikosh's settings as its container reads them (with `--full`, each store's settings from the container it was copied from); yours alone |
| `~/.config/containers/systemd/sarathi-*` | the Podman road's units and network, written by `up` (edit `sarathi.toml`, not these) |
| `~/.config/systemd/user/sarathi-home.service` | the Podman road's home page, a plain user service (written by `up` too) |
| `~/.config/systemd/user/sarathi-smritikosh-ui.service` | the Podman road's Smritikosh dashboard, run with your Node (written by `up`, with Smritikosh on) |
| `~/dvara/` | Dvara's own files: `actors.toml`, `agents/`, `state/` (dvara's defaults; `[dvara]` can name others) |
| `~/dvara/state/memory.json` | with Smritikosh on: each person's name and key there, for Dvara; yours alone |
| `<smritikosh>/ui/.env.local` | the dashboard's own sign-in secret, written by `sarathi smritikosh` only when there is none |
| `~/.local/share/sarathi/` | `smritikosh-accounts.json` the passwords of the Smritikosh accounts Sarathi made, and `mcp/` how Yantra, Samay's runs and Dvara start `smritikosh-mcp` (no key in it); `home.token` the home page's key (yours alone), `people.json` the people in the house's sign-ins (hashes only; yours alone), `work/` where the page starts, `run/` what `up` started, `logs/` what each printed (`$SARATHI_STATE`); `run/` and `logs/` are yours alone, since Samay's page token appears in them |

Each sibling keeps its own data where it always has. Samay's schedules
are still in `~/.samay`, Prahari's watches in `~/.prahari`, and Setu's sign-ins are still where Setu put
them. Sarathi starts the pieces; it doesn't move their files.

## The source

```
src/sarathi/
  siblings.py   which pieces exist, where each is found, and what its
                status --json says, read by format  (notes/01); Sparsh,
                the phone  (notes/07)
  config.py     sarathi.toml and secrets.env: read, checked, written  (notes/02);
                each table by its project's name, old names still read  (notes/09);
                [house], every page on the home network, links by its
                name; Yantra's page's token, made once  (notes/23);
                [model] fallback and [prahari] see_model, passed to every
                piece as YANTRA_FALLBACK and PRAHARI_SEE_MODEL
  first_run.py  sarathi init: which model answers, asked once  (notes/02)
  services.py   sarathi up / down: start Samay and the page, know
                which are ours  (notes/02); and the pages  (notes/06);
                each line by its project's name  (notes/09); ntfy before
                Dvara, for notices on phones  (notes/15); Prahari beside
                the clock, wired to the door, the owner's alone  (notes/26);
                Vidhi, its folder in every container  (notes/35)
  podman.py     the same on the podman road: the image, the Quadlet
                units, systemd  (notes/03); Dvara's unit  (notes/04);
                its streamed window, and the image's browser  (notes/05);
                the firewall named when phones are to reach it  (notes/11);
                ntfy's own container  (notes/15); sarathi-adb, this
                computer's adb lent to the containers by a file  (notes/20);
                a second PublishPort on the house address for every
                page, and the firewall line naming them  (notes/23); the
                image's voices, [dvara] voices, said after a build  (notes/30, notes/31);
                each checkout's version and commit as the image's label,
                and a VERSION file in each project for its --version  (notes/32)
  usage.py      sarathi usage: every program's model turns (Yantra's
                usage file) beside Smritikosh's own calls, by day; a day
                against [usage] day_usd / day_minutes, the Model use today
                card  (notes/38)
  tidy.py       sarathi tidy: reminders long past and watches forgotten,
                listed, removed on a yes, written down first  (notes/43)
  rollback.py   sarathi rollback: the image before this one swapped in, what
                changes by commit, and why not past memory's new tables  (notes/42)
  drill.py      sarathi backup drill: the newest backup opened in a throwaway
                folder and its memories restored into a throwaway database,
                counted, both removed (notes/37)
  doctor.py     sarathi doctor: what's wrong, green / amber / red, each
                with its fix, from each sibling's own status, what `up`
                started, the image's age, the firewall, the disk, last
                night's backup and the last drill, memories that fell away,
                watches Prahari paused by itself; the house's day against
                [usage] (notes/38); the containers' host address moved
                (notes/39); the home page's
                Settings → Check asks the same  (notes/28, notes/36)
  backup.py     sarathi backup / restore: each program asked what it keeps,
                one file sealed to a key only your passphrase opens, SQLite
                copied whole, Smritikosh's pg_dump and its Neo4j and
                MongoDB folders (stopped, copied, started); restore under this
                home, what was there moved aside; the Backups card and
                Samay's backup road  (notes/29)
  version.py    sarathi version: each project's version (the day of its
                last commit and that day's count) and commit running, the
                image's label against each checkout now, the newer
                commits by name; `sarathi
                --version`; the footer's line and the Version card in
                Settings → Check  (notes/32)
  door.py       sarathi dvara: dvara turned on, its tokens, starter files,
                and who messaged unlisted  (notes/04); --voices, Piper's
                voices fetched here on plain programs  (notes/31)
  phone.py      sarathi phone: [phone] on, paired and reached over Wi-Fi
                through the Sparsh found  (notes/08); its screen while an
                agent works it, --awake  (notes/10); `tcpip`, Wi-Fi turned
                on from the cable and the address saved  (notes/17); an
                iPhone's WebDriverAgent, `iphone`, beside the Android, the
                plugged-in one used  (notes/19, notes/20); several by name,
                `add`, `remove`, `list`  (notes/25)
  home.py       sarathi home: one page linking every program's page, each
                with its status and its key; static/ is that page  (notes/06);
                the Kept tests card: Yantra's last.json, and Samay asked
                for its tests road once  (notes/27);
                the phone's card, which opens Yantra's page  (notes/07); the
                chat, passed through to Dvara's web channel as you  (notes/12),
                ▶ Listen, an answer read aloud through it  (notes/30),
                showing each step and the answer as it comes, md.js for
                the answers, skills to keep  (notes/18),
                or as the person signed in  (notes/14); My accounts and
                Notices on this device, for each person  (notes/15);
                Settings, routes owner-only  (notes/16); the chat as
                the page, House and Settings behind icons  (notes/22);
                app.js, sw.js and the manifest: the page installed as an
                app, notices with it closed, nothing kept  (notes/44);
                the list of conversations beside the chat, rename and
                pin, the bell's notices  (notes/33); the menu, the
                colours, the icons and the fonts  (notes/45);
                each card linked by the name the page was opened at, and
                Yantra's with its token  (notes/23)
  editing.py    every settings file from the page: each program checks
                and writes its own (dvara settings, setu config / site
                file), sarathi.toml and secrets.env here  (notes/16);
                the phone card's steps, Sparsh's own, run here  (notes/17);
                Prahari's site floors, asked of its running API
  people.py     the people in the house signing in to the home page: an
                invite that works once, a password, a session per device,
                each one an id in Dvara's actors file  (notes/14)
  smritikosh.py sarathi smritikosh: Smritikosh set up and switched to, an
                account and key for you and for each person behind Dvara;
                --full, Neo4j, MongoDB, Redis; its dashboard built and
                started; its line in status, its card on the home page  (notes/13)
  Containerfile one image, every program, a browser and bubblewrap  (notes/05)
  cli.py        sarathi init | dvara | phone | smritikosh | road | image | rollback | up | down |
                status [--json] | doctor | version | backup [list|delete|set|drill] |
                restore | usage | host-address | home | invite | people
tests/
  test_status.py  test_config.py  test_up.py  test_podman.py  test_door.py  test_home.py
  test_pages_up.py  test_phone.py  test_phones_named.py  test_names.py  test_smritikosh.py  test_people.py
  test_house.py  test_prahari.py  test_doctor.py  test_backup.py  test_version.py
  test_drill.py  test_usage.py  test_house_day.py  test_rollback.py
  test_tidy.py
```

## Status

Finding the pieces, the settings, starting them as plain processes or
as Podman containers, and the household road (dvara on Telegram, wired
to Samay) are all built, with a browser and bubblewrap inside the
containers. `sarathi up` also starts Setu's page, Dvara's owner page and
the home page that links every program's page, with a chat to your
agents through Dvara where a schedule's answers wait for you, and a
sign-in for each person in the house to a chat of their own
([notes/14](notes/14-everyone-in-the-house.md); run as plain programs). Sparsh is found, its
phones are said, and Yantra's page and Dvara are handed it; inside
the containers the phone is reached over Wi-Fi (`sarathi phone`), tried
against the emulator and a real Nexus 6P on Android 8.1, a schedule's
locked phone asked about on Telegram and worked once unlocked
([notes/10](notes/10-a-real-phone.md)). An iPhone is given out the same
way, through its WebDriverAgent, and read from inside a container on a
real iPhone 17, where a task asked of Yantra and the same from Telegram
through Dvara both worked ([notes/19](notes/19-an-iphone-too.md)). Smritikosh is set up by one
command and switched on and off from it or the home page, with an
account of its own for each person behind Dvara, Neo4j, MongoDB and Redis
with `--full`, and its own dashboard built and started beside it; run on
plain programs, written and tested for Podman
([notes/13](notes/13-a-memory-by-meaning.md)). With `[dvara] ntfy`, notices
reach phones through ntfy in the house, and each person opens their own
Setu page from the home page ([notes/15](notes/15-notices-on-a-phone.md));
ntfy's own image was run, and the rest is written and tested, not yet
run on Sarathi's roads. The home page as an app, and its notices through
Google's push server, were run in real Chrome on a scratch house; no phone
or other browser has been tried ([notes/44](notes/44-the-page-as-an-app.md)). Every settings file is changed from the home page,
each checked by its own program ([notes/16](notes/16-every-setting-from-the-page.md)),
and the phone is reached again from the page after it restarts, run on
a real Nexus 6P ([notes/17](notes/17-the-phone-from-the-page.md)).
`sarathi backup` and `restore` were run end to end on a house made by
hand: restored into an empty home, memories brought back into a database
that had been deleted, and a night's backup made by Samay's backup road
([notes/29](notes/29-the-house-in-one-file.md)). An answer read aloud was
played on a scratch home page in Chrome, its microphone fed a recorded
question, and the image's Piper step run in a container from the current
image ([notes/30](notes/30-answers-read-aloud.md)).

## Tests

```bash
uv run pytest -q
```

## License

Apache-2.0
