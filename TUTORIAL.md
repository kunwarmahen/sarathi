# Tutorial — your own helper, set up in an afternoon

This is for someone who wants a helper on their own computer: one that
can read their email, look at their home, do things later on a schedule,
and remember what they told it. You don't need to know how any of it
works inside. You need a terminal, and about an hour.

If you'd rather understand the parts and wire them yourself, Yantra's
tutorial does that by hand (its §24). This one uses Sarathi to do it for
you.

---

*In a hurry? [The quick start](QUICKSTART.md) is one page: a helper that
answers, and nothing optional.*

## What you're setting up

Nine small programs, each with one job. You'll use three of them today:

```
   you, in a browser
          │
          ▼
   ┌──────────────┐   reads your mail,     ┌──────────────┐
   │  Yantra's    │   your home ────────▶  │    Setu      │──▶ Gmail,
   │  page        │                        │ (your keys)  │    Home Assistant
   │ (the helper) │                        └──────────────┘
   └──────┬───────┘
          │ "do this every morning"
          ▼
   ┌──────────────┐   at 8:00, asks Yantra to do it,
   │ Samay's      │   and writes down what came back
   │ clock        │
   └──────────────┘

   Sarathi: finds all of these, starts them in the right order,
            and stops them again.
```

| Name | What it is |
|---|---|
| **Yantra** | the helper itself, and the page you talk to it on |
| **Setu** | keeps your sign-ins (Gmail, Home Assistant, …). The helper can *use* an account, but never *sees* its key |
| **Samay** | a clock: "every morning at 8, check my mail" keeps happening while you're away |
| **Sarathi** | the one you install and run: it starts the others for you |

(Dvara, for your helper on your phone and for your family over
Telegram, is Step 6, when you want it. Sparsh, which lets the helper
work an Android phone plugged into this computer, is optional: install
it (its SETUP.md) and Sarathi finds it, and Yantra's page gets a phone
panel. `sarathi phone` turns it on for Dvara too, and gives your phones
a page of their own (Sparsh's, on the home page, **House → Phones**), and on the
containers' road it reaches the phone over Wi-Fi. Smritikosh, a memory
that finds things by meaning, is optional too: Step 7, when the helper
starts forgetting things you told it. And Prahari, which tells you when
something happens — a price drops, a mail comes, Mum messages — is
Step 8. Step 9 keeps good answers as tests, so a new model can't quietly
break them. Step 10 sets up a morning brief. Step 11 keeps a copy of
everything, so a dead disk or a new computer is one command. Step 12
makes a Home Assistant Voice puck talk to your helper: Vaani. Step 13
is routines you draw once, which a schedule, a watch, a button or a chat
can start: Vidhi.)

---

## Step 0 · The first choice: whose model answers?

Everything the helper says comes from a **language model**. You have
two choices, and both are fine:

| | **A model on your own computer** | **A model in the cloud** |
|---|---|---|
| Through | Ollama, a free program | Anthropic or OpenAI, with an account |
| Costs | nothing per question | a little per question |
| Your words go | nowhere: they stay on your machine | to the company running the model |
| Needs | a decent graphics card, or patience | an API key (a long password from their website) |
| Quality | good for everyday tasks | the best available |

**If you choose your own computer**, install Ollama
([ollama.com](https://ollama.com)) and pull a model before going on:

```bash
ollama pull qwen3.8:latest
```

**If you choose the cloud**, make an API key on the company's website
and keep it to hand. You'll paste it once, into a hidden prompt.

---

## Step 1 · Get the programs

Sarathi expects the projects to sit side by side in one folder:

```bash
mkdir -p ~/agent && cd ~/agent
for p in yantra setu samay sarathi; do
    git clone https://github.com/kunwarmahen/$p
done

(cd yantra  && uv sync --extra web)     # the page needs its web extra
(cd setu    && uv sync --all-packages)
(cd samay   && uv sync)
(cd sarathi && uv sync)
```

(`uv` is a tool that installs Python programs; if you don't have it:
`curl -LsSf https://astral.sh/uv/install.sh | sh`.)

From here on, `sarathi` means `~/agent/sarathi/.venv/bin/sarathi`. Add an
alias so you can type it short:

```bash
alias sarathi=~/agent/sarathi/.venv/bin/sarathi
```

Check what it can see:

```bash
sarathi status
```

```
yantra      ~/agent/yantra/.venv/bin/yantra  (beside)
            the machine: the agent itself
setu        ~/agent/setu/.venv/bin/setu  (beside)
            the bridge: your accounts, signed in once
            no accounts connected (connect one: setu connect gmail)
samay       ~/agent/samay/.venv/bin/samay  (beside)
            work done later, with receipts
            not running (start it: samay serve); schedules: 0 active, 0 paused
dvara       not found (optional) -- install it, or set SARATHI_DVARA=/path/to/dvara
            many people and agents behind one service
smritikosh  not found (optional) -- install it, or set SARATHI_SMRITIKOSH=/path/to/smritikosh-mcp
            a memory store (Yantra keeps its own without it)

memory: the built-in file (local); `sarathi smritikosh` switches to Smritikosh
```

Each line says **where** it found a program and **how** (`beside` means
"in the folder next to Sarathi"). The line under it is that program
describing itself. "not found (optional)" is fine. The last line says
where the helper keeps what it remembers about you (Step 7).

> **Something says "not found" that isn't optional?** The line tells you
> the fix: install it beside the others, or point Sarathi at it with the
> variable it names.

---

## Step 2 · Connect an account

The helper is more useful when it can see something of yours. Gmail is
the usual first one.

Google asks every program that reads Gmail to have its own "sign-in
client", so the first time there's a one-off step of about ten minutes:
making yours in Google's console. Setu's README walks through it
([*Make your own Google sign-in client*](https://github.com/kunwarmahen/setu#2-make-your-own-google-sign-in-client)).
It ends with a file, `client_secret.json`. Tell Setu where it is, once,
then connect:

```bash
setu=~/agent/setu/.venv/bin/setu
$setu config client-file ~/.config/setu/client_secret.json
$setu connect gmail
```

A browser opens on Google's sign-in page. Sign in and allow it. Setu
asks for **Read only** unless you say otherwise, so the helper can search
and read your mail but not send or delete anything, and Google itself
enforces that. Setu keeps the sign-in in a file only you can read. The
helper only ever sees the email text, never the key.

Setu's README lists the other accounts (Home Assistant, and sites like
Amazon through a browser) and what each level allows.

`sarathi status` now says `1 account connected: gmail:…`.

**One week later, Gmail may stop.** Google expires the sign-in of an app
still in *Testing* every seven days. In its last three days, `sarathi
doctor` (and Settings → Check) warns you with the day it ends, so you can
sign in again before it does. If it ends anyway, you'll see it in `sarathi status`
(`SIGN-IN EXPIRED, sign in again: setu connect gmail --as personal`), in
`setu list`, and from the helper itself when you ask about mail. Run that
command (away from the computer: **My accounts** on the home page, then
**Sign in again** on Gmail's card, or `/connect gmail as personal` to the
bot), and the helper has Gmail again on your next message; nothing
needs restarting, containers included. To stop it happening, publish your
Google app once (Setu's README, *Testing mode signs you out weekly*), then
tell Setu with `setu config google-published on` so the warning stops.

**An MCP server of your own** (optional). If you have a server that
speaks MCP (a docs or notes server, a tool someone gave you an address
for), add it to Setu once. Every road then has it: Yantra's page
(within ten seconds, nothing restarted), Telegram and the home page's
chat, containers included. The server
needs one of three things, and it tells Setu which:

* **Nothing.** Give the address:

  ```bash
  $setu connect --server https://example.com/mcp --id docs
  #   connected docs:personal (example.com/mcp) -- All its tools, 6 tools
  ```

  `--id docs` is the name the helper uses for it. Pages and cards show
  the server's own name for itself; to show your own instead, add
  `--name "Team docs"`.

* **A token** (an API key from the server's own settings). If you leave
  it out, the server answers *"asks for a token (HTTP 401); add one with
  --ask-token"*. Add `--ask-token`, and Setu asks for it:

  ```bash
  $setu connect --server https://example.com/mcp --id docs --ask-token
  #   the server's token (not shown):        <- paste it and press Enter
  ```

  You paste it once, here, at your own computer. It's hidden as you
  paste, never goes on the command line, and is kept in Setu's vault.
  The helper in the containers never needs it: Setu adds it to each
  request on its way to the server. If the server wants the token in
  some other header, add `--header X-API-Key` (or the name its docs give).

* **Its own sign-in page** (Linear, Notion, Robinhood and other online
  services). Give the address with no token. A browser opens on the
  service's sign-in, as it did for Gmail. Sign in there, and Setu keeps
  the sign-in and renews it:

  ```bash
  $setu connect --server https://mcp.notion.com/mcp --id notion
  #   https://mcp.notion.com/mcp signs in on its own page. A browser window is opening: ...
  #   connected notion:personal (mcp.notion.com/mcp) -- All its tools, 65 tools
  #     36 of them only read (they may run unasked); the rest are asked about. ...
  ```

  If you are already signed in to the service in that browser, it may
  skip the password and go straight to its own **Allow** page: finish
  that, and the terminal says *connected* by itself. Nothing to copy.
  For an account that can spend money (a trading app), choose *Only its
  reading tools* when Setu asks.

  **From your phone instead:** send `/connect server
  https://mcp.notion.com/mcp notion` to the bot. With `[house]` or a
  window address set, its link shows the service's sign-in page running
  on your computer, as Gmail's does (item 3 in Step 6). If the sign-in
  sends you to another app on the phone (Microsoft Authenticator, a mail
  with a code), the picture comes back when you return; if it shows a
  broken image instead, reload the page. Keep going (choose the
  workspace, **Allow access**) until the page says *Signed in*; the bot
  then says *connected*. The *I've signed in* button only checks: before
  the service has finished, it tells you what's left and closes nothing.

Or do any of these on Setu's page instead: **My accounts** on the home
page, then **Connect → Add a server**, with the address and (if it needs
one) the token in its box. *What agents call it* and *Shown as* there
are `--id` and `--name`.

---

## Step 3 · Tell Sarathi which model answers

```bash
sarathi init
```

**On your own computer** (choose 1). Sarathi asks Ollama which models
you've pulled and suggests one that can hold a conversation:

```
Which model should answer?
  1) one on this machine, through Ollama -- free, private, needs a GPU or patience
  2) Anthropic's, with an API key
  3) OpenAI's, with an API key
Choose 1, 2 or 3 [1]: 1
Pulled models that can talk:
  1) qwen3.8:latest
  2) gemma4:12b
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

The last question can wait: press Enter. Yantra's own file is all you
need to start, and Step 7 switches whenever you like.

**In the cloud** (choose 2 or 3). Paste your key when asked. Nothing
shows as you paste, which is on purpose:

```
Choose 1, 2 or 3 [1]: 2
ANTHROPIC_API_KEY (hidden as you type; Enter to skip):
wrote ~/.config/sarathi/sarathi.toml
  answering: anthropic, its default model
  ANTHROPIC_API_KEY saved to ~/.config/sarathi/secrets.env (readable only by you)
next: `sarathi up`
```

To choose a particular cloud model, run it as
`sarathi init --force --provider anthropic --model claude-sonnet-5-5`
instead, or edit the file afterwards.

What it wrote is a short file you can read and change at any time:

```toml
[model]
provider = "ollama"
model = "qwen3.8:latest"

[yantra]
port = 8321

[samay]
on = true
port = 8780

[run]
road = "process"

[memory]
via = "local"
```

(There are a few more tables, each with a comment saying what it does.)
Your key is **not** in it. It's in `secrets.env` beside it, so this file
is safe to show someone if you need help.

---

## Step 4 · Start it

```bash
sarathi up
```

```
samay      up at http://127.0.0.1:8780/#token=…  (pid 3324159)
yantra     up at http://127.0.0.1:8321/  (pid 3324163)
setu       up at http://127.0.0.1:8775/#token=…  (pid 3324170)
sarathi    up at http://127.0.0.1:8760/#token=…  (pid 3324178)
```

Now run `sarathi home` and open the link it prints. That's your home
page: open **Yantra** on it. That's the helper. (Its own address asks for
its key until a browser has opened it from there once.) Try:

* *"Anything from my accountant this week?"*
* *"Every weekday at 8, tell me if anything in my mail needs me."*

The second one is a schedule. The helper will say back *when* it will
run and *what* it will do, and wait for your yes before saving it. After
that, Samay's clock does it every weekday at 8, whether or not the page
is open. If a run needs your yes for something you didn't allow up
front (a schedule to turn a light off, say), it asks you on Telegram and
on the home page's chat, rather than giving up. Its own page lists
every schedule and every run. The `…` in the addresses above is each
page's key, hidden: `sarathi home` prints the one link that opens them
all.

When you're done:

```bash
sarathi down
```

```
samay      stopped  (pid 3324159)
yantra     stopped  (pid 3324163)
```

`sarathi status` shows, at the end, what `up` started and whether each
one is still running.

**One bookmark for all of it.** The `home` line above is a page that
links every other page: Yantra's, Samay's, Setu's (your accounts, who in
your household has their own page open, the catalog and Setu's
settings) and, once you turn Dvara on in Step 6,
Dvara's (your door: who's on it, every turn your agents took and how
each came in — Telegram, the web, a Samay schedule or the terminal —
their files and schedules, and the questions your agents are asking
you). `sarathi home` prints its
address with its key: open that and bookmark it. It shows whether each page is running and opens any of them already
signed in. Its **Memory** card says where the helper keeps what it
remembers about you, and once you've done Step 7 it switches between the
two.

**Give it an icon.** On that page, press your name at the foot of the
list, then **Install as an app**. In Chrome or Edge on this computer it
asks once and the page gets a window and an icon of its own. On a phone it
shows the steps: on an iPhone, Safari's Share → *Add to Home Screen*; on
Android, Chrome's ⋮ → *Add to Home screen*. An iPhone's new icon starts
signed out. Sign in once more there; if you run the house, open **Running
this house?** and paste the address `sarathi home` printed.

Once Dvara is on (Step 6), the page opens on a chat with the agents
behind Dvara, filling the window, with no Telegram needed. It looks like
the chat apps you know:

- **At the left, your conversations.** Every one you've had, newest
  first, under *Pinned*, *Today*, *Yesterday* and so on. The line under
  each says where it happened: This page, Telegram, Kitchen puck.
- **In the middle, the one you're in.** Your words on the right, the
  agent's answers on the left, the box to write in at the bottom.
- **New chat** at the top of the list starts a fresh conversation. The
  old one stays in the list, and if it was still answering, it goes on
  answering there (*working…*).
- **Notices**, the bell in the menu, holds what was sent to you without
  your asking: a schedule's answer (including schedules you make on
  Yantra's page), a watch going off, a sign-in that stopped working. Its
  number is what you haven't read yet, plus any question waiting for
  your yes. Read on one device, it's read on all of them.
- **The menu** at the far left (along the bottom on a phone) opens the
  rest: **Notices**, **House** (every program, and how it's doing), each
  program by what it does (**Schedules** is Samay, **Accounts** is Setu),
  and **Settings**. **Your name** at its end has **Turned down** and **My
  accounts**. Escape brings you back to the chat, and a reload stays
  where you were.

The button at the top right of the list hides it, for a wider chat; ☰
brings it back. On a phone the list is hidden until you tap ☰, and goes
away once you pick something. When an agent wants a yes, a card with
**Yes** and **No** appears just above the box. If it's asking only
because the agent read something you didn't write (a page, an email),
there's a third button, **Yes to all for this task**: the rest of that
job's questions like it are then not asked, unless the agent reads
something new. A purchase is still asked every time. Opening a web
address after such a read can ask too: when a page says *"open page 2 with
your name filled in"* and the agent builds that address, the card says
the address *isn't one it showed or you wrote*, because what's in it
could carry your words out. Links the page itself gave still open
without asking. The same button
is on a card for a job that stopped and waited for you (*stopped and is
waiting for your yes*), when everything it waits on was asked for that
reason.

**Asked too often?** Three places to look
([notes/34](notes/34-never-asked-means-it.md)). Open **Settings** from
the menu at the left.

1. **The Sarathi tab → the Dvara card → Let "Never asked" work.** It's
   a tick box under *Notices on phones*. Until it's ticked, Dvara asks
   before every change, whatever steps 2 and 3 say. Tick it, press
   **Save**, then **Apply: start everything again** at the top. Saving
   alone does nothing yet: the switch is part of how Dvara is started,
   so it takes effect only once Dvara starts again.
2. **The People tab → your card → Change → Asking before changes**:
   *Never asked*. Someone left at *Not set* is asked.
3. **The same form → Sources they trust**: `samay, homeassistant-home`.
   Reading your own schedules or lights then asks nothing new. Never put
   your mail here.

Steps 2 and 3 (and an agent's own *Asking before changes* under
**Agents**) take effect from your next message, with no restart.

**The names in step 3 must be exact.** Each is a server's name: the part
between `mcp__` and the next `__` in a tool's full name, which an
answer's **Steps** shows (`mcp__homeassistant-home__call_service` is
`homeassistant-home`). A near miss like `homeassistant` isn't an error.
It just matches nothing, and you're still asked.

**To check step 1 took effect**, on the Podman road:

```bash
systemctl --user cat sarathi-dvara | grep -o -- "--ask --yolo"
```

or, with plain programs, `pgrep -af "dvara .*--yolo"`. Nothing printed
means Dvara is still running as it was: press **Apply**.

Give it a job of a few steps and watch: each step shows as a line while
it runs, then the answer appears as it's written. The **+** beside the
box asks without typing: **Skills** (what your agent has learned, and
anything it offers to keep), **Learn this**, **Teach…**, **Tools** (what
it could use on your last message), **Schedules**, **Memory**, **Turned
down…**, **Phone screen** (if the phone is yours: its screen now, and
what was last done on it), **Check what's mine** and **Conversations**.
Or type `/` and the same list pops up and narrows as you type: pick
one with the arrows and Enter. After a job of four steps or more, an
agent whose package has skills may offer to keep how it was done. Press
**Keep** and next time it's one step, for you only. For a shorter job,
press **Learn this** after it to ask for the same offer. An offer after a
job on Telegram or at the puck comes under **Notices** instead (and to your
phone's ntfy app, if you set it up), with **Keep** and **Not now** there
too.

**Finding an old conversation.** Every conversation you have with your
agents is kept by itself as you talk. You don't have to save anything,
and nobody else in the house can see yours. They're all in the list at
the left. Type a word you remember, like *boiler*, into the search box
at the top of the list, and it shrinks to the conversations that say it,
with the word marked. A number only a tool saw (a tracking number from an
order page) is found too, under the others, marked *in what a tool
returned:*. Tap one and it opens in the middle to read. To
carry it on, just write below it: it stays as you were reading it, with
its tools folded and its answers' lists and tables kept. Each
conversation is a chat of its own, like in ChatGPT. Ask something long,
press **New chat** and ask something else while the first is still
being answered: both get answered. The one still going says *working…*
in the list, and its answer is there when you open it. Your words only
ever go into the conversation you wrote them in. (With a model on this
computer, two answers come at the same time only when it has room for
two; otherwise the second waits for the model, not for the other
conversation.) On Telegram, do the same by replying (swipe, or
long-press and *Reply*) to any answer from the conversation you want.
The answer starts *"Back in: …"*, and `/chats` there has a button for
each conversation. Or give Telegram a sidebar like the page's: in
@BotFather, open your bot's settings and turn on its topics mode, then
start a topic in the bot's chat for each thing you're working on. Each
topic is its own conversation, answered inside it, and two can answer at
once. On an iPhone, start each topic with the + button: a thread made by
typing in the bot's *New Chat* view may be one Telegram won't let the
bot answer inside (it then says so, and answers in the chat). If that
happens, turn topics mode off again. If it began on
Telegram, it stays open there too: what you say in either place carries
on the same conversation. You don't need to reload the page: a
conversation on Telegram or at the puck shows in the list within about
20 seconds, and one you have open grows as it goes on. A voice note
shows as 🎤 with the words that were heard, in the conversation and as
its name in the list.

The **⋯** on each conversation in the list (it shows when you point at
one) does the rest:

- **Rename** gives it a name of your own: type, then Enter. Clear the
  name to get its first words back.
- **Pin to top** keeps it above the newest, under *Pinned*.
- **Save as PDF** opens your browser's print window with just that
  conversation laid out; pick *Save as PDF* as the printer.
- **Download** saves it as a Markdown file, which any notes app opens.
- **Send…** (on a phone) opens the phone's share sheet: WhatsApp, email
  and so on.
- **Delete** removes it for good, after asking once. The one you're in
  now can't be deleted: press **New chat** first.

What a shared copy holds: your words, the agent's answers, and the
names of the tools it used. What a tool read (an email, a page, a file)
is left out. An answer that repeated something private still says it,
so read it before you send it.

The same works by typing: `/chats boiler` finds, `/chats 2` goes back
into the second, `/chats export 2` sends it to you as a file,
`/chats delete 2` deletes it, and `/keep test` keeps a good answer as
a test (Step 9). `/new` starts over, like **New chat**: the chat window
clears, and what you said before is in the list. Deleting clears your
history. Dvara keeps its own copy of the chat window's lines until they age
out, and the owner's record of what each message cost (`dvara runs`)
keeps them too; that is on purpose, so the owner's record stays whole.

**Teaching it a job, one step at a time.** There are two ways. Pick the
one you'll actually do:

| | `/learn start …`: you **tell** | `/learn watch …`: you **show** |
|---|---|---|
| Who touches the phone | **the agent**; you don't | **you**; the agent doesn't |
| What you send | each step, as a message ("open Coinbase", "tap Portfolio") | **next**, after you've done each step yourself |
| What the agent does | carries out that one step, says what's on the screen, asks what's next | looks at what changed and says what it thinks you did ("I think you opened Coinbase"); you correct it if it's wrong |
| Good for | jobs you can describe in words | jobs easier to do than to describe |

```text
/learn start send a WhatsApp message           /learn watch check my Coinbase portfolio value
open WhatsApp                                  (you open Coinbase)              next
tap Mom                                        (you tap to your portfolio)      next
/learn done      then Keep                     /learn done      then Keep
```

Or press **+** beside the box, then **Teach…**: pick *Tell it*
or *Show it*, write what the job is for, and press Start. It sends the
same words for you. While the lesson is open, a bar above the box
shows how far it got, with **Done** and **Stop**. It shows a lesson you
started on Telegram too.

A skill taught on one phone is written for both. It opens the app by
its name, not through the folder you tapped, and it says which phone
it was taught on, so a screen that looks different on the other phone
isn't a surprise.

Don't mix them up: a `start` lesson learns only the steps you *write*,
so steps you do on the phone by hand during it aren't seen and `/learn
done` finds nothing. If you'll touch the phone, use `watch`. `/learn
stop` (or `/learn clear`, or the bar's **Stop**) drops a lesson, and so
does New chat. Telegram takes the same
words.

**Fixing its mistakes.** The agent will sometimes get a step wrong.
In a `watch` lesson it only *guesses* what you did from the screen, and
an iPhone gives it nothing but two screens to compare. You fix it the
same way at every point, in your own words:

```mermaid
flowchart TD
    S["/learn start … (you tell)<br/>or /learn watch … (you show)"] --> STEP
    STEP["A step<br/>tell: you type it, the agent does it<br/>show: you do it, then send next"] --> SAYS["The agent says what happened<br/>(or what it thinks you did)"]
    SAYS --> OK{"Right?"}
    OK -- yes --> MORE{"More steps?"}
    OK -- "no" --> FIX["Say so in your own words<br/>'No, I tapped Battery, not Wi-Fi'<br/>'That's wrong, go back'"]
    FIX --> MORE
    MORE -- yes --> STEP
    MORE -- "it's gone off the rails" --> STOP["/learn stop, then start again"]
    MORE -- "no, that's the job" --> DONE["/learn done:<br/>the skill is written and shown to you"]
    DONE --> READ{"Does it read right?"}
    READ -- yes --> KEEP["Keep"]
    READ -- "a step is wrong" --> EDIT["Edit it first (terminal: e, Yantra's page: the text box)<br/>or Not now, and teach it again"]
    KEEP --> NEXT["Next time it follows the skill"]
    NEXT -- "a step stopped working" --> UPD["It finishes another way<br/>and offers to update the skill"]
```

* **It guessed wrong** ("I think you typed 'uni'", when that word was
  already there): reply with what really happened, as your next
  message: *"No, I tapped the Google folder, then Gmail. 'uni' was
  already there."* Your correction becomes part of the lesson. The
  write-up reads your words next to the steps, so the skill follows what
  you said, not its guess. In a real lesson a correction like that one
  turned "clear the box" into "clear the box *only if* old text is in it".
* **It did the wrong thing, or more than you said** (a `start` lesson):
  *"That's wrong, go back"* or *"Stop, only do the step I say."* Steps it
  took back are left out of the skill.
* **It went quite wrong:** `/learn stop`, then start again. Nothing is kept.
* **Before saving**, read the skill it shows you. It comes with **Keep** and **Not now**; if a step is wrong, press **Not now** and teach it again.
* **After saving**, write `/skills forget NAME` if it was wrong after all (**Skills** lists yours). If a step stops working later, the agent finishes another way and offers to update the skill, with **Keep** and **Not now**.
* A Send, a Pay or a password still waits for your yes every time the skill runs.


On a phone, the chat takes the whole screen; the icons sit at the top.

To show it something, press the paperclip beside **Send** and pick a
photo or a file (a receipt, a letter from school), then ask about it.
It's kept in your folder with that agent, under `from-you/`, and the
agent can read it again later. A picture is looked at only by a model
that can see (most new local ones can; `ollama show MODEL` lists
"vision"). Otherwise the agent says it can't look. On Telegram, just send
the photo or file to the bot, with your question as its caption.

Voice notes work too: on Telegram, hold the microphone and talk; on the
home page, press 🎤, talk, press it again, then **Send**. It's turned
into words first. If you run a Whisper on this computer (Home
Assistant's voice setup often has one, `faster-whisper-server`), tell
Dvara where it is and it's used first, faster and more exact:
`sarathi dvara --whisper http://127.0.0.1:11435` (or **Settings →
Sarathi → Whisper, for voice notes**), then `sarathi down && sarathi up`.
Otherwise a local model that can hear does it (Dvara picks the smallest
one in Ollama that lists "audio", such as `gemma4:e4b`; `ollama pull
gemma4:e4b` if you have none). On Telegram the answer starts with *I heard: "…"*; on the
home page the words show on your own message, 🎤 *"…"*, a moment after you send it. Either
way you can see if a name was misheard. Your phone's browser can't record from the home
page over plain `http://` (browsers allow the microphone only on this
computer or over https); Telegram has no such limit.

Talk to it and it talks back. After the written answer comes the same
answer read aloud: a voice note on Telegram, and on the home page it
plays by itself. Every answer on the home page also has **▶ Listen**,
for one you typed. The voice is made on this computer by Piper, a small
voice model (it's in the image on the Podman road; on plain programs,
`pipx install piper-tts` and a voice, as Dvara's TUTORIAL step 29
shows). Code, links and tables aren't read out, and a long answer stops
with "The rest is in the message." To hear every answer, and what's
sent to you unasked like the morning brief, send `/voice always`;
`/voice off` for never; `/voice` says which you have. One voice at a
time: an answer that comes while another is being read waits for it to
finish, ▶ on another answer stops the one reading, and a second tab of
the home page stops reading when this one starts.

**What did it just do?** Above each answer, every tool it used sits
folded (· web_fetch): tap one for what it was given and what came
back, as when you open the conversation again from the list. Under
every answer on the home page is a small
**Steps**. Open it to see each tool the agent used for that answer,
when, how long it waited for your yes and how long it ran, a line
of what came back, and any picture a tool returned (a screenshot of a
page, the phone's screen; tap it to see it whole). Its first line says
how long the answer took and how much of that was the model thinking
(*3 steps · 19s, 18.6s of it the model thinking*):

```
1 step · 19s · end_turn
1. web_fetch 18:37:08 · refused (unattended)
→ web_fetch was denied: this session runs unattended …
```

**File for a bug report** saves the whole turn as a file. It holds what
the tools read (a page, a mail), and says so at its top, so read it
before you send it anywhere. Everyone sees only their own answers'
steps. On Telegram, `/steps` says the same in words.

**In Hindi too (or another language).** Out of the box there's one
English voice. To have Hindi answers read in a Hindi voice, add one:

```
sarathi dvara --voices en_US-lessac-medium,hi_IN-pratham-medium
sarathi image && sarathi down && sarathi up     # containers; plain programs: just restart
```

(or **Settings → Sarathi → Dvara → Voices for answers read aloud**, then
the same `sarathi image` line). Now an answer written in Hindi is read by the Hindi voice
and an English one by the English voice, whoever asked. Hindi typed in
English letters (*"kal kya hai"*) is read by the Hindi voice too, its
numbers as Hindi says them (*9 baje* is *नौ बजे*, *3rd kist* is
*तीसरी किस्त*). An answer that mixes the two, an English line with a
Hindi sentence in it, is read sentence by sentence, each in its own
voice, in one voice note. For Spanish, add
`es_MX-claude-high` the same way (not `es_MX-ald-medium`: Piper can't
read that one's card, so Dvara leaves it out). Other voices are
listed at huggingface.co/rhasspy/piper-voices (`hi_IN-priyamvada-medium`
is a second Hindi one). Someone who wants every answer in one voice of
their own sends `/voice use 2`, or you pick it for them under **Their
voice** in Settings → People.

---

**Changing a setting later.** Everything you chose here, and everything
in the steps below, can be changed on the home page, under **Settings**
(**Settings**, in the menu):

* **People**: who may use your agents, which ones, their daily
  allowance, their accounts, their Telegram id.
* **Agents**: each agent's model, tools, memory, accounts and
  instructions. Add one from an example (**Add an agent**: a name, and
  which example to **Start from**); if you can't use it yet, **Let me
  use it** adds it to your own list. Or remove one. Tools are
  checkboxes: each says what it does and whether it *asks you first* or
  *runs unasked* (open a page in its own browser, remember things about
  you, your schedules, your phone...). Names no box stands for, like
  `amazon_*`, wait under **Advanced**. When the list is long, type in the
box above it (`phone`, say) and only the matching boxes stay. A box you
ticked stays ticked while it's hidden. Under each agent, *Skills its
  people kept* lists what each person's agent learned and how often it
  worked. One with a script has **Make it a tool**: its script runs once
  as a test, and it's kept (for that person only) if the test passes.
  Then the agent does that job in one step. **Stop using as a tool**
  takes it back: the skill stays, as steps the agent reads.
* **Rules**: standing answers for a tool (always allow, always ask,
  never), so you're not asked the same thing twice. One thing no rule
  answers: once a turn has read an email, a page or anything a
  connection returned, a change after it is always put to you, with what
  was read on the card's first line. A line in an email can't give your
  agent orders. A rule with an **Until** day stops answering after that
  day, and you're asked again. To see every standing yes in the house
  together (rules, each person's rung, what each schedule and watch may
  use, and how often each was used), open Dvara's page from *House*
  and scroll to *Who may do what unasked*, or type `dvara grants`.
* **Accounts**: Setu's settings, and the rules of each site you added.
* **Sarathi**: the model (and *When it doesn't answer*, a model standing
  by), Dvara and its bot, notices on phones, your phone, the model that
  looks at camera pictures, ports.
* **Keys**: a cloud key or the bot's token, typed in once and never
  shown back.

Each program checks a change before it's saved and keeps the file
before as a backup, so a mistake is refused, not saved. People, agents
and rules take effect from the next message. A change under Sarathi or
Keys shows **Apply**, which starts everything again with it (about a
minute). Each tab also has **Edit as text**, for the file itself.

## Step 5 (optional) · Plain programs, or containers

Sarathi runs everything two ways, and you can switch back and forth.
Everything in this tutorial works either way, with the same accounts,
schedules and memories.

**Plain programs (what you have now).** `sarathi up` starts the
programs from your terminal session, using your own Chrome and your
own bubblewrap (`sudo apt install bubblewrap` if `setu status` says
connectors aren't walled off). Nothing to build, and a `git pull` in a
project folder is picked up at the next `sarathi up`. But when the
computer restarts they're gone until you run it again, and that
includes Samay, so a schedule set for 8:00 won't run if the machine
rebooted at 7:00.

**Containers.** If you have **Podman** (a program for containers),
Sarathi can run them as containers your computer keeps running:
restarted if they crash, started again when you log in.

```bash
sarathi road podman               # use containers from now on
sarathi image                     # builds the container image (a few minutes, ~2.6 GB)
sarathi up
```

```
units rewritten from sarathi.toml
samay      up at http://127.0.0.1:8780/#token=…  (unit sarathi-samay)
yantra     up at http://127.0.0.1:8321/  (unit sarathi-yantra)
```

Same page, same accounts, same schedules, same memories: the containers
use your files where they already are.

Four things to know on this road:

* **On your own computer's model:** Ollama has to accept connections
  from the containers. Start it with `OLLAMA_HOST=0.0.0.0 ollama serve`
  (or set that in its service settings). The containers find this
  computer by its address on your network, which Sarathi works out each
  time one starts, so a new address from your router doesn't cut them
  off. `sarathi up` prints it (*host  the containers reach this computer
  at 192.168.1.44*). If it moves while they run, Check says so in red,
  with **Start everything again**.
* **Your Yantra `.env` stays behind.** The containers are built from
  what's committed, and `.env` never is. A setting you put there, like
  `OLLAMA_CONTEXT_WINDOW=64000` for a 64k model, goes in `sarathi.toml`
  instead, as `context_window = 64000` under `[model]`.
* **In the cloud:** the key has to be in `secrets.env` (Step 3 puts it
  there). A key you typed into your terminal another way won't reach
  the containers, so Sarathi refuses to start without it rather than
  start a helper that can't answer.
* **Accounts that need a browser** (Amazon, X) work here too: the image
  has its own Chrome. If `up` says your computer's Chrome is newer than
  the image's, run `sarathi image` again; Chrome won't open a sign-in a
  newer Chrome saved.

`sarathi down` stops them, and they come back at your next login. To stop
that too: `sarathi down --remove`.

When the projects get an update (`git pull` in their folders), run
`sarathi image` again and then `sarathi up`: it restarts whatever runs an
older image or older settings, and leaves the rest alone.

If the update made something worse, `sarathi rollback` puts the image
before it back, and `sarathi rollback` again returns to the new one.
`sarathi rollback --show` only says what would change.

**Back to plain programs** any time:

```bash
sarathi road process              # stops the containers and removes their units
sarathi up
```

`sarathi road` on its own says which way you're running.

---

## Step 6 (optional) · On your phone, and for your family

So far the helper lives on one page on your computer. **Dvara** (the
door) puts it on Telegram: you can ask it from your phone, and so can
the people you choose, each as themselves. Each person gets their own
conversations, their own spending limit, and, if you give them one,
their own accounts that they connect themselves. Nobody you didn't list
gets an answer at all.

**First, a bot.** In Telegram, talk to **@BotFather**, send `/newbot`,
and pick a name. It gives you a token (a long line like
`123456:AAE…`). Keep it like a password.

**Then:**

```bash
sarathi dvara
```

```
Which agent should a Telegram bot answer as? greeter
Your bot's token from BotFather (TELEGRAM_TOKEN; hidden as you type): ••••
Dvara is on in ~/.config/sarathi/sarathi.toml: port 8770, a Telegram bot answering as greeter
  made Dvara's own token (DVARA_TOKEN, in secrets.env)
  TELEGRAM_TOKEN saved to secrets.env (readable only by you)
  wrote ~/dvara/actors.toml: you, as the owner (your Telegram id still to add)
  copied dvara's example agents to ~/dvara/agents (greeter, minder, scribe): replace them with your own
```

`greeter` is a small example helper that only talks. It's there to
prove everything works. `minder` checks a web page for you, and can do
it on a schedule you say yes to in the chat. Your own helpers go in
`~/dvara/agents` later (dvara's tutorial shows how).

**Start it:**

```bash
sarathi down && sarathi up
```

```
samay      up at http://127.0.0.1:8780/#token=…
dvara      up on 8770 (no page here; yours is dvara-page, below)
yantra     up at http://127.0.0.1:8321/
```

`sarathi status` asks Dvara itself whether it's serving, so the
dvara line says `door serving …` once it's open, and `door not serving`
if it stopped.

**Let yourself in.** Message your bot. It won't answer yet: it doesn't
know who you are. Then:

```bash
sarathi status
```

```
  dvara      running on 8770 (no page here; yours is dvara-page, below)
         messaged the bot but not in the actors file (telegram id): 8675309
```

That number is you. Open the home page, go to **Settings → People**: the
number is listed under *Messaged your Telegram bot, but not on the
list*. Press **Change** on yourself (`owner`), put the number in
*Telegram ids*, and **Save**. Message the bot again: it answers. (No
restart needed; Dvara rereads its list. If you'd rather edit the file,
it's `~/dvara/actors.toml`, and **Edit as text** at the bottom of the
same tab shows it.)

**No phone handy?** Open the home page (the `sarathi` line `up`
printed). With Dvara on, it has a chat at the top: pick `greeter`, say
hello, and the answer appears a few seconds later. It's the same Dvara
with the same rules, but its own conversation: what you said on
Telegram doesn't carry over. If it says Dvara is running without its
web channel, run `sarathi down` and `sarathi up` (on the Podman road,
`sarathi image` first).

**Your own accounts from your phone.** In **Settings → People**, press
**Change** on yourself and pick *Accounts their agents use*:

* *This computer's accounts (yours)*: the phone and the page share one
  set of sign-ins. Also tick *They may connect and disconnect those from
  the chat*, or `/connect` from the chat answers that the owner looks
  after them, the same as it would for a guest.
* *Their own*: a separate folder, starting empty, that you connect from
  the chat. The safe way to try things first: nothing you do from the
  phone touches the accounts on your computer.

(In the file these are `setu = "~/.local/state/setu"` with `setu_manage =
true`, or `setu = true`.) **My accounts**, at the top of the home page,
opens Setu's page for your own accounts.

Then when Amazon asks for its password again (it does, for its orders
page, after a while), you send `/connect amazon` and sign in in the
window it streams to your phone. Tick *Keep me signed in* there; a
sign-in without it is asked for again sooner. `/lock` still belongs to
the computer, since a passphrase on that folder would lock the page out
too (dvara's note 27).

An agent reads Amazon only if its package asks for it. In **Settings →
Agents**, press **Change** on `minder` and add a line to *Accounts it
needs*:

```
amazon:read                    open, follow, scroll, search, a picture -- never a click or a purchase
```

(In its file, `~/dvara/agents/minder/agent.toml`, that's `needs =
["amazon:read"]` under `[connections]`.)

*A picture* is the site's screenshot: ask *"send me a screenshot of my
Amazon orders page"* and minder takes one, saved in your folder with it,
and the picture comes with its answer: in the chat here, drawn under the
words; on Telegram, as a photo. minder needs `send_file` under *Tools it
may use* for that (it has every tool unless you narrowed the list); a
picture from earlier it sends with `send_file`, which asks you first.

The need brings Amazon's tools with it; `[tools] allow` doesn't have to
name them. Your home works the same way: `needs = ["amazon:read",
"homeassistant:write"]` lets minder see your lights and switch one, and
switching asks you on Telegram first.

To let minder read **every** account you connect, now and later, put
`*:read` there instead of naming each one: `needs = ["*:read",
"homeassistant:write"]` reads Amazon, X, Gmail, Yahoo and whatever you
add next, and still switches lights. Without it, an account you didn't
name isn't minder's. minder is told so, and says so, rather than trying
your phone instead.

A webmail inbox like Yahoo's opens each message with a script, so
reading it takes one more line, in Setu's file for the site
(`~/.local/state/setu/sites/yahoo.toml`): `script_links = true` under
`[browser]`. With it, minder opens a message the way you would, and
still never presses a button that deletes, sends or moves one (Yantra's
note 128).

Then ask *"What were my last three Amazon orders? Just the titles and
the dates."*

**Try each piece from your phone.** Both ways of running (plain programs
or containers, Step 5) work for all of this. Say `minder` was the agent
you gave the bot:

1. **A schedule.** Send *"check whether example.com is up once an hour,
   and only tell me if it's down"*. It says back when it will run and
   asks if that's right. Say yes. A card arrives with two buttons:
   *New schedule … When: every hour … May use without asking:
   web_fetch*. Press approve. If a card ever comes before you've
   said yes, refuse it: the card is the real yes, and you can always
   ask again.
2. **A record.** Ask for the same with *"…and keep a record in
   uptime-log.txt"*. The card now also lists `write_file`. Later, ask
   *"what does my uptime log say?"*. Every run, and every chat you have
   with that agent, uses the same folder, so it finds the lines the
   schedule wrote. To see a run happen now instead of in an hour:
   `~/agent/samay/.venv/bin/samay run-now <id>` (the id is in the bot's
   answer, or in `samay list`; on containers,
   `podman exec sarathi-samay samay run-now <id>`).
   **A schedule that changes something** works the same way. Say *"turn
   off the stairs light in 5 minutes"* (with Home Assistant connected).
   The card should name the one switch it may use (*call_service — only
   with domain=switch, service=turn_off, entity_id=…*). If instead it says
   in capitals *NOTHING ALLOWED HERE CAN CHANGE ANYTHING*, approve anyway
   or refuse and ask again. Either way, at its time anything nobody
   allowed comes to you here as a Yes/No and waits 30 minutes; it never
   just fails quietly. A run that was refused something says so, with
   how to allow it next time.
3. **Gmail, connected from the chat.** Send `/connect gmail` (or, if
   you asked about mail first, press the **Connect gmail** button under
   the answer: it sends the same word). With `[house]` or a window
   address set (below), the link shows **Google's own sign-in page**,
   running in a browser on your computer, at your phone's size. Sign in
   there as with Amazon below: type in the box at the bottom, then Go.
   When you allow it, the page says *Signed in* and the bot says
   *connected*. Without either, the link is Google's own: sign in on
   your phone, and your phone then tries to open a page at
   `http://127.0.0.1:…` and **fails to load it. That's expected**: copy
   that page's whole address (it contains `code=…`) and send it to the
   bot. Telegram's own browser hides that address, so set `[house]`
   first if you use Telegram. It answers *connected*, and
   `/accounts` lists Gmail. `/disconnect gmail` takes it away again. If
   Gmail stops a week later (Google's limit while your app is in
   Testing), the bot says so when you ask about mail: send `/connect
   gmail` again, and your next message has it back.
4. **Amazon, through a window** (set up below). Send `/connect amazon`.
   The link shows Amazon's real sign-in page, live, at your phone's
   size. Type your email in the box at the bottom and press **Send**: it
   goes into the page's empty box by itself (tap a box on the picture
   first to type somewhere else). Then **Enter**, or just your
   keyboard's Go, which sends and presses Enter in one. The same for
   your password and any code Amazon texts you. Tapping a button on the
   picture (Continue, Sign in) always works too.
   When you're in, the page says so and the bot says *connected*.

If something doesn't answer, `sarathi status` says which piece stopped,
and the end of its log: `~/.local/share/sarathi/logs/door.log` for plain
programs, `journalctl --user -u sarathi-dvara -n 60` for containers.

**Adding someone else** is the same: they message the bot, their number
shows in **Settings → People**, and you press **Add as a new person**
(or **Add a person** for someone who'll only use the home page). Choose
their agents and a daily allowance. Pick *Their own* accounts and they can
connect their own Gmail from their phone by sending `/connect gmail` to
the bot. Their sign-ins are kept on your computer, in a folder of their
own, so you could read them. Tell them that.

**For a child, the quick way.** At the top of their **Change** form,
**Who they are** → *A child*, and Save. That's 7 am to 9 pm, 60 messages
and $1 a day, and every change their agent wants comes to you as a
question. The values show greyed in their boxes, marked *(the child's)*;
type in a box to change just that one (an earlier bedtime, say). *A
guest* is for a visitor: their agents can look things up and never
change anything, 30 messages and $0.25 a day.

**For a child, box by box.** The same form, three boxes besides the
allowance:

* **Hours their agents answer**: `07:00-21:00`, on their clock (see
  *Their time zone*, below). Outside them they're told *"I'm not answering now -- your hours
  here are 07:00-21:00"*, and a schedule of theirs set for 2 am doesn't
  run either.
* **Messages a day**: `40`, say. What they send that reaches an agent
  counts; schedules and words like `/memory` don't. On a local model
  money never runs out, so this is the limit that does.
* **Who says yes to changes**: pick yourself, and set *Asking before
  changes* to *Asked before anything changes*. When their agent wants to
  write a file, spend, or change something after reading an email, the
  question comes to **your** Telegram as *"For kid: …"*, with the
  buttons. They can't answer it, and if you don't, it's refused.

*Agents they may use* and *Accounts their agents use* are the other two
limits; give a child an agent made for them. **Sites and accounts they
may use** narrows those accounts to a few sites, by Setu's names
(`google, khanacademy`): their agents use only those, even of their own
sign-ins, and `/connect amazon` from them is refused. Blank is every one
their agents ask for.

**Answers read aloud**, on the same form, is for anyone: *When they sent
a voice note* (the usual), *Every answer* (someone who'd rather listen
than read, including a schedule's answer), or *Never*. **Their voice**
is whose: one of the voices this house has. They can change both
themselves with `/voice` and `/voice use`.

**Someone far away.** **Their time zone**, on the same form, is for a
person who isn't where this computer is: type `Europe/London` (the box
suggests every zone as you type). Their agent is told the time where
they are, a schedule of theirs "every day at 7" runs at 7 their time,
and their hours open and close on their clock. Blank is this
computer's. A name that isn't a zone is refused when you Save (Dvara's
notes/66).

**Things everyone should know.** **Settings → Household** is a short
list every agent is told, whoever it's talking to: the wifi, bin day,
where the spare key is. Type one and press **Keep for everyone**. From
your own chat, `/remember for everyone the bins go out Tuesday night`
does the same. When someone else in the house says it, it waits on
that tab (and comes to your chat) for you to **Keep** or not.
`/household` in any chat lists them. Everyone's own memories stay
theirs; this is only for what you'd put on the fridge.

**Amazon or X for them, too.** Those sites can't send a sign-in link;
they're signed in to in a browser on your computer. If you tell Dvara
where its pages can be reached, it sends the person a link that shows
that browser live on their phone, and they sign in by tapping and typing:

```bash
sarathi dvara --window-host <your computer's address>
sarathi up
```

Which address: if everyone is on your home Wi-Fi, your computer's
address there works (`hostname -I` shows it, often `192.168.…`), but
what they type travels as plain web traffic across your Wi-Fi. If you
use **Tailscale**, its address is the safe choice, encrypted and
reachable wherever they are.

The window uses port **8790** (`--window-port` changes it). With the
pages on, more ports open on that address: **8760**, the home page,
where the people in the house sign in (below); **8775**, Setu's page,
which a person reaches with `/accounts page`; and, on the Podman road,
**8791**, the window that page streams when they connect Amazon or X
from it. If your computer has a firewall, a phone gets nothing from
those ports, just a page that keeps loading. `sarathi up` notices ufw or
firewalld and prints the line that opens exactly those ports to your
network:

```text
firewall: ufw is on; if a phone can't open 192.168.1.44 on 8760, 8775, 8790, 8791, open them to your network (once is enough):
  sudo ufw allow from 192.168.1.0/24 to any port 8760,8775,8790,8791 proto tcp
```

Run that line yourself; Sarathi never changes your firewall. To close
them again: `sudo ufw delete allow from 192.168.1.0/24 to any port
8760,8775,8790,8791 proto tcp`.

Your computer runs
that browser, so it handles what they type, their password included:
offer it to people who already trust you with their agent.

**Everything, from any device at home.** The window address opens only
what a phone *needs*. To open every page from your phone or laptop
(Yantra's, Samay's, Dvara's, Smritikosh's dashboard), name your computer
in `~/.config/sarathi/sarathi.toml`:

```toml
[house]
name = "linux-al-ml-beast.local"   # your computer's name + ".local"
```

(`hostname` prints the first part. Or set it under **Settings → Every
page on your home network** on the home page.) If you reach home over a
VPN, use your router's name for the computer instead (ours:
`linux-al-ml-beast.singhs`): the `.local` name is only found on the
Wi-Fi itself, and a sign-in window's link that says it hangs on a phone
coming in through the VPN. Then:

```bash
sarathi down && sarathi up
```

Run `sarathi home`: with the page already running, it prints the link
*on your other devices*, `http://linux-al-ml-beast.local:8760/#token=…`.
Open that on your phone, once. Every
card on it now opens on your phone. The **Yantra** card carries Yantra's
own token, so open Yantra from there the first time on each device.
`sarathi up` prints a longer `ufw` line naming every page's port (8792
among them: the sign-in window for Yantra's page, so **connect** and
**Another site?** there work from your phone too); run it. Dvara's own port and Smritikosh's server and databases stay on this computer. If
your Android phone can't open `.local` names, use the computer's
address in place of the name, in the link and in `name`.

**A chat of their own, without Telegram.** Someone in the actors file
who doesn't use Telegram can talk to their agents on the home page, as
themselves. With the window address set (above), invite them:

```bash
sarathi invite priya
```

```
priya's link, for one device, within 48 hours:
  http://192.168.1.44:8760/#invite=priya.…
They open it and choose a password; after that they sign in with 'priya' and that password, and see their own chat only.
```

Send them that link however you like (a text message, say). It works
once: the phone that opens it first chooses a password, and from then
on they sign in with their name and that password. They see their own
chat and nothing else on the page. It runs with their allowance and
their agents, and you see on Dvara's page what they spent, not what they
said. The home page has a **People in the house** list (in **Settings**,
under its tabs) that does the
same with buttons: **Invite** shows the link, **Sign out everywhere**
signs them out on every device. Forgot their password? Invite them
again: the new link lets them choose a new one. `sarathi people` lists
who has signed in.

Signed in, they also see **My accounts**: press it and tap *Open my
accounts page* to see and connect their own accounts (Gmail, say). It
works once, on that phone, for ten minutes, the same as `/accounts page`
in a Telegram chat.

**Notices on this computer, with the page closed.** Open the home page on
the computer Sarathi runs on (`http://127.0.0.1:8760`), press **Notices**, open
**Notices on this device** and press **Turn on on this device**. Say yes
to the browser. *Notices will arrive here.* shows within a few seconds,
and from then on a schedule's answer does too, whether or not the page is
open. A question comes with its buttons. The browser itself must be
running. Press **Turn off on this device** to stop.

Your browser's maker (Google for Chrome, Mozilla for Firefox) passes the
notice on. It is encrypted for your browser, so they can see that one came
and not what it says.

On a phone at home the same place says *This address is plain http*:
browsers allow this only on https, or on the computer itself. The house
has no https address yet, so a phone uses ntfy, next.

**Notices on a phone, without Telegram.** What a schedule sends waits on
the home page until they open it. To have it show on their phone as
well, turn on ntfy, a small push server that runs in your house:

```bash
sarathi dvara --ntfy
sarathi down && sarathi up
```

On plain programs, install ntfy first (<https://docs.ntfy.sh/install/>);
the containers bring their own. Then, on each phone:

1. Install the free **ntfy** app.
2. Open the home page, signed in, and open **Notices on this device**.
   Tap *Open your notices in the ntfy app*. If that doesn't open it,
   press + in the app, turn on *Use another server*, and type the
   server and topic the page shows.
3. Ask for something on a schedule (*"in two minutes, tell me a joke"*),
   lock the phone, and wait. The notice arrives as *Your agents*, and
   tapping it opens the home page.
4. When the agent offers to keep a job as a skill, the notice has
   **Keep** and **Not now** under it. Press one right there; the answer
   is in the chat on the home page. A routine's question comes with its
   **Yes** and **No**, or its choices, the same way. On an iPhone, the
   buttons show when you long-press the notification; a notification
   with buttons doesn't open the home page when tapped, it opens the
   ntfy app, where the buttons are. A question that wants typed words
   can't be answered in ntfy: answer it on the home page or Telegram.

They hear notices while the phone can reach your house (home Wi-Fi).

**On an iPhone,** the app shows notices only when you open it, because
iOS lets an app wake only through Apple, and only the public ntfy.sh
server can ask Apple for that. On Sarathi's home page, under Settings,
tick **Wake iPhones through ntfy.sh** and press Apply. The iPhone's
address for your house must be the one ntfy is told: by default this
computer's name at home with port 8793 (as **Notices on this device**
shows it, like `http://linux-al-ml-beast.singhs:8793`). If a phone was
set up with the number instead (`http://192.168.1.44:8793`), type that
in **The address your phones subscribe with**. ntfy.sh learns only that
a notice came, never what it says; the iPhone then fetches the words
from your house. In the ntfy app, set **Settings → Default Server** to
that same address *before* you add your topic, and add the topic without
*Use another server*. If notices still come only when you refresh, delete
the app, reinstall it, set the Default Server first, then add the topic
again. Re-adding the topic alone may not be enough. In the settings file
it is one line, plus `ntfy_url` only for a phone that uses the number:

```toml
[dvara]
ntfy_upstream = "https://ntfy.sh"
# ntfy_url = "http://192.168.1.44:8793"
```

Or from the terminal, which writes the same lines and refuses a typo:

```
sarathi dvara --ntfy-upstream https://ntfy.sh
sarathi dvara --ntfy-url http://192.168.1.44:8793   # only for a phone set up with the number
```

`--ntfy-upstream ""` takes it off again.

Keep the topic private: whoever has it can read their notices. If
`sarathi up` prints a firewall line, it now includes ntfy's port, 8793.

**Two things that now happen by themselves.** Once a day Dvara checks
every sign-in, and if Google stopped one, the person whose account it is
gets a message saying so, with what to send to fix it. And when a
conversation goes quiet for half an hour, an agent that remembers sends
what it noticed about you (*"Lives in Raleigh"*), and keeps it only if
you press **Keep** under it (or answer `/remember 1`).

**Kept without asking, and told.** If your permissions are *Never
asked* (`yolo`), the agent can keep something you said without asking
first. On the home page the answer then shows a chip under it,
*🔖 Kept about you: Lives near RDU …*, with an **Undo** button that
forgets it (on Telegram it's a line, with the `/memory forget 1` that
does the same). When the chat goes quiet, the look back lists what it
already kept, rather than saying nothing.

**Keep it from the notice.** When the agent noticed something about you
(a look back after the chat went quiet, or after New chat), it comes
under **Notices** as a numbered list. On the home page you don't need to
type `/remember 1`: each fact has **Keep** and **No** beside it, and
**Keep all** / **None of these** when there are several. The agent's
answer (*Kept: …*) appears under the notice. On Telegram the notice
has the same buttons (**Keep 1**, **No 1**, … and **Keep all** /
**None of these**), and the answer comes into the chat. On your phone,
each fact comes as its own ntfy notification with **Keep**, **No** and
**Keep all** (an ntfy notification has room for three buttons). Only
the first one makes a sound, so three facts are one buzz, and you can
keep just the ones you want. A button pressed late never keeps the
wrong fact: if that one was already answered, it says so.

**Said no by mistake?** `/remember not 2` means "never offer that
again", and the numbers move as you keep things, so it's easy to turn
down the wrong one. Press **Turned down** under the chat: everything
you said no to, newest first, each with an **Undo**. Undo doesn't keep
it; it puts it back on your list, and `/remember` keeps it from there.
On Telegram it's `/remember declined`, then `/remember undo 1`.

**Pictures and PDFs on Telegram.** A picture your agent sends (a
screenshot, a chart) arrives as a photo in the chat, not a file to open;
several in one answer arrive as one album. `/file NAME` still sends the
original. To share a conversation from Telegram as something any phone
opens, send `/chats export 1 pdf` (the number from `/chats`): Dvara
prints it with the Chrome already in its image, so Hindi and emoji come
out right, and an answer's bold, lists and links print as they read,
not as asterisks.

To turn Dvara off again: `sarathi dvara --off`, then
`sarathi down && sarathi up`.

If another program on your computer already uses Dvara's port
(8770), `sarathi up` says so and names the setting:
`sarathi dvara --port 8771` (any free number), then `sarathi up`.

**Your helper on your phone itself.** With Sparsh installed (its
SETUP.md), the helper can work your Android phone: read a screen, tap,
type, and ask you before Send, Pay or Delete. The containers can't reach
a USB cable, so they reach the phone over your Wi-Fi.

1. Plug the phone into this computer with USB debugging on (allow it
   on the phone), and let it listen on Wi-Fi. One command finds its
   Wi-Fi address and saves it, on any Android:

   ```bash
   sarathi phone tcpip
   #   the phone listens over Wi-Fi at 192.168.1.160:5555
   #   the phone is on in ~/.config/sarathi/sarathi.toml, over Wi-Fi at 192.168.1.160:5555
   #   next: `sarathi down && sarathi up` (or just `sarathi up`)
   ```

   Or on the home page: **Settings → Sarathi → Your phone → Turn on
   Wi-Fi from the cable**, then **Apply**. The cable can come out
   afterwards. (No cable? Android 11 and later can pair instead:
   *Developer options → Wireless debugging → Pair device with pairing
   code*, then **Pair** on the same card, or `sarathi phone pair ADDRESS
   CODE` and `sarathi phone ADDRESS`.)

2. Restart, so the containers get the address:

   ```bash
   sarathi down && sarathi up
   ```

   It says what's still missing: *"nobody in ~/dvara/actors.toml has
   the phone yet"* (in **Settings → People**, **Change** on yourself,
   tick *Their agents may work the phone*, or, with several phones
   named, the boxes under *Their phones*), or *"minder, the
   agent on Telegram, can't use the phone: its [tools] … leaves out
   "mcp__sparsh__*""* (in **Settings → Agents**, **Change** on
   minder, tick *Your phone (Sparsh)* under *Tools it may use*). The restart matters: before it, the containers
   don't have this computer's key, and the phone asks *"Allow USB
   debugging?"* for a key you don't know. Say no to that one.

3. Try it from the computer, then from Telegram:

   ```bash
   podman exec sarathi-yantra yantra --prompt "On my phone, open Settings and tell me what the Battery row says."
   #   The Battery row in Settings says: "Battery — 98% - charging".
   ```

   Then send your bot the same question.

   Then one that stops for your yes: *"Call 555-0123 from my phone."*
   The bot sends a photo of your phone's screen with the Call button
   ringed in red, then one line (*"tap button "Call (dial)" … On the
   screen: field "555-0123""*) with **approve** and **refuse** under it.
   Press refuse. Nothing is dialled. For a tap only a picture can show,
   like a pin on a map, see Dvara's tutorial §18.

   Now see what happened on the phone. On the home page, **House →
   Sparsh → Open** opens Sparsh's page. Each phone has a card that
   says whether it answers (and if not, what to do). Under it is every
   step done on it, newest first, with who asked: the Settings look
   from the computer says *Yantra*, the Call held for your yes says
   *Telegram · you* (your name in Dvara), *held* in amber. **Show steps
   asked for by** keeps one program's steps only. Press
   **Look** to see the screen as it is now, with a picture and the
   battery. The page only watches. It never taps, types or wakes the
   phone, and a look doesn't get in the way of a helper that's halfway
   through a job. Steps taken by a schedule at 3 in the morning, or by
   a watch on a spare phone, show up here too.

4. A schedule on your phone: ask your bot *"every morning at 8, tell me
   my phone's battery"* and accept the card. If the phone is locked with
   a PIN at 8, the bot asks you to unlock it and waits; with only a swipe
   lock, it just goes. Dvara's tutorial, §18, shows how to test this now
   instead of waiting for 8 o'clock.

5. Leave the phone's screen to Sparsh while the helper works it: it's
   kept on, and your own screen timeout comes back two minutes after the
   last step. For an old phone kept just for the helper, keep it on for
   good:

   ```bash
   sarathi phone --awake always      # or working (the default), or off
   sarathi up
   ```

   And answer on the card, not in words: when the helper is about to
   send something, the question comes with **Yes** and **No** buttons.
   If it asks *"shall I send it?"* in plain words instead, say yes and
   it does the step again and asks with the buttons.

**An iPhone, or both.** The helper can work an iPhone too. It needs a
Mac once a week, to sign a small helper app that runs on the iPhone
(WebDriverAgent); Sparsh's SETUP.md, Part C, goes through it step by
step. Your Android stays set up beside it: whichever phone is plugged
into this computer is the one the helper uses. Put the iPhone away and
plug the Android in, and the next thing you ask goes to the Android,
with nothing to change.

1. Plug the iPhone into this computer and unlock it. Step 2 starts
   WebDriverAgent on it for you. To start it yourself in a terminal
   instead, and watch what it says:

   ```bash
   cd ~/sparsh
   uv run sparsh iphone
   ```

   It also tells Sparsh which apps are on the iPhone (an iPhone won't
   say on its own), and again every 5 minutes while it runs, so *"send
   a WhatsApp message"* finds WhatsApp, and an app you install later is
   found within 5 minutes. After updating Sparsh, `sarathi image` puts
   the new one in the containers.

2. Tell Sarathi, and restart:

   ```bash
   sarathi phone iphone
   #   starting the iPhone, if it isn't running (sparsh iphone)...
   #   the iPhone answers at http://127.0.0.1:8100
   #   the iPhone is on in ~/.config/sarathi/sarathi.toml, beside the Android at 192.168.1.160:5555 (the one that answers is used)
   #     the containers reach it at http://host.containers.internal:8100
   sarathi down && sarathi up
   ```

   Or on the home page: **Settings → Sarathi → Your phone → An iPhone
   → Use the iPhone**, then **Apply**. The first time after an
   iOS update it takes a minute longer: Sparsh fetches the developer
   image that the new iOS needs.

   **Unplugged it, restarted it, or updated iOS?** Plug it back in and
   unlock it. While Sparsh is running, that's all: WebDriverAgent comes
   back by itself. Otherwise press **Use the iPhone** again, or run
   `sarathi phone iphone` or `sarathi up`. Each one starts it again.
   If it says *"couldn't be started"*, the reason follows. The usual
   one, the first time: on the iPhone, Settings → General → VPN &
   Device Management → your Apple ID → Trust. Sparsh's SETUP.md, C6,
   has a table of every message and what to do.

   Started this way, WebDriverAgent runs in the background as its own
   service, `sarathi-iphone` (`systemctl --user status sarathi-iphone`).
   `sarathi down` leaves it running. To stop it: `sparsh iphone --stop`.

3. Try it the same way as step 3 above: on the **Sparsh** card's
   page, **Look** under the iPhone shows its screen (a card that says
   *not answering* means WebDriverAgent isn't running: step 2), and
   `podman exec sarathi-yantra yantra --prompt "On my iPhone, open
   Settings and tell me what the Battery row says."` asks the helper.

   Keep the iPhone unlocked while the helper works: Sarathi can't change
   an iPhone's Auto-Lock the way it can an Android's screen timeout. A
   locked iPhone is said as locked. To go back to the Android:
   `sarathi phone tcpip` (or its address), then `sarathi up`.

4. **Try these on your iPhone.** Asking a question and all four below
   have been run on a real iPhone 17; tell us if yours differs. Send
   each to your bot on Telegram (or ask Yantra with `podman exec
   sarathi-yantra yantra --prompt "…"`), with the iPhone unlocked.

   * **Typing.** *"On my iPhone, open Notes, start a new note and type:
     Milk, eggs, bread."* A new note with those words appears in Notes.
     Typing goes to whatever field has the keyboard, so the helper taps
     the note first.

   * **Scrolling a long list.** *"On my iPhone, open Settings and tell
     me the last item at the very bottom of the list."* Settings is
     longer than one screen, so the helper scrolls until the list stops
     moving, then answers with the bottom row's name. Scroll to the bottom
     yourself to check it.

   * **Saying yes to a held step.** *"Text <your own number> from my
     iPhone: hello from the agent."* The helper writes the message, then
     stops before Send: you get the iPhone's screen with Send ringed in
     red and **approve** / **refuse** under it. Press **approve** this
     time. The text arrives on your own phone, and `sparsh log` (in
     Sparsh's folder) lists the send with your yes.

   * **A schedule.** Ask this one on Telegram, the home page chat, or
     Yantra's page. A schedule runs later with nobody watching, so it gets
     the phone only because you can still be asked: Dvara checks the phone
     is free first, and asks you in your chat to unlock it if it's locked. *"Every morning
     at 8, open Settings on my iPhone and tell me what the Battery row
     says."* Accept the card the bot sends.
     Then run it now instead of waiting for 8 (the id is in the bot's
     answer, or in `podman exec sarathi-samay samay list`):

     ```bash
     podman exec sarathi-samay samay run-now <id>
     ```

     The answer comes to your chat. To see the locked-phone question,
     lock the iPhone with its side button first, then run it again: the
     bot asks you to unlock it, and the run goes once you do. An iPhone
     only says *locked* (it can't be woken or swiped from here), so a
     locked iPhone is always asked about. `podman exec sarathi-samay
     samay rm <id>` when you're done, or it runs every morning.

**Several phones, each someone's.** An old Android kept for the helper,
your own iPhone, a phone of someone else in the house: name each, then
say whose it is.

1. Name them. A new phone is plugged in (or reached) when you name
   it. A phone already saved without a name (the iPhone from the steps
   above) is named first, and needn't be plugged in: naming what is
   saved asks nothing of it.

   ```bash
   sarathi phone add iphone iphone http://127.0.0.1:8100   # the iPhone already saved
   sarathi phone add nexus                  # the Android on the cable
   sarathi phone list
   ```

   You should see:

   ```
   the iPhone already saved, named (not asked: it needn't be plugged in)
   ...
   84B7N16128001616 (Nexus_6P), on the cable
   nexus is in ~/.config/sarathi/sarathi.toml: Android at 84B7N16128001616
     give it to someone in Dvara's actors file: phones = ["nexus"] under their [actor.…]
     the containers reach it through this computer's adb (sarathi-adb)
   next: `sarathi down && sarathi up`

   iphone: iPhone at http://127.0.0.1:8100 -- not answering
   nexus: Android at 84B7N16128001616 -- answers
   ```

   *not answering* only means the iPhone's WebDriverAgent isn't running
   right now (start it with `sparsh iphone`, or **Use the iPhone** on
   the home page); the name is kept either way. If you skip naming the
   saved iPhone, `add nexus` stops and prints the command that names
   it, so the iPhone is never dropped.

2. In **Settings → People**, open each person with **Change** and tick
   their phones. The boxes, one per phone (*Their phones (each is one
   person's)*), appear only once phones have names: before that,
   People shows a single box, *Their agents may work the phone on this
   computer*. Each phone is one person's: one ticked for two people is
   refused.

   Then **Apply** (or `sarathi down && sarathi up`). Why a restart:
   naming a phone only writes it into `sarathi.toml`. Yantra, Dvara and
   Samay run in their own containers and are told which phones there
   are (`SPARSH_PHONES`) when `sarathi up` starts them; a running
   container keeps what it was started with. Until the restart, they
   still see the old, unnamed phone, and `/phone nexus` doesn't know the
   name. The home page reads the file afresh, so the boxes show at once;
   the agents use the phones after the restart.

3. Try it: *"Which phones can you work?"* on Telegram. Each person's
   helper names only their own. `/phone` shows the screen of your first
   phone and lists the others (`/phone iphone`). A schedule for someone
   with several phones says which: *"every morning at 8, on my iphone,
   open Settings and read the Battery row"*. One that doesn't is
   skipped with a sentence saying so, never run on whichever phone
   answered.

---

## Step 7 (optional) · A memory that finds things by meaning

The helper remembers things about you: where you live, how you like
answers. Out of the box it keeps them in a small file that matches
**words**. Ask *"find me flights to Austin"* and it won't think of
*"lives near RDU"*, because the two share no word. Smritikosh is a memory
that searches by **meaning**, so it finds it.

You need Podman (Smritikosh keeps its memories in a database that runs
in a container) and, on your own computer's road, Ollama's small model
for meanings:

```bash
ollama pull nomic-embed-text
sarathi smritikosh
```

It takes about a minute and says each thing it does. The lines to look
for:

```
settings   wrote ~/agent/smritikosh/.env: ollama, nomic-embed-text, 768 dimensions
           (the tables are built for 768 now; another embedding model later means an empty database)
database   started smritikosh-postgres (docker.io/pgvector/pgvector:pg17, volume smritikosh-pgdata)
dashboard  built; `sarathi up` starts it on 127.0.0.1:3000
you        account 'asha' and its key (in secrets.env)
memory: smritikosh (in ~/.config/sarathi/sarathi.toml)
```

Then start things again, so the helper uses it:

```bash
sarathi up                  # on the containers' road: sarathi image first, then sarathi up
```

`sarathi status` now ends with a line like `memory: smritikosh at
http://127.0.0.1:8080 -- postgres ok; degraded; 0 remembered for asha`.
**Degraded is fine.** It means Smritikosh's optional extras are left
out, and the helper doesn't use them. To run them anyway (Neo4j, MongoDB
and Redis, about 1 GB more memory), add `--full`: `sarathi smritikosh
--full`, then `sarathi up`. If you already run them for Smritikosh,
they're found and used as they are. `--no-full` leaves them out again.

**Bring across what it already knew.** The old file isn't emptied or
moved. On Yantra's page, type `/memory copy local` once.

Schedules you make at this computer use it too: a morning check that
asks *"what's the weather where I live?"* knows where that is, the same
as the page.

**Try it.** On Yantra's page: `/memory add Prefers a window seat on
flights`, then `/memory find aeroplane seating`. It finds the window
seat, though the two share no word.

**See everything it remembers.** Smritikosh has a page of its own, its
dashboard, and `sarathi up` starts it: open **http://localhost:3000/dashboard/memories**
(the bare `localhost:3000` can open blank),
or **Open Smritikosh's dashboard** on the home page's Memory card
(**House**, in the menu). Sign
in with your Smritikosh username and password. That's not a key: if you
set Smritikosh up by hand, it's the password you chose then; if Sarathi
made your account, the password is in
`~/.local/share/sarathi/smritikosh-accounts.json`. **Memories** lists what
the helper remembers about you. (The dashboard needs Node.js; without it,
everything else still works.)

**With Dvara on,** everyone in your actors file gets a memory of their
own: their own account and key, so one person's facts never reach
another's helper. You are you there too, so what you told Yantra's page,
your helper on Telegram knows. Someone you add later gets theirs the next
time you run `sarathi smritikosh`. A helper remembers people only if its
package asks for it (`[memory] via = "local"` in its `agent.toml`; with
Smritikosh on, that means Smritikosh).
Each person can sign in to the dashboard as themselves too: their
account is `dvara-<their id>`, and its password is in
`~/.local/share/sarathi/smritikosh-accounts.json`. To give someone an
account you made in the dashboard instead, see the README, "Where the
keys are".

**Changed your mind?** `sarathi smritikosh --off`, then `sarathi up`, or
the **Memory** card on the home page, which does both. Nothing is
deleted either way, and the same card switches back.

**Already set Smritikosh up by hand** (Yantra's SMRITIKOSH.md)? Just run
`sarathi smritikosh`. It finds your setup by its database, and uses your
database, settings and key as they are, making no new account for you.
If you keep it somewhere unusual, say where:
`SARATHI_SMRITIKOSH=/your/path/smritikosh/.venv/bin/smritikosh-mcp sarathi smritikosh`.

---

## Step 8 (optional) · Tell me when something happens

A schedule (Step 4) does something **at a time**: "every morning at
8", "on Friday". Some things you want aren't like that: *"tell me when ALAB drops under $50"*, *"tell me when
a mail from my bank comes"*, *"when Mum messages me on WhatsApp, read it
to me"*. The answer is usually *not yet*, and asking the model every hour
just to hear *not yet* is a waste. **Prahari** waits for you without the
model: it looks with one of the helper's own tools every so often, and
wakes the helper only when the thing happens.

**Which one do I want?** Ask yourself: *is this about a time, or about
something happening?*

| You say | It's | Who does it |
|---|---|---|
| "Every morning at 8, summarise my mail" | at a time | Samay (a schedule) |
| "Remind me on Friday to call the plumber" | at a time | Samay |
| "Tell me when ALAB drops under $50" | waiting for something | Prahari (a watch) |
| "Tell me as soon as the bank writes" | waiting for something | Prahari |

You don't have to remember this. Ask the helper in plain words, and it
picks the right one.

**Get it**, beside the others, and start again:

```bash
cd ~/agent && git clone https://github.com/kunwarmahen/prahari && (cd prahari && uv sync)
sarathi down && sarathi up      # on containers: sarathi image first
```

```
prahari    up at http://127.0.0.1:8782/#token=…  (pid 3324161)
```

**Ask for a watch.** On Yantra's page, or in your chat on Telegram or
the home page:

* *"Tell me when a mail from alerts@mybank.com arrives."*

The helper picks a tool it has that reads (here, the Gmail search),
tries it once, tells you what it sees now, and asks. The card says
exactly what it will run and how often, and when it will tell you. Say
yes. From then on, Prahari searches every 30 minutes or so with no
model, and when that mail comes you get a line in your chat. The first
look only learns what's already there, so you aren't told about the
mail you already have.

A price works the same way: *"tell me when ALAB is under 50"* fires
once when it crosses the line, not every hour while it stays below. If
a site changes its page and the watch can't find the price any more, it
pauses and tells you, and *"fix my ALAB watch"* in the chat mends it.

**Every watch keeps your words.** The helper saves what you asked, as
you said it, with the watch, and every message it sends you ends with
them and with where it looks:

```
Phoenix nonstop under $571:
• the fare is now 540
You asked: "keep an eye on the nonstop to Phoenix and tell me if it gets cheaper"
(tells you when the fare is below 571; looks at google.com/travel/flights every 6 hours · watch 9b904bc4)
```

So you always know what a watch is for, even weeks later. `/watches` in
the chat shows the same words under each watch's name, numbered:
`/watches every 2 6h` makes the second one look every 6 hours,
`/watches pause 2` stops it looking (it is kept), and `/watches resume 2`
starts it again. Asking twice for
the same thing doesn't make a second watch: the helper offers to change
the one you have.

**Both sides of a number is two watches.** *"Heat the guestroom when
it goes below 60 outside, and cool it above 70"* makes two watches on
the same temperature, one for each line. Each tells the helper once,
when its line is crossed, and no model is asked in between: a night
below 60 is one *heat* turn, not one an hour. A second line on the same
side (*below 60* and *below 50*) is still one watch, mended.

**Moving a line.** Changed your mind, and the cool one should wait for
80? Say so in the chat (*"make the guestroom cool one 80"*), or type
`/watches when 2 above 80`. Its name and words move with it, so
*Cool the guestroom above 70* becomes *Cool the guestroom above 80*. You
can do it on a page too: **Change** on Prahari's page, or **edit** in the
Watches panel on the agent's page. Change `above 70` to `above 80` in
the *When* box and the name box changes to match before you save.
Schedules change the same way: `/schedules when 1 at 08:00`, `/schedules
does 1 the weather and my calendar`, or **Change** on Samay's page. It's
the same schedule after, with its past runs kept.

**One reading for many watches.** Those two watches each check the
weather on their own. An **indriya** (Sanskrit for *a sense*, said
*in-dree-yuh*) is one reading Prahari keeps up to date, such as *the
outside temperature, every 15 minutes*. Any number of watches can use it
instead of each checking for themselves, and the helper can answer
*"how cold is it outside?"* from it without looking anything up. Ask
for one in plain words (*"keep the outside temperature up to date, and
use it for both guestroom watches"*). The helper shows you what it reads
before saving it. Or type it at the computer:

```bash
prahari indriya add outside-temp --check web_fetch \
  --args '{"url": "https://api.open-meteo.com/v1/forecast?latitude=35.79&longitude=-78.78&current=temperature_2m&temperature_unit=fahrenheit"}' \
  --pick json:current.temperature_2m --thing "the outside temperature" --every 15m
prahari add "Heat the guestroom" --sense outside-temp --when 'below 60' --then "…"
prahari indriya list
#   98a752ef  active  outside-temp: 56.9 (just now)
#             sensed by: 29fa64b3 (Heat the guestroom)
```

**Or from a template.** The outside temperature, the air quality, a
coin's price and a Home Assistant sensor come ready, with blanks: ask
your helper (*"keep the outside temperature for Cary"*), press **From a
template** under **Indriyas** on Prahari's page, or type:

```bash
podman exec sarathi-prahari prahari indriya templates
podman exec sarathi-prahari prahari indriya install outside-temp \
    --input latitude=35.79 --input longitude=-78.78
#   added indriya outside-temp from outside-temp: reads the outside temperature
#   every 15 minutes: looks at api.open-meteo.com/v1/forecast (with web_fetch)
```

A marketplace lists more, each read and signed by a reviewer: `--market`
shows them, and `install NAME --from-market` installs one only if it's
signed by a reviewer you trust (Step 13, *Sharing one*).

Prahari's page lists each indriya under **Indriyas**: its value, how
long ago it was read, and which watches use it. If the reading stops
working, every watch that uses it says why on its looks, and after three
failures in a row you're told once, by name, which watches went quiet.
An indriya is yours unless you share it with the house
(`--share house`). Sharing lets the others' watches read the number, but
never use your accounts.

You don't have to remember they're there. Your agent is told which
indriyas you have, so asking *"how cold is it outside right now?"* gets
the reading, with how old it is, instead of another trip to the weather
site:

```
→ read_indriya   outside-temp
It's about 49°F outside (49.2°, read just now).
```

The same list is in three more places: under the watches on Yantra's
**Watches** panel (with **read now** and **pause** for your own), in any
chat as `/indriyas`, and as a count on the Prahari card of Sarathi's
home page (*readings: 1 kept up to date*). If you ask the agent to make
one, it shows you a card first: exactly which call it will make and how
often, and, in capitals, if everyone in the house will be able to read
the number.

**Watches you made before.** If two of your watches already check the
same thing (the guestroom's heat and cool watches both fetch the
weather), make one reading from either and move them onto it:

```bash
prahari indriya add outside-temp --from-watch aa5afa6c --move
```

Without `--move` it lists the watches that could move and the command
for each; nothing changes until you say so. A moved watch remembers
what it already told you, so it won't tell you *46 °F* twice. From then
on, a new watch on that same call uses the reading by itself, and says
so. Ask your agent instead, and it shows a card before anything moves.
Changed your mind? `prahari edit aa5afa6c --look-itself` gives a watch
its own call back, still remembering what it told you.

**How often it reads.** A watch that asks for more (every 5 minutes)
speeds the reading up; when that watch is removed or ends, the reading
goes back to the pace you gave it, and says so. `prahari indriya edit
outside-temp --every 30m` is always the last word. If a site asks for
fewer calls (a free weather service, a shop that turns bots away), tell
Prahari once, for the whole house: **Settings → Sarathi → Prahari: how
often a site may be called**. Type the site (`api.open-meteo.com`, or a
whole web address: its host is kept), *At most once every* `15m`, a why if
you like, and **Add**. You should see:

> Saved: api.open-meteo.com is called no more than once every 15 minutes (their free tier).
> Watch f303989c (rain soon) now looks every 15 minutes (it looked every 5 minutes).

The site is listed on the card with a **Remove** (back to once every five
minutes). From a terminal it's the same:

```bash
podman exec sarathi-prahari prahari floor set open-meteo.com 15m --why "their free tier"
#   open-meteo.com is called no more than once every 15 minutes (their free tier)
```

Anything already calling it faster is slowed (and listed), and a new
watch asking for more is turned down with the reason.

**When the number has to be current.** Ask *"is it below 50 right now?
I'm about to go out"* and the agent asks for a fresh reading, not the
one from up to 15 minutes ago. Prahari never reads again within 5
minutes (or the site's floor), however often it's asked. A reading nothing has used for 30
days pauses itself and tells you.

**A number Home Assistant already knows.** The guestroom's own
thermometer is better than any website. Instead of Prahari fetching a
number, Home Assistant can *send* it, the moment it changes. Here is the
whole setup, start to finish, for a sensor called
`sensor.guestroom_temperature`.

*1. Make the reading, and a watch on it.* At the computer that runs
Sarathi:

```bash
podman exec sarathi-prahari prahari indriya add guestroom-temp --pushed \
  --thing "the guestroom temperature in °F" --every 30m
podman exec sarathi-prahari prahari add "Guestroom too cold" \
  --sense guestroom-temp --when 'below 62'
```

`--every 30m` means *"expect a value at least every 30 minutes"*. If
none comes, your watch says so (step 6 makes sure one always does).

*2. Get the address and your key.*

```bash
podman exec sarathi-prahari prahari inlet
#   send to:   POST http://linux-al-ml-beast.singhs:8782/inlet/WORD
#   with:      Authorization: Bearer AbCdEf…
```

Your reading's address is that one with `WORD` replaced by
`indriya/guestroom-temp`, and the key added on the end:

```
http://linux-al-ml-beast.singhs:8782/inlet/indriya/guestroom-temp?key=AbCdEf…
```

The key can only *send* things to Prahari. It can't read or change
anything, but keep it out of shared files anyway.

*3. Find your sensor's name in Home Assistant.* **Settings → Devices &
services → Entities**, search *guestroom*, and copy the entity ID, for
example `sensor.guestroom_temperature`.

*4. Tell Home Assistant how to send it.* Home Assistant keeps passwords
in `secrets.yaml`, beside `configuration.yaml`. Add a line with the
address from step 2:

```yaml
# secrets.yaml
prahari_guestroom_url: "http://linux-al-ml-beast.singhs:8782/inlet/indriya/guestroom-temp?key=AbCdEf…"
```

and to `configuration.yaml`:

```yaml
rest_command:
  prahari_guestroom:
    url: !secret prahari_guestroom_url
    method: POST
    content_type: "application/json"
    payload: '{"value": "{{ states(''sensor.guestroom_temperature'') }}"}'
```

(If you like, the payload can also say when the sensor measured it:
`"at": "{{ states.sensor.guestroom_temperature.last_updated.isoformat() }}"` beside `"value"`. Then a value sent late, say after the
Wi-Fi came back, counts its age from that time, and an older one never
sets off a watch. It works without it.)

Then **Developer tools → YAML → Check configuration**, and restart Home
Assistant (a new `rest_command` needs a restart).

*5. Try it once by hand.* **Developer tools → Actions**, choose
`RESTful Command: prahari_guestroom`, and press **Perform action**. Then,
at the computer:

```bash
podman exec sarathi-prahari prahari indriya readings guestroom-temp
#   Mon 9 Nov 10:12  read       66.4        ← it arrived
```

If nothing shows, see *When it doesn't arrive* below.

*6. Send it by itself.* **Settings → Automations & scenes → Create
automation → ⋮ → Edit in YAML**, paste, and save:

```yaml
alias: Guestroom temperature to Prahari
triggers:
  - trigger: state
    entity_id: sensor.guestroom_temperature
  - trigger: time_pattern
    minutes: "/20"
actions:
  - action: rest_command.prahari_guestroom
mode: queued
```

It sends when the temperature changes *and* every 20 minutes. The second
trigger matters. A room holding steady at 66 °F changes nothing for
hours, and with nothing sent, Prahari would think Home Assistant had
stopped. Keep the 20 shorter than step 1's `--every`.

*That's it.* The reading shows on Prahari's page under **Indriyas** (*"read
2 min ago · expected by 10:42"*), on Yantra's Watches panel (*"sent in,
not read"*), and as `/indriyas` in any chat. When the guestroom drops
below 62, the watch tells you, exactly as one that fetched the number
would.

**When it doesn't arrive.** `prahari indriya readings guestroom-temp`
says what came in, and Home Assistant's log (**Settings → System →
Logs**, search *rest_command*) says what it got back:

| Home Assistant's log says | What it means |
|---|---|
| `401` | the key in `secrets.yaml` is wrong: copy it again from `prahari inlet` |
| `404 … no indriya guestroom-temp to push to` | the name in the address doesn't match step 1, or it's someone else's key |
| `409 … paused` | you paused the reading; `prahari indriya resume guestroom-temp` |
| can't connect | Home Assistant can't reach this computer: try the address with its number (`192.168.1.44:8782`) instead of its name |

If the sensor drops off, Home Assistant sends `unavailable`. Prahari
doesn't take that as the temperature: the watch shows *"got no value
from its sender"*, and after three misses in a row (or 30 minutes of
nothing, three times) the reading pauses and you're told. It starts
again by itself as soon as a real value comes in.

You don't have to type step 1 yourself, either. Tell your agent
*"Home Assistant can send me the guestroom temperature"*. It shows a
card first, makes the reading, and gives you the address from step 2.
Before Home Assistant is set up, `prahari indriya push guestroom-temp
61.5` sends a value by hand, as Home Assistant would.

**A camera as a reading.** Home Assistant's cameras can be read too: a
model that can see looks at the picture and answers one question, and
that answer is the reading. It takes Setu's Home Assistant connection
(*Accounts*), at any level, even *See only*.

*1. Find your cameras.* Ask in the chat *"which cameras does Home
Assistant have?"*, or type:

```bash
podman exec sarathi-yantra yantra --call mcp__homeassistant-home__list_entities \
  --args '{"domain": "camera"}'
#   camera.porch — Patio: idle
#   camera.front_yard — Right: idle
```

*2. Try a question first.* `preview` looks once and keeps nothing:

```bash
podman exec sarathi-prahari prahari preview \
  --check mcp__homeassistant-home__camera_snapshot --args '{"entity_id": "camera.porch"}' \
  --pick '{"see": "Is there a package or a box by the door? Answer yes or no."}' \
  --when '{"contains": "yes"}' --every 15m
#   It sees No, I see a covered table, chairs, and a trash can on the brick patio.
```

*3. Make it a reading, and a watch on it:*

```bash
podman exec sarathi-prahari prahari indriya add porch-package \
  --check mcp__homeassistant-home__camera_snapshot --args '{"entity_id": "camera.porch"}' \
  --pick '{"see": "Is there a package or a box by the door? Answer yes or no."}' --every 15m
podman exec sarathi-prahari prahari add "Package at the door" --sense porch-package \
  --when '{"contains": "yes"}'
```

Or just ask: *"tell me when a package is at the front door"*. The card
says *what a model sees, asked: …*, because this is the one kind of
reading where a model looks every time. On this computer that model is
your own (nothing leaves the house).

**Which model.** A small thing far away in a small picture is hard. On a
640-wide frame of the front yard, `qwen3.8` missed a dog, `gemma4:12b`
found it and `gemma4:26b` called it a bird. Name the model for pictures
under **Settings → Sarathi → Model that looks at camera pictures**
(`see_model = "gemma4:12b"` under `[prahari]` in `sarathi.toml`), press
**Apply**, and try your question with `preview` before trusting it.

**An old picture.** Some cameras give Home Assistant only the picture
saved at their last motion, not a new one. The time printed in the
picture is the camera's. If your reading never changes, look at
`seen.jpg` in the watch's folder under `~/.prahari/work/`.

**What happened to a reading.** Under each indriya on Prahari's page
(and Yantra's Watches panel), **Readings** lists what it took, newest
first: how each came (*on its clock*, *sent in*, *nothing came in
time*) and what every watch on it decided (*Guestroom too cold: fired*).
Click one to see why. In a chat, `/indriyas 1` says the same for your
first reading; at the computer, `prahari indriya readings
guestroom-temp`.

**Every look says why.** On Prahari's page, click any look under
**History** (or the line under its looks) and it opens: why it was quiet,
told you or failed, what went wrong, what it picked out, what the helper
did and said, and what the site or tool answered. *"Why didn't my
guestroom watch fire?"* in the chat gets the same answer. At the
computer, `prahari looks ID --full` prints it:

```
Fri 6 Nov 21:19  fired      56  then: ok  sent
    why: The outside temperature is 56, so it is below 60, and it did not last time
    came by: clock   Dvara run: 827f74dc3015
    the agent said:
      It's 56°F outside in Cary now, so I set the guestroom thermostat to heat
      (keeping the existing setpoint). It'll warm up through the night.
```

A question the model never answered shows as **failed**, not quiet, and
three in a row pause the watch and tell you.

**Typing a watch at the computer** instead of asking for one works too.
Prahari's README has full `prahari add` commands for the guestroom pair
(*Both sides of a number*). A watch whose turn goes through Dvara needs
Dvara's address and token for that one command (on containers):

```bash
PRAHARI_DVARA_URL=http://127.0.0.1:8770 \
PRAHARI_DVARA_TOKEN=$(podman exec sarathi-prahari printenv PRAHARI_DVARA_TOKEN) \
~/agent/prahari/.venv/bin/prahari add "…" --runner dvara --agent minder --as owner …
```

**A watch can have its days.** Say them, and the helper sets them:

* *"Keep an eye on the fare for Saturday's flight"* stops after Saturday.
* *"Watch my flight tomorrow"* starts tomorrow morning and stops once the
  status says it landed.

When a watch's day is over it tells you (*"Ended: Phoenix nonstop under
$571 — its end came, as was set"*), stops looking, and is cleared away
30 days later. To keep one going, just say *"keep it"*. A watch with no
end asks you once a month whether you still want it; it carries on
looking until you say.

**Your phone can tell Prahari itself.** On an Android phone, the free
app **MacroDroid** can send Prahari each notification the moment it
arrives, so a WhatsApp from Mum reaches your helper without anything
logging in to WhatsApp:

1. Ask the helper *"when Mum messages me on WhatsApp, tell me"*. It
   makes a watch that *listens*, and says where to send.
2. On Prahari's page (on the home page under **House**), **The
   inlet** shows the address and a key. **Copy the address with its key.**
3. In MacroDroid: trigger *Notification received* (application:
   WhatsApp); action *HTTP request*, method POST, to the address you
   copied with `whatsapp` at the end, content type `application/json`,
   body `{"title": "[notification_title]", "text": "[notification]"}`.

The phone has to reach this computer: with `[house]` (Step 6) the inlet
is on your home network, and `sarathi up` prints the firewall line with
port 8782 in it. Run it once. An iPhone can't do this: it doesn't let
other apps read its notifications.

**Everyone in the house can have watches.** When Asha asks her helper
*"tell me when my bank writes"*, the watch looks with *her* accounts,
never yours. Her phone gets a key of its own too: she asks her helper
*"where does my phone send to?"* and puts that address in her
MacroDroid, so her notifications reach only her watches. To keep
watches to a few people, write their names under `[prahari]` in
sarathi.toml, `people = ["you", "asha"]` (or on **Settings → Sarathi**).

**Mail the moment it lands.** A watch on mail looks every half hour.
To hear sooner, let Prahari keep your mail folder open. Two steps, once:

1. **Add the mail account in Setu.** On the home page, open **Setu**
   under *House*, find the **Mail (IMAP)** card, and fill in your
   address and an *app password* (for a Yahoo, Gmail, iCloud, Outlook,
   AOL, Fastmail or Zoho address leave the mail server empty: it's found
   from the address; for any other, type it, like `imap.example.com`).
   For Yahoo the app password is made at login.yahoo.com/account/security,
   **Generate app password**. Make the app password in your account's security
   settings, never your real password. Setu checks it with your mail
   server before keeping it, and keeps it with your other sign-ins.
   Call the account `work`.
2. **Tell Prahari to keep it open**, at this computer:

   ```bash
   ~/agent/prahari/.venv/bin/prahari mailbox add work-mail --account mail:work
   ```

   Then `sarathi down && sarathi up` so Prahari starts listening.
   Prahari never keeps the password. It asks Setu each time it connects.

Someone else in your house does step 1 on *their* own Setu page: in
their chat they send `/accounts page` for a link to it (`/connect mail`
sends them there too, so no password is ever typed into a chat). You
do step 2 for them, adding `--for asha`. Now ask
the helper *"tell me as soon as my bank writes, using work-mail"*: a new
mail knocks the moment it lands, and only who it's from and the subject
are read, never the mail itself.

**From outside the house** (for Gmail's own push, or a website that
calls a webhook): put `inlet_port = 8783` under `[prahari]`, run
`sarathi up`, then run Prahari's `deploy/public-inlet-tailscale.sh`
yourself. It gives this computer a public address through Tailscale,
and that address reaches the inlet alone: never the pages, never your
data. Put the address it prints as `public_url` under `[prahari]` and
run `sarathi up` again. Prahari's README has the Google Cloud steps for
Gmail's push.

---

## Step 9 (optional) · Make sure a change doesn't break what works

You will change things: a newer model, a different prompt, a new
connection. Each one can quietly break an answer that used to be right.
You'd only find out the day you need it. So keep a few good
conversations as **tests**, and let them be asked again every night.

**Keep one.** When an answer was right *and you checked it*:

* on Yantra's page: **History** → open the conversation → **keep as a
  test**. Type a few words the answer must say (for example `May 20,
  refund`), or leave it empty;
* on Telegram or the home page chat: send `/keep test May 20, refund`
  right after the answer.

**Check it first.** A test is only as right as the answer it was kept
from. If the kept answer had a mistake, every night will "fail" for
being right.

**Run them every night.** On the home page, open **House**. On the
**Kept tests** card, press **Run them every night**. Samay now replays
them at 3 in the morning with your model. Nothing real happens: no
email is sent and nothing is bought, because every tool answers from
what it said when you kept the test.

**Changed your mind about one?** On the card, **See and delete them on
Yantra's page** lists them all with how each did. **delete** takes one
back (the conversation stays in History). In a chat: `/tests`, then
`/tests delete 2`. To keep an earlier answer rather than the last, use
the small *keep this answer as a test* link under it in History, or
`/chats test 2 turn 1` in a chat.

**What you'll see.** The card shows the last night's result:
*"5 of 6 passed, 1 broke since the run before"*. You get a message in
your chat only when something **broke**. A quiet night means all is
well.

You need the latest image for this (`sarathi image`, then `sarathi down
&& sarathi up`). Until then, Samay says *"runner must be one of direct,
dvara"* when you press the button.

---

## Step 10 (optional) · Your first morning brief

One message every weekday morning: the mail that needs you, today's
calendar, your positions, your to-dos, your phone's battery and missed
calls, and how last night's tests went. It only reads, so it can't send
a mail or place a trade.

1. **Add the agent.** **Settings → Agents**, the **Add an agent** card
   at the top: type `morning` in **Name**, pick **morning** in **Start
   from**, press **Add**. The line at the foot of the window says
   whether you can talk to it yet. If you have *Every agent* under
   People, you can. If your People entry lists only some agents, it
   says so with a **Let me use it** button; press it. (That button
   ticks `morning` for you under **Settings → People → Change** on
   your row, *Agents they may use*, which you can also do by hand.)
2. **Connect what it should read** (Step 2): Gmail, Google Calendar,
   Robinhood, Notion, whichever you use. It reads every account you
   connect, read only. What you haven't connected it leaves out.
3. **Ask for it.** Open the bot's chat with `morning` (or the home page
   chat), and say:

   ```
   Send me my morning brief on weekdays at 7:30.
   ```

   It reads the time back (*"every weekday at 07:30 -- next: Mon …"*)
   and asks. Say yes, then press **approve** on the card. From then on
   Samay runs it each weekday and the brief arrives in this chat.
4. **Want one now?** *"Brief me now."*

**Or the quick one.** Step 13 has a morning brief drawn once: the
weather, today's calendar, your mail and the headlines, in about a
minute, in the same order every day. The agent's brief here reads more
(money, to-dos, the phone) but can take ten minutes or longer on a model
at home, and its shape changes. Use one or the other: with both on a
schedule you get two briefs.

The phone part reads the battery and missed calls without touching the
screen, so the brief doesn't wait for the phone or ask you to unlock it.
An iPhone tells its battery but not its calls. Last night's tests come
from Step 9's nightly run, if you set one up.

**Which model.** Use `qwen3.8` (or a cloud model). In a trial with only
the phone connected, `qwen3.8-64k` wrote just the phone part every time.
`gemma4:12b` made up tools for the mail and calendar it didn't have,
and wrote *"Mail: tool failed"*.

You need the latest image (`sarathi image`, then `sarathi down &&
sarathi up`): the brief's phone tool and schedules read on a schedule
are new.

## Step 11 (optional) · Keep a copy of everything

Your sign-ins, everyone's conversations, the schedules, the watches,
the phone rules, the skills it learned, its memories and every setting
live in a dozen folders. A disk that dies loses all of them. One command
puts them in one locked file:

```bash
sarathi backup
```

The first time, it asks you to choose a **passphrase**, twice. Only
that passphrase opens your backups, on this computer or any other.
Nobody can get it back for you, so write it down somewhere safe (a
password manager, a card in a drawer). Then it asks each program what it
keeps and writes the file:

```
setu       home           ~/.local/state/setu
samay      state          ~/.samay
...
written: ~/sarathi-backups/sarathi-beast-20261024-023000.sarathi-backup (512.3 MB, 41s), locked with your backup passphrase
```

Browser caches are left out, which is most of the size. With
Smritikosh's graph on (`full`), its Neo4j and MongoDB are stopped for a
few seconds while their folders are copied, and started again; you see
*"smritikosh neo4j … (stopped for it, started again)"*. A line starting
`NOT IN IT:` means something was left out, and it says why. *"setu
doesn't say what it keeps (an older setu: update it)"* means update that
program and run it again.

**Every night.** **Settings → Check → Back up every night**: Samay
makes one at 02:30, and you hear about it only if a night fails. Once
it's on, the button says **✓ Backed up by Samay, every day at 02:30**,
and what it answered is written beside it. It
needs no passphrase for this. Only opening a backup does.

**Where they go, and how many.** **Settings → Sarathi**, under
`[backup]`:

```toml
[backup]
folder = "~/sarathi-backups"   # or a USB disk's folder: "/media/you/backup-disk"
keep = 7                       # the newest 7 are kept, older ones removed
also = ["~/keys"]              # anything else of yours to include
```

Or from a terminal, without opening the file (no backup is made):

```
$ sarathi backup set --also ~/keys --folder /media/you/backup-disk/sarathi
saved [backup] in ~/.config/sarathi/sarathi.toml
folder: /media/you/backup-disk/sarathi
keep:   7
also:   /home/you/keys
```

`--keep N` too, and `--no-also PATH` takes one off (`--copy-to` and
`--no-copy-to`, below, the same for copies); `sarathi backup set`
alone shows what you have. With the folder on a USB disk that isn't
plugged in, it says *"isn't there: is its disk plugged in?"*, and so
does that night's backup, which then makes nothing rather than filling
this computer's disk under the USB disk's name.

**Deleting old ones.** `keep` removes the oldest by itself after each
backup. To delete some yourself:

```
$ sarathi backup list
in ~/sarathi-backups, newest first:
   1  Wed 28 Oct 2026 02:30   412.0 MB  sarathi-beast-20261028-023001.sarathi-backup
   2  Tue 27 Oct 2026 02:30   410.3 MB  sarathi-beast-20261027-023002.sarathi-backup
$ sarathi backup delete 2
  sarathi-beast-20261027-023002.sarathi-backup
Delete this for good? [y/N] y
deleted 1: sarathi-beast-20261027-023002.sarathi-backup
```

By number from the list or by file name, several at once, or
`--all-but 3` for all but the newest three. Only Sarathi's own backup
files in that folder are ever touched (`--from FOLDER` for another).

A backup on the same disk doesn't help when that disk dies. Point
`folder` at a USB disk, or have each new one copied to another computer
in the house (a Raspberry Pi, a NAS) as soon as it's made:

```
$ ssh-copy-id pi.local          # once: this computer's key, so no password is asked
$ ssh pi.local true             # once: say yes to the Pi's own key
$ sarathi backup set --copy-to pi.local:sarathi-backups
...
copied: pi.local:sarathi-backups
```

From then on each backup ends with *copied to pi.local:sarathi-backups*.
If the Pi is off or turns the key away, you'll see *NOT COPIED to
pi.local:sarathi-backups:* and why, with the fix (*"`ssh-copy-id
pi.local` once"*); the backup itself is still made here. A folder here
works too, a USB disk say (`--copy-to /media/you/second-disk
--copy-keep 3` keeps the newest 3 there; without `--copy-keep`, all).
Another computer's old copies aren't removed: those are yours to keep or
delete. Each file
is safe to put anywhere: without the passphrase it's noise.

**Does it come back?** A backup you've never opened is a hope. Once a
month, open last night's somewhere harmless:

```
$ sarathi backup drill
the backup's passphrase:
opening sarathi-beast-20261113-023000.sarathi-backup in a throwaway folder…
✓ it opens: sarathi-beast-20261113-023000.sarathi-backup (made 2026-11-13T02:30:00-0500)
  21 places came back
  4 conversations, 412 runs, 9 schedules, 6 watches, 1 readings
  84 memories restored into a throwaway database (the house has 84 now)
  nothing here was changed; the drill's copy is gone
```

Nothing of yours is touched. The files are unpacked into a folder of
the drill's own, and the memories are restored into a new database that
exists only for those few seconds (no network, deleted after), never
into yours. `sarathi backup drill 2` opens the second newest. If
something doesn't come back (a damaged file, a dump that won't restore,
far fewer memories than you have now), it says **NOT ALL THERE** and
why, and Settings → Check shows it red until a drill passes. Check also
reminds you when the last drill is more than five weeks old.

**Putting it back**, on this computer or a new one (a Raspberry Pi):

1. Install the programs (Step 1). A backup holds what's yours, not the
   programs.
2. Stop everything: `sarathi down`.
3. Look first, if you like: `sarathi restore FILE --list` shows what's
   in it and changes nothing.
4. `sarathi restore FILE`, and type the passphrase.
5. `sarathi up` (on the containers' road, `sarathi image` first on a
   new computer).

Anything already in the way is moved aside, never deleted: you'll see
`actors.toml.before-restore-20261024-090000` beside the restored one.
On a computer where your home folder is a different one (another user
name), the paths inside the programs' own files follow too. You should
see lines like:

    dvara paths              3 moved from /home/oldname to ~
    setu paths               6 moved from /home/oldname to ~

A `NOT MOVED:` line names the command to run for that one by hand.
`--only setu,dvara` puts back only those. If Smritikosh isn't on the new
computer yet, the restore says so: clone it where it says, then
`sarathi restore FILE --only smritikosh`.

---

## Step 12 (optional) · A puck you talk to

A Home Assistant Voice puck on the kitchen counter: say its wake word,
ask, and your own helper answers out loud. It hears with a Whisper on
this computer and speaks with Piper, so nothing you say leaves the
house. The program that does it is **Vaani**; it answers through Dvara
(Step 6), as you.

1. **Get Vaani**, beside the others:
   `cd ~/Documents/ai/agent && git clone https://github.com/kunwarmahen/vaani && (cd vaani && uv sync)`.
2. **Set up the puck**: Vaani's own TUTORIAL, Steps 2–4. You plug the
   puck in with USB-C and let yourself open its port, either for now
   (`sudo setfacl -m u:$USER:rw /dev/ttyACM0`, until you unplug it) or
   for good (`sudo usermod -aG dialout $USER`, after you next log in).
   Then you back the puck up (`vaani backup`), take its key from that backup
   (`vaani key`), say who it answers as (`vaani init --puck kitchen
   --host <its address> --person <you in Dvara> --agent <one of your
   agents>`), and check (`vaani check`).
3. **A Whisper for it** (and for voice notes): if you have one, tell
   Sarathi where: `sarathi dvara --whisper http://127.0.0.1:11435`.
4. **Take the puck out of Home Assistant**: Settings → Devices &
   services → ESPHome → the puck → ⋮ → Delete. A puck listens to one
   helper at a time. (Deleting it there also wipes the puck's key.
   Vaani gives it a new one the first time it reaches it; you don't do
   anything.)
5. **Turn Vaani on**: **Settings → Sarathi → The rest → Vaani**, Save
   (or `[vaani] on = true` in `sarathi.toml`), then `sarathi image &&
   sarathi down && sarathi up` on the containers' road, or `sarathi
   down && sarathi up` on plain programs. Run the firewall line `up`
   prints: it now names 8799, where the puck fetches each answer (and,
   with `[house]`, 8797 for Vaani's page). **Settings → Check** then
   says *Vaani is listening (kitchen)*.
6. **Talk to it.** *"Okay Nabu… what's on my calendar tomorrow?"* The
   ring spins while your helper works, then the puck says the answer.
   * **Timers, the time, the temperature:** *"set a timer for ten
     minutes"*, *"how long is left?"*, *"cancel the timer"*, *"what time is
     it?"*, *"what's the temperature outside?"*, *"say that again"*. The
     puck answers these itself in about a second, without waiting for
     your helper, and rings when a timer ends until you press its button
     or say *"stop"*. Say it on its own: with anything more, it goes to
     your helper. The temperature needs a Prahari reading called
     `outside-temp`. (More in Vaani's TUTORIAL, Step 6.)
   * **It asks you something back?** Just reply: the puck listens again
     by itself, no wake word.
   * **The next question, no wake word:** tick **Follow-up questions** on
     the puck in **Settings → Vaani**, Save. After every answer its ring
     stays on for a few seconds: ask *"and the day after?"* straight
     away. Say nothing, or *"thanks, that's all"*, and it stops, with
     nothing said back. Off unless you tick it: while it listens, a radio
     nearby can be heard as a question. On a shared puck with voice
     prints, someone else asking in that moment is answered as
     themselves when their voice is clear; otherwise it's taken as the
     person just answered.
   * **A fresh start:** *"Okay Nabu… new conversation"*. It also starts
     over by itself after 30 quiet minutes (change that in Settings →
     Vaani).
   * **When your agent needs your yes** (to open a browser, send
     something), the puck asks you out loud and listens. Your phone gets
     the same question; answer either. Once the puck knows your voice
     (step 8), only your voice counts: say *"yes, go ahead"*.
   * **Buying, sending, or acting on what a web page said** needs your
     spoken PIN, one digit at a time. Set it on Vaani's page, Setup, under
     **PINs**; until you do, those steps are asked on your phone.
   * **A long job** (more than a minute): the puck says it's still
     working and goes quiet, then says the answer when it's ready.
     Every question your helper gets is in the home page's list of
     conversations from the moment you ask it.
   * **The wake word** is chosen per puck in **Settings → Vaani**:
     *Okay Nabu*, *Hey Jarvis* or *Hey Mycroft*. (Hey Jarvis switched on
     but never woke our puck; if one doesn't work, go back.)
   * **The language it hears** is per puck in **Settings → Vaani**
     too: *Vaani's own (English)* unless you pick Hindi, Telugu and so
     on, or **Let Whisper guess**, which has Whisper work out the
     language of each question itself. Guessing suits a puck where
     people ask in more than one language, but on a voice across the
     room it guesses wrong often: English heard as Urdu or Telugu, and
     the answer comes back in that language. If Vaani's page shows that,
     pick the language you speak instead.
7. **Watch it work: the Vaani card.** Under **House** there's a
   Vaani card. Its line says how things stand, e.g. *kitchen listening ·
   last question 2 min ago, played*. Open it for Vaani's own page. It
   opens on **Conversations**: what was asked at each puck and what was
   said back, like a chat, one conversation per puck per person. (To
   carry one on in writing, it's in that person's list on this home
   page, marked with the puck's name.) Its **Setup** tab has:
   * **Each puck**: green while it's listening, red with the reason.
   * **A question still being worked on**, on top: *7 min so far ·
     agent still working…* or *waiting for your yes*.
   * **The last questions**, newest first, each with its steps:
     *woken → heard 0.8s → as owner (the puck's person) → agent 47s →
     spoken 0.4s → played*. The step that failed is red, so a puck that
     said nothing shows you where it stopped. *never fetched* means the
     puck didn't come for the answer, which is usually the firewall.
   * **Voices** and **PINs**, set and forgotten there.
   A question shows up the moment the puck wakes and fills in as each
   step ends, so you can ask at the puck and watch.
8. **Everyone in the house, each their own.**
   * **Settings → Vaani** (it appears once Vaani is on), **The kitchen
     puck**: tick the people it may tell apart, and pick who it answers
     as when it isn't sure. Best is a "house" person with only the
     house's accounts (add one under People first). Save. It applies
     from the next question; nothing needs restarting. A person ticked
     whose voice isn't learned yet says so. **Each person's own agent
     here** lets Asha ask her own agent while you ask yours: *asha asks
     helper*. She must be allowed it under People.
   * **Vaani's page → Setup → Voices**: pick a person and the puck, then press
     **Learn their voice**. That person says the wake word and any
     sentence at the puck, three times; the puck counts down and the
     page shows how many are left. **Forget** deletes a voice.
   * **Vaani's page → Setup → PINs**: each person's own PIN, for the steps in
     step 6 that need one.

   After that, *"what's on my calendar?"* is answered from the calendar
   of whoever asked. When the puck isn't sure, it says so and answers
   for the "house" person. Starting with *"This is Asha, …"* always
   works.


---

## Step 13 (optional) · A routine you draw once

Step 10's brief is your agent deciding each morning how to write it. A
**routine** is the steps written down once, so they run the same way
every time: *fetch the weather, my calendar, my mail and the headlines at
the same time, have the model write one short brief, send it to me.* Or: *look up
a price; if it's under my line, ask me before you make a plan.* Vidhi
keeps them.

1. **Open Vidhi.** On the home page, **Routines** in the menu. (Not there? You
   need the latest image: `sarathi image`, then `sarathi down && sarathi
   up`.) With `[house]` (Step 6), `sarathi up` prints a firewall line
   that now names port 8786; run it once, so Vidhi's page opens from your
   phone too.
2. **Install a ready one.** Under **Get more**, press **Install** beside
   **Morning brief**. It lists everything it touches; **Look inside** shows every
   step as it was drawn, read only, with anything worth a second look in
   red (for the brief: it opens your calendar signed in as you, and only
   reads it). Fill
   its blanks (your latitude and longitude, fahrenheit or celsius, which
   Gmail account: a list of the ones you connected in Setu) and press
   **Install it**. A blank that names a reading (the *Cold night warning*'s
   *Which reading*) is a list of your Prahari readings, each with its
   value now.
3. **Run it.** **Run now** on its row. Its steps hang there in order, and
   turn green as they finish. Under **Runs**, open the run:
   each step, what it gave, and why a step was skipped. The weather, calendar,
   mail and headlines are fetched at the same time; the brief comes to your
   chat. Press **Draw** to see the same run on the canvas: each box says
   what it gave last time (*✓ 31*, *✓ yes*, *– skipped*). Click a box,
   then **Try this step**, to see what it gives now: a reading is read
   and a check checks, but a question or a message is only written out,
   never sent. Under each field, *Reads as* says `{{temp}}` in words
   (*«The temperature now» (31)*).
4. **Every morning.** Press **Change**, and find **What starts it**. Type *at
   7:30 on mon-fri* and **Add** (a Samay schedule), or pick a reading,
   *below*, a number and **Add** (a Prahari watch: *start the cold night
   warning when outside-temp drops below 35*, no model). Everything that
   starts the routine is listed there, with **Remove**. The same choices
   are on Samay's page (**New schedule → Start one of my routines**) and
   Prahari's (**New watch** or **Change → Then start one of my routines**).
   Or ask in a chat: *"Start my morning brief every weekday at 7:30"*:
   your agent makes the schedule, after your yes.
5. **When a routine asks you.** A step can be **Ask me**: the run stops
   and your chat gets the question with **Yes** and **No**, or with two
   or three choices of its own (*Heat*, *Cool*, *Leave it*), or choices
   an earlier step found (*which of these three flights?*: the button
   shows the start, your answer is the whole line), or asking for a few
   words you type. A typed answer can have to be a number (*from 60 to
   80*) or a time of day (*7:30pm*): the bell's box says which, a wrong
   one gets a reply in the chat saying what it must be, and the question
   waits for a right one. Press one,
   now or hours later; the buttons
   are on a phone's ntfy notification too. For words: on the home page,
   open the bell and type in the box under the question; on Telegram,
   reply to the question's message (it ends *"Or reply to this message
   with your answer."*), or send `/routines CODE your words` with the
   code the question shows; on Vidhi's own page, type under **Waiting
   for you** and press Enter. ntfy's buttons can't take words. No answer
   in time counts as no.
6. **Draw your own.** **New routine**: add steps with the buttons along
   the top (*Call a tool*, *Ask the model*, *Check a value*, *Ask me* and the
   rest), click one to fill it in, and drag from its right dot onto
   the step that should wait for it. The bar at the bottom says what's
   wrong, or the order it will run in and what it touches. **Save**.
   A **repeat** does some steps again, every so often, until a check
   says yes, a number of times at most (*look at the temperature every
   15 minutes until it's above 68, four times at most*). Put several
   waits in *Every*, separated by commas (*15m, 30m, 1h*), and each look
   waits longer than the last. **Runs after any one of** joins two
   branches again. On an **Ask me** step, *I answer with* picks yes/no
   or buttons, lines a step found, words, a number, or a time.
7. **One routine, two places.** A schedule or a watch can fill a
   routine's blanks its own way: *"start my morning brief for Durham at
   7, and for Cary at 7:05"* is one routine and two schedules
   (`samay add morning-brief --runner vidhi --input city=Durham ...`).

8. **Change something at home, with no model.** Two ready ones work with
   Home Assistant: **Set a thermostat** and **Turn something on or off**.
   Pick your Home Assistant from the list, type the device's name there
   (*climate.upstairs*, *fan.bedroom*; ask your agent *"what are my
   thermostats called in Home Assistant?"*), and press **Install it**. Then
   press **Change**, and under **What starts it** pick `outside-temp`, *below*, 60, **Add**. It
   does nothing if the device is already so, and it looks again before it
   tells you it's done. Use these instead of a watch that asks your agent
   when the same thing should happen every time.

In any chat, `/routines` lists them and any question waiting, `/routines
run 1` starts one, and `/routines 1` says what fills its blanks, what
starts it and how it went. `/routines set 1 line=33` fills a blank,
`/routines at 1 20:00` and `/routines on 1 outside-temp below 35` start
it by itself, and `/routines drop 1 samay:ID` (the words `/routines 1`
gives) stops one.

**Which model.** A routine asks the model only where a step says *ask*;
the morning brief asks once. With `qwen3.8` the whole run takes about a
minute. If the calendar, mail or headlines can't be read,
its last line says so (*Couldn't read: mail.*): sign in to that account
again on Setu's page. For one you don't use, press **Draw**, delete its
step, and take its lines (*My unread mail …* and `{{mail}}`) out of
**Write the brief**.

**Sharing one.** A routine can be published to a marketplace, where a
reviewer reads it and signs it before anyone can install it, and you
install only what's signed by reviewers you trust. That's Vidhi's own
README (*Sharing: the marketplace*). Put a marketplace's address in
Settings → *Vidhi's marketplace*, and Vidhi's page lists what it has,
with **Get it**. To run one for others: Settings → Ports → *Vidhi's
marketplace alone* (8787), `sarathi up`, then follow *Your own
marketplace, step by step* below.

If a reviewer later finds a routine they signed was a mistake, they can
take their review back. Your Vidhi checks for that every six hours: the
routine is paused, any run of it stopped, and your chat says who took it
back and why. It won't start again as it was; if you still want it,
change it on the canvas and it's yours. A Prahari reading you installed
from the marketplace is paused the same way, within the hour (change it
with `prahari indriya edit` to keep it).

### Your own marketplace, step by step

You need: Sarathi running, and a free Tailscale account (the script
signs you in; you don't need a domain or to open your router).

1. **Run it alone.** Settings → Ports → *Vidhi's marketplace alone*:
   8787. **Save**, then `sarathi up`. Check it answers:
   `curl -s localhost:8787/market/index` prints `[]` (nothing listed
   yet).
2. **Put it on the internet.** From Vidhi's folder:
   `deploy/public-market-tailscale.sh 8787`. It asks for your password
   (sudo), and the first time it prints a Tailscale link to sign in, and
   maybe one more to allow *Funnel* for this computer: open each, allow,
   and run the script again. At the end it prints the public address,
   like `https://your-computer.your-tailnet.ts.net:10000/market/`, and
   *Its list answers: 200*. Open that address on your phone with Wi-Fi
   off: the marketplace page.
3. **Tell your house where it is.** Settings → *Vidhi's marketplace*:
   paste the address without `/market/`. **Save**, `sarathi up`.
4. **Make yourself a reviewer.** A key only for reviewing:
   `ssh-keygen -t ed25519 -C YOUR-NAME -f ~/.ssh/vidhi-review` (press
   Enter for no passphrase, or set one). Then let it approve:
   `podman exec sarathi-vidhi-market vidhi market reviewer YOUR-NAME
   "$(cat ~/.ssh/vidhi-review.pub)" --dir $HOME/.vidhi-market`.
5. **Add the other reviewers.** Each one, on their own computer,
   installs Vidhi (`uv tool install git+https://github.com/kunwarmahen/vidhi`)
   and runs the same `ssh-keygen` line with their name, then sends you
   the one line in their `~/.ssh/vidhi-review.pub` (it starts
   `ssh-ed25519`; it's fine to send it in a chat). You run step 4's
   `podman exec` line with their name and their line.
6. **Publish the keys where people can compare them.** Each reviewer
   puts their `.pub` line somewhere people already know is theirs (a
   GitHub profile, their own page). The marketplace page shows the same
   lines; somebody trusting a reviewer compares the two first.
7. **Trust your reviewers in your own house too**, so your Vidhi
   installs what they sign: `podman exec sarathi-vidhi vidhi market
   trust NAME "ssh-ed25519 AAAA…"` for each one.
8. **Review something.** Anyone sends a routine with `vidhi market
   publish FILE --to ADDRESS --as THEIR-NAME`. A reviewer sees the queue
   with `vidhi market queue --from ADDRESS`, reads one with `vidhi market
   show ID --from ADDRESS`, and signs it with `vidhi market approve ID
   --from ADDRESS --key ~/.ssh/vidhi-review --as THEIR-NAME`. It's
   listed. To take a review back later: `vidhi market revoke NAME
   --version 1 --why "what was wrong" --from ADDRESS --key
   ~/.ssh/vidhi-review --as THEIR-NAME`.

To take it off the internet: `sudo tailscale funnel --https=10000 off`.

## When something goes wrong

Start with the doctor. It asks every program how it's doing and says
what's wrong, each line with what fixes it:

```bash
sarathi doctor
```

Or on the home page: **Settings → Check → Check everything**. Red needs
fixing, amber is worth a look, green is fine. A voice you listed for
answers read aloud that Dvara doesn't have (never fetched, or added
after the image was built) is amber, with the line that fetches it. So is
a kept test that failed last night, named by its question, and a site
read through a browser (Yahoo, say) that had you signed out. It changes nothing by
itself. With **Check every morning at** on, you're told each new thing
once, and once a week what has been wrong for a week or more. Under a line the page can fix, there's a button (**Start
everything again**, **Rebuild and restart**, **Bring it back**, **Open
Setu's page**). Other fixes, like opening the firewall, you type.

**What can go?** Reminders that came and went, and watches you paused and
forgot, stay listed for ever. `sarathi tidy` lists the ones that look
finished with; `sarathi tidy --remove 1 3` removes those, and `--keep 2`
leaves one and stops listing it. On the home page, Check has a line
*things look finished with* and a button, **Look through them**: tick,
then **Remove ticked** or **Keep ticked**. Nothing active is ever listed,
and nothing goes until you say so.

**What did the models do today?** `sarathi usage` lists each program's
turns (the chat, Telegram, schedules, watches, routines) with how long
the model spent and, for a cloud model, what it cost, and Smritikosh's
own calls as it files memories. `--days 7` for the week. A local model
shows minutes and tokens, never dollars. Settings → Check → **Model use
today** shows the same on the page.

**Can I cap what the house spends?** Settings → Sarathi → *Which model
answers* → **Most a day for billed models**, say 2.50. It covers every
program together. Once the day's cloud turns reach it, the cloud model
isn't asked again until midnight. Your local model answers instead if
it's set under *When it doesn't answer*. If it isn't, the answer says
*Nothing was done: the house's $2.50 for today is spent…*. Press
**Apply**. **Minutes of answering a day** is the same idea for a local
house, but it never stops anything: Check tells you, and the morning
check says it once, the morning after.

**Is my fix in there?** `sarathi version` (or the line at the bottom of
the home page, which opens **Settings → Check → Version**) shows which
version of each project is running. A version is the day of the last
commit and that day's count: `2026.10.25.3` is the third change made on
25 October. On containers it's what the image was built from, and "2
newer in the checkout" means you changed things since. Under it,
**What's in the 2 newer** lists those changes by name, so you can see
whether your fix is one of them. **Rebuild and restart** takes them in. Each program also answers `--version`, for
example `dvara --version`.

**Check every morning at** (next to it, with a time box that says 07:30)
has Samay ask the doctor at that time each day, and you get a message
only when something is newly wrong. Once it's on, the button says
**✓ Checked by Samay, every day at** with its time in the box; to move
it, change the time and press the button again (*"Moved: every morning
at 06:45 …"*). To stop it, pause or delete that schedule on Samay's page.
Your morning might say *"gmail:personal: Google ends this sign-in Sun
25 Oct"* with what to do, while a phone you left unplugged all week
is mentioned only once. It also notices the quiet troubles: a night
with no backup (*"the newest backup is from Mon 2 Nov, 40 hours ago:
last night's didn't happen"*), memories that went missing (*"Smritikosh
holds 3 memories; it held 99 on Fri 30 Oct"*, with the restore line),
and a watch Prahari paused by itself after failing again and again.

**Everyone else gets their own check.** Anyone in the house can send
`/doctor` to the bot (or in the home page's chat). They get only what's
theirs, red first, each line with the fix they can use:

```
Your check: 1 amber
🟠 gmail:personal: Google ends this sign-in Sun 22:44
   → sign in again before then: /connect gmail as personal
🟢 $0.12 of your $1.00 today
```

A schedule of theirs that failed this morning, a watch that paused, a
phone of theirs not connected all show there. Nobody sees anyone
else's. `/doctor every morning` checks it for them at 07:30 on their own
clock (`/doctor every morning 6:45` for another time) and tells them only what's newly wrong, as your morning check
does for the house.

**Restarting in the middle of a job is safe.** Every step of a job is
saved as it happens. If you `sarathi down && sarathi up` (or the
computer restarts) while the agent is six taps into returning a parcel,
each person it was working for gets a message when it comes back:
*"I stopped part way through "return the blue kettle" (6 steps done…).
Send /carry to carry on from there."* `/carry` goes on from the last
step without redoing any, and the agent looks at the screen again first.
Yantra's own page shows a **carry on / leave it** bar. A schedule that
was running carries itself on if the restart came soon after it started;
otherwise its logbook says *interrupted*.

**What your house did.** Send `/brief`: what ran overnight that nobody
typed, what's still due today, how many watches are looking and which
stopped, what was kept about you, and what the day's model use was. No
model writes it, so it's free. `/brief every morning` sends it each day
at 7:30 (or `/brief every morning 6:45`).

**Questions you keep asking.** Ask the same thing on three different
days ("what's the temperature outside", most evenings) and one line
under the answer offers to make it a schedule at the time you usually
ask. `/repeats yes 1` makes it; `/repeats no 1` and it's never offered
again. `/repeats` lists what's waiting.

**Why did it do that?** Send `/why` on Telegram or in the home page's
chat after something happens that nobody typed (the heat came on, a
message arrived): it says which of your schedules or watches started it,
what let each step happen (your yes, a standing rule, or that this agent
may act without asking), and what it seems to have gone by about you.
`/why 2` is the one before.

**Seeing what went wrong, step by step.** When an answer isn't right,
look at what the agent actually did. Send `/steps` in the chat for your
last turn: each tool, what it was given, what came back, how long it
took, and who said yes. On Yantra's page, every answer has a **steps**
link. Dvara's page and Samay's page have a **Steps** button on each run.
To report a bug, Yantra's page and Dvara's page (for your own runs) make
a file of it. It holds what the tools read, so look before you send it.

Sarathi also tries to say what happened, and what fixes it, at the
moment it happens. The messages you're most likely to meet:

| You see | What it means | Do this |
|---|---|---|
| `Ollama is not answering at http://localhost:11434` | Ollama isn't running | `ollama serve`, or start the Ollama app |
| *The model didn't answer (nothing is listening there), so nothing was done* (in a chat) | the model stopped while things were running | start Ollama again; to have another model answer meanwhile, **Settings → Sarathi → When it doesn't answer** (`fallback` under `[model]`), **Apply** |
| *↪ qwen3.8 … didn't answer …, so gemma4:12b … answered* (under an answer) | your usual model was down and the one standing by answered | nothing, if that's fine; the next message tries your usual model first |
| `qwen3.8:latest is not pulled yet` | the model isn't downloaded | `ollama pull qwen3.8:latest` |
| `no key for anthropic: run sarathi init or set ANTHROPIC_API_KEY` | no key saved | `sarathi init --force` and paste it |
| `yantra not started: something else is listening on port 8321` | another program uses that port | **Settings → Sarathi → Ports**, change Yantra's, **Save**, **Apply** (or `port` under `[yantra]` in sarathi.toml) |
| `page exited at once (code 2)`, then a few lines | the page stopped as it started | read the lines; `--web needs the web extra` means Step 1's `uv sync --extra web` was missed |
| `clock already running at …, not started by Sarathi: left alone` | you already run Samay's clock another way | nothing: a second clock would run every schedule twice |
| `unknown key clock.onn` | a typo in sarathi.toml | fix the spelling; Sarathi never guesses |
| `that passphrase doesn't open this backup` | a different passphrase, or one chosen later (`--new-passphrase`) | the one you chose when that file was made; older files keep their own |
| `these are running and write into what a restore replaces` | `sarathi restore` with the house up | `sarathi down`, then restore, then `sarathi up` |
| `there is no backup passphrase yet` (from **Back up now** or a night's run) | no passphrase has been chosen | run `sarathi backup` once in a terminal |
| `NOT IN IT: Smritikosh's database isn't running` | the memories' database was stopped | `sarathi up`, then back up again |
| On Telegram the agent says it has no Home Assistant (or Gmail…) and tells you to connect it, though Yantra's page uses it fine | the Telegram agent's package doesn't ask for that account | **Settings → Agents**, **Change** on that agent, add `homeassistant:write` to *Accounts it needs*; there's nothing to reconnect |
| `setu connect --server …` says `asks for a token (HTTP 401); add one with --ask-token` | the server wants an API key, and has no sign-in page of its own | run it again with `--ask-token` and paste the key when asked (Step 2, *An MCP server of your own*), or put it in the token box on Setu's page |
| Saving an agent asks "*Every tool it has* takes that list away … Save anyway?" | the agent's package keeps it to a few tools (the morning brief has only the schedule tools and the phone's battery), and *Every tool it has (no list)* is ticked | **Cancel**, untick *Every tool it has* and save again. Saving anyway gives it every tool, commands and file changes included; a reader agent left that way reaches for `bash` and stops to ask you |
| An MCP server you added in Setu isn't among the boxes under *Tools it may use* | those boxes are Yantra's own tools, Samay and the phone; accounts come another way | nothing to tick: its *Accounts it needs* decides. `*:read` gives the server's reading tools; add `yourid:write` for the rest |
| The agent knows your own server is connected but uses none of its tools | the server marked none of them read-only, so all are `write`, and the agent's need is `:read` | mark the reading ones read on Setu's page (the server's card → **Its tools: which only read**), or `setu site tools yourid NAME=read`; or add `yourid:write` to *Accounts it needs* |
| Your agent asks before every change, though you're set to *Never asked* | Dvara was started without `--yolo`, so it asks about everything | **Settings → Sarathi → Dvara → Let "Never asked" work**, **Save**, then **Apply** (Step *Asked too often?*) |
| Still asked after reading your schedules or lights, though they're in *Sources they trust* | a name there isn't the server's exact name | use the name from a tool's full name in **Steps**: `homeassistant-home`, not `homeassistant` |
| `/memory` answers that the agent doesn't keep memories, and Telegram's `/` menu has no `memory` | its package doesn't remember people | **Settings → Agents**, **Change**, *Memory*: *Remembers each person*; restart Dvara for the menu (**Apply**, or `sarathi down && sarathi up`) |
| On Telegram the agent reads an email but says it can't open a link in it (a hotel's "View reservation") | the link goes to another site, and the account's tools keep to their own site | ask it what the email itself says (dates, number); to open such links, **Settings → Agents**, **Change**, tick *Open a page in its own browser* (no sign-in there), or tap the address it gives you |
| A sign-in from the chat: after your password the page never loads | that's the expected `http://127.0.0.1…` page, and Telegram's own browser may not show its address | set `[house]` (or a window address) so the sign-in runs in the window and nothing is copied; or open the link in Chrome, then copy the failing page's whole address back into the chat |
| A sign-in window shows a broken image (?) after you went to another app (an authenticator, your mail) | the phone dropped the live picture while that app was in front; the sign-in is still waiting | reload the page on the same phone and carry on; after `sarathi image`, the picture comes back by itself |
| On Telegram the agent ignores a newly connected account (or answers a greeting instead of your question), though `/tools` lists its tools | too many tools for the model's window: a local model then loses the top of the prompt | nothing to tick: past 20 tools each turn sends only the ones your message points at (plus a way to list the rest). Needs `sarathi image` once. **Settings → Agents → Change**, *Tools sent each message*: leave it *Automatic* (*Every tool, every message* turns it off) |
| `no image yet (localhost/sarathi:latest): run sarathi image first` | Podman road, image not built | `sarathi image` |
| a schedule never runs | Samay isn't running | `sarathi status`; on the process road, Samay stops with your session (Step 5 fixes that) |
| `dvara not started: dvara.telegram is set but there is no TELEGRAM_TOKEN` | the bot's token wasn't saved | `sarathi dvara` again, and paste it |
| `dvara not started: no actors file at ~/dvara/actors.toml` | dvara's list of people is missing | `sarathi dvara` writes a starter one |
| the bot never answers you | you're not in the actors file yet | Step 6, "Let yourself in" |
| a link from Dvara (`/accounts page`, a sign-in window) keeps loading on a phone | your firewall drops that port | run the `sudo ufw allow …` line `sarathi up` printed |
| `browser: this machine has Chrome …, the image …` | your Chrome updated itself after the image was built | `sarathi image`, then `sarathi up` |
| *"Your phone locked mid-task"* in the middle of a job | the screen went dark between two steps (a Sarathi from before `[phone] awake`) | `sarathi image`, then `sarathi up`; or `sarathi phone --awake always` |
| a phone question comes as a long numbered list with no photo, or the bot opens Maps' rows one by one | containers from before the picture on every question | `sarathi image`, then `sarathi up` |
| **Settings → People** shows one phone box, not one per phone | no phone has a name yet | `sarathi phone add NAME ...` for each (`sarathi phone list` says *no phones are named* until then), then reload the page |
| *"Which phones can you work?"* names only one phone, or `/phone nexus` doesn't know the name, after `sarathi phone add` | the containers were started before the names, and keep what they started with | `sarathi down && sarathi up` (or **Apply**) |
| the bot says the phone tools "aren't connected" | the agent's `[tools] allow` leaves the phone out | add `"mcp__sparsh__*"` to it; `sarathi phone ADDRESS` says which file |
| a scheduled phone run is `skipped: the phone couldn't be reached` | the phone's address changed, or it restarted (it stopped listening over Wi-Fi) | plug it in, then `sarathi phone tcpip` (or **Settings → Sarathi → Your phone → Turn on Wi-Fi from the cable**); **Apply** if it says so |
| a watch that reads a shop through the phone fails every look with `mcp server 'sparsh' exited unexpectedly … TimeoutError: timed out` (or `timed out after 30.0s`) | containers from an older Sparsh, which asked an old tab at the same address that Chrome had frozen in the background | `sarathi image`, then `sarathi up`; then `prahari look ID` comes back with a price |
| Yantra's phone panel says *No phone yet*, or *not answering over Wi-Fi*, after the phone was switched off and on | the same: a restarted phone stops listening, and its address may move | the same: plug in, **Turn on Wi-Fi from the cable**; then **use this phone** on Yantra's panel |
| `dvara not started: something else is listening on port 8770 (change dvara.port in sarathi.toml)` | another program on your computer uses that port | `sarathi dvara --port 8771` (any free number), then `sarathi up` |
| `I couldn't start that sign-in: the browser did not answer Target.createTarget` | containers from an older Sarathi: the browser had nowhere to write | update Sarathi, then `sarathi up` (it restarts what changed) |
| `I couldn't start that sign-in: no client file at …client_secret….json` | containers from an older Sarathi: Google's client file wasn't mounted | the same: update, then `sarathi up` |
| `dvara cannot start: the image has no dvara` | Podman road, image built without dvara | put dvara's folder beside the others, then `sarathi image` |
| `a Smritikosh database is already here … made with another setup's .env` | your own Smritikosh is somewhere Sarathi didn't look | `SARATHI_SMRITIKOSH=/path/to/smritikosh/.venv/bin/smritikosh-mcp sarathi smritikosh` |
| `SIGN-IN EXPIRED, sign in again: setu connect gmail --as …` | Google expired the sign-in (apps in Testing: every 7 days) | that command, or **Sign in again** on its card on Setu's page; publish your Google app to stop it (Step 2) |
| `mcp server 'gmail-…' exited unexpectedly (code 2)` | an older Yantra hiding the reason (usually the line above) | `setu list` shows the reason; `sarathi image`, then `sarathi up`, for the newer Yantra |
| `dashboard  not built: no npm here` | Node.js isn't installed | install Node.js 20 or newer, then `sarathi smritikosh` again |
| the dashboard signs you in, then shows the login page again | it was opened as `127.0.0.1:3000` | open `http://localhost:3000/dashboard/memories` instead |
| `smritikosh-ui not started: not built yet` | the dashboard was never built | `sarathi smritikosh`, then `sarathi up` |
| `smritikosh-ui not started: its build is older than the last commit to ui/` | a commit or pull changed Smritikosh's dashboard after it was built; `sarathi up` won't serve the old build, so the dashboard stops and the home page says it isn't running | `sarathi smritikosh` (or `npm run build` in Smritikosh's `ui/`), then `sarathi up` |
| `memory.via = "smritikosh" but it isn't set up yet` | sarathi.toml was edited by hand | `sarathi smritikosh` |
| `the cloud road turns memories into numbers with OpenAI, and there is no OPENAI_API_KEY` | a cloud model, and no OpenAI key for Smritikosh's meanings | paste one when asked, or `sarathi smritikosh --local` (Ollama's `nomic-embed-text`) |
| `Smritikosh already has an account 'NAME' and Sarathi doesn't know its password` | an account made by hand, without its key in Sarathi | run `sarathi smritikosh` in a terminal and type its password once |
| `memory: smritikosh, NOT ANSWERING` in `sarathi status` | Smritikosh's server is stopped | `sarathi up` |
| `memory.via is smritikosh, but the image has no Smritikosh` | containers' road, image built before `sarathi smritikosh` | `sarathi image`, then `sarathi up` |
| `ntfy not started: ntfy isn't installed here` | `[dvara] ntfy` on plain programs, with no ntfy | install it (<https://docs.ntfy.sh/install/>), or use the containers' road |
| The phone gets no notices | it can't reach your house's address, the firewall drops 8793, or the topic was typed wrong | home Wi-Fi; run the firewall line `sarathi up` prints; copy the topic from **Notices on this device** |
| *This browser shows notices only from an https address* | you opened the page at the house's `http://` address | on a phone use ntfy; on this computer open `http://127.0.0.1:8760` |
| *couldn't reach its maker's push server*, or *couldn't send a first notice* | the browser or Dvara can't reach the internet | check the connection, then press the button again |
| *Brave has this turned off* | Brave comes with Google's push service off | in Brave's settings, **Privacy and security**, turn on **Use Google services for push messaging**, restart Brave, press the button again |
| **Notices on this device** has no **Turn on** button and no reason | Dvara is older than this, or on plain programs was set up before it | rebuild with `sarathi image`; on plain programs `uv sync --extra http` in Dvara's folder; then `sarathi up` |
| The home page's icon opens *Can't reach the house* | the phone isn't on home Wi-Fi, or the computer is off | join it, then **Try again** |
| `door did not come up` or `page did not come up`, and its journal says `image platform (linux/arm64/v8) does not match` | the image was built for another machine (an older `sarathi image` after an arm64 build) | `sarathi image`, then `sarathi up` |

Each program also writes down what it printed:
`~/.local/share/sarathi/logs/page.log`, `clock.log` and `door.log` on
the process road; `journalctl --user -u sarathi-yantra` (or `-door`,
`-clock`) on the Podman road.

---

## Where your things are

| What | Where |
|---|---|
| Sarathi's settings | `~/.config/sarathi/sarathi.toml` |
| A cloud key, and Dvara's and bot's tokens | `~/.config/sarathi/secrets.env` (only you can read it) |
| Who may use the bot, and the helpers it offers | `~/dvara/actors.toml`, `~/dvara/agents/` |
| Their conversations, and their own sign-ins | `~/dvara/state/` (each person's past conversations, for the home page's list and `/chats`: `~/dvara/state/past/<name>.sqlite`) |
| Your sign-ins | Setu's folder, `~/.local/state/setu/` |
| Your schedules and their history | Samay's folder, `~/.samay/` |
| What you're watching for, and what each watch saw | Prahari's folder, `~/.prahari/` (its inlet's key: `inlet.token` there, only you) |
| Your routines, every run and what each step gave, and their questions | Vidhi's folder, `~/.vidhi/` (`serve.token` there is its page's key, only you; `reviewers` the marketplace reviewers you trust) |
| A marketplace you run for others (only with `market_port`) | `~/.vidhi-market/`: its reviewers, what waits for review, and what it lists, signed; the backup takes it |
| What was done on each phone, your phone rules, and Sparsh's page key | Sparsh's folder, `~/.sparsh/` (each phone's steps in `phones/<phone>/actions.jsonl`; `rules.toml`; `page.token`, only you) |
| What the helper remembers about you | `~/.local/state/yantra/`, or with Smritikosh on, its database (the `smritikosh-pgdata` volume) |
| Your conversations on Yantra's page, for its **history** button | `~/.local/state/yantra/conversations.sqlite` |
| Conversations kept as tests, and each night's result | `~/.local/state/yantra/tests/` (yours by agent; each person's under `people/`; last night in `last.json`) |
| Your Smritikosh key, for the helper | `~/.config/sarathi/secrets.env`, as `SMRITIKOSH_API_KEY` |
| Each person's Smritikosh key, for Dvara | `~/dvara/state/memory.json` (only you can read it) |
| Passwords of the Smritikosh accounts Sarathi made | `~/.local/share/sarathi/smritikosh-accounts.json` (only you) |
| Who in the house can sign in to the home page | `~/.local/share/sarathi/people.json` (only you; passwords kept as hashes) |
| What an agent noticed about someone, waiting for their `/remember` | `~/dvara/state/offered.json` (only you) |
| The key each person's ntfy topic is made from | `~/dvara/state/ntfy.key` (only you) |
| Which browsers show whose notices, and the key they know this house by | `~/dvara/state/webpush.json` and `webpush.key` (only you) |
| Which stopped sign-ins people were already told about | `~/dvara/state/signins.json` (only you) |
| Who chose to hear answers read aloud, and in whose voice (`/voice`) | `~/dvara/state/voice.json` (only you) |
| The voices answers are read in (plain programs) | `~/.local/share/piper/voices/` |
| What Sarathi started, and what each printed | `~/.local/share/sarathi/` |
| Your backups | `~/sarathi-backups/` (or `[backup] folder`); each a `.sarathi-backup` file only your passphrase opens |
| The backups' key (the private half sealed by your passphrase) | `~/.config/sarathi/backup-key.json` (only you) |

Sarathi doesn't move anything: each program keeps its files where it
always has. To start over with Sarathi, delete its two folders; your
accounts, schedules and memories stay (the people in the house would
need inviting again).

---

## Words used here

* **Model** — the part that reads your message and writes the answer.
* **Ollama** — a free program that runs models on your own computer.
* **API key** — a long password a cloud company gives you so your
  computer can use its model. Treat it like a password.
* **Account / connection** — one sign-in Setu keeps, like `gmail:mine`.
* **Schedule** — something Samay asks the helper to do later, or on a
  repeat.
* **Watch** — something Prahari keeps an eye on for you ("tell me when
  the price drops under $50"). It looks with no model, and wakes the
  helper only when the thing happens.
* **Inlet** — Prahari's door for things that can tell it themselves: a
  phone app, a Home Assistant automation, a webhook. Its key can only
  knock, and each person has their own.
* **Mailbox** — a mail folder Prahari keeps open, so a new mail is news
  the moment it lands, not at the next look.
* **Reading (indriya)** — one number Prahari keeps up to date (the
  outside temperature), read once for every watch that needs it, and
  answered from when you ask.
* **Routine** — a few steps you set up once in Vidhi (fetch the weather
  and your mail, have the model write a brief, send it to you), run the
  same way every time. A step can stop and ask you yes or no.
* **Port** — a number that tells your browser which program on your
  computer to talk to (8321 for the page, 8780 for Samay, 8782 for
  Prahari, 8786 for Vidhi).
* **Container** — a program running in its own sealed box, which your
  computer can restart on its own. Podman is the program that runs them.
* **Bot** — a Telegram account that a program answers instead of a
  person. @BotFather makes one and gives you its token.
* **Actors file** — dvara's list of the people it answers, and what
  each may use.
* **Memory key** — a long password (`sk-smriti-…`) that opens one
  person's memories in Smritikosh, and nobody else's. Sarathi keeps them;
  you sign in to the dashboard with a username and password instead.
