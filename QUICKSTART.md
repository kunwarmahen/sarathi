# Quick start

From nothing to a helper that answers you, on one page. You need Linux and
`git`.

## 1. Choose who answers

**A model on your own computer.** Free, and your words stay on your
machine. Needs a good graphics card, and the model is a large download.
Install [Ollama](https://ollama.com),
then make a model with room for a long talk:

```bash
ollama pull qwen3.8:latest
printf 'FROM qwen3.8:latest\nPARAMETER num_ctx 32768\n' > Modelfile
ollama create helper -f Modelfile
```

**A model in the cloud.** Nothing to install, a little money per question.
Get an API key from Anthropic or OpenAI and keep it to hand.

## 2. Get the programs

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # only if you don't have uv
mkdir -p ~/agent && cd ~/agent
for p in yantra setu samay sarathi; do git clone https://github.com/kunwarmahen/$p; done
(cd yantra && uv sync --extra web)
(cd setu && uv sync --all-packages)
(cd samay && uv sync)
(cd sarathi && uv sync)
alias sarathi=~/agent/sarathi/.venv/bin/sarathi
```

## 3. Start

```bash
sarathi init      # which model? pick `helper`, or paste your key
sarathi up        # starts everything
sarathi home      # prints one link
```

Open the link `sarathi home` prints, and bookmark it (later, with Dvara
on, **Install as an app** under your name gives it an icon). On that page, open
**Yantra** and ask it something:

> What can you do for me?

The first answer is slow while the model loads. The next ones are quicker.

## 4. Give it something of yours

On the same page, open **Setu** and connect an account. Gmail needs a
one-time setup of about ten minutes at Google
([how](https://github.com/kunwarmahen/setu#2-make-your-own-google-sign-in-client)).
Then try:

> Anything in my mail today that needs me?

> Every weekday at 8, tell me if anything in my mail needs me.

It tells you what it will do and when, and waits for your yes.

## If something is wrong

```bash
sarathi doctor    # what's wrong, and the line that fixes each
```

`sarathi down` stops everything. `sarathi up` starts it again.

## Next

Telegram and your family, your phone, a voice, watches and routines are
all optional. [The tutorial](TUTORIAL.md) adds them one at a time. Do one
thing first: `sarathi backup`, so a dead disk doesn't take it all.
