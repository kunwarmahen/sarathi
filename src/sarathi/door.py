"""`sarathi dvara`: your agents for other people, and for you on your phone.

The door is dvara: one always-on service that many people (and you, from
Telegram) talk to, each as themselves, each with their own allowance,
their own accounts and their own schedules. ``sarathi dvara`` turns it on
the way ``sarathi init`` chose the model: a few questions, and files
that say what was chosen.

    sarathi dvara                        ask: which agent a Telegram bot answers as
    sarathi dvara --telegram greeter      the same, without asking
    sarathi dvara --telegram-id 8675309   you, in a new actors file, on Telegram
    sarathi dvara --window-host 100.101.102.103   Amazon/X sign-ins streamed to phones
    sarathi dvara --voices en_US-lessac-medium,hi_IN-pratham-medium   voices to read aloud in
    sarathi dvara --whisper http://127.0.0.1:11435   voice notes heard by your Whisper
    sarathi dvara --off                   stop starting it

WHAT IT WRITES, AND WHERE.

* ``[dvara]`` in sarathi.toml: on, its port, the bot's agent, and the
  voices answers are read aloud in (``voices``). On plain programs those
  voices are fetched to ``~/.local/share/piper/voices``, where Dvara
  looks; on the Podman road ``sarathi image`` puts them in the image.
* secrets.env: ``DVARA_TOKEN``, made here (dvara refuses to serve
  without one, and nobody should have to invent 48 hex digits), and
  ``TELEGRAM_TOKEN``, typed at a hidden prompt -- BotFather's token for
  your bot. Never on the command line, where it would stay in history.
* dvara's own files, ONLY WHEN THEY ARE NOT THERE: an actors file with
  you in it as the owner, and a folder of agents copied from dvara's
  own examples. Both are dvara's formats, documented in dvara's
  tutorial; Sarathi writes a starting point and never touches them again.
  The agents are dvara's examples, not Sarathi's: Sarathi has no agent
  of its own.

WHO MAY TALK TO IT is the actors file, and only that. A Telegram user
not in it gets silence, and the door writes their id in its log, where
``sarathi status`` shows it -- which is also how you find your own id:
message your bot once, and read it there.
"""

from __future__ import annotations

import getpass
import os
import urllib.request
import secrets as random
import shutil
import sys
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

from sarathi.config import (
    BOT_TOKEN,
    DEFAULT_DOOR_PORT,
    DEFAULT_NTFY_PORT,
    DOOR_TOKEN,
    VOICE_NAME,
    ConfigError,
    Door,
    load,
    read_secrets,
    render,
    save_secret,
    settings_path,
)
from sarathi.siblings import Found

#: How the door writes down a stranger, in its log (dvara's telegram.py).
STRANGER = "is not in the actors file"
#: Where a voice is fetched from (the image fetches from the same place),
#: and where Dvara looks for one on this computer.
VOICES_AT = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
VOICES_HERE = Path("~/.local/share/piper/voices")


def voice_url(name: str, suffix: str) -> str:
    """``hi_IN-pratham-medium`` -> .../hi/hi_IN/pratham/medium/<name><suffix>."""
    place, rest = name.split("-", 1)
    who, quality = rest.rsplit("-", 1)
    return f"{VOICES_AT}/{place.split('_')[0]}/{place}/{who}/{quality}/{name}{suffix}"


def fetch_voices(names: tuple[str, ...], folder: Path | None = None,
                 *, opener=urllib.request.urlopen) -> list[str]:
    """Each voice not already in ``folder``, fetched there; what was done,
    a line each. A voice that can't be fetched is said, not raised: the
    rest still read aloud."""
    folder = (folder or VOICES_HERE).expanduser()
    said = []
    for name in names:
        model = folder / f"{name}.onnx"
        if model.is_file() and model.with_name(model.name + ".json").is_file():
            continue
        folder.mkdir(parents=True, exist_ok=True)
        try:
            for suffix in (".onnx.json", ".onnx"):      # the card first: it's small
                with opener(voice_url(name, suffix), timeout=300) as answer:
                    data = answer.read()
                spare = folder / f".{name}{suffix}.part"
                spare.write_bytes(data)
                spare.replace(folder / f"{name}{suffix}")
        except OSError as exc:
            said.append(f"the voice {name} couldn't be fetched ({exc}); is the name "
                        f"right? https://huggingface.co/rhasspy/piper-voices lists them")
            continue
        said.append(f"fetched the voice {name} to {folder}")
    return said


def starter_actors(telegram_id: str | None) -> str:
    """A first actors file: the owner, and how to add the rest."""
    channel = (f'[[actor.owner.channel]]\nkind = "telegram"\nid   = {telegram_id}\n'
               if telegram_id else
               '# Your Telegram id: message your bot once, then `sarathi status`\n'
               '# shows it. Put it here and remove the #s:\n'
               '# [[actor.owner.channel]]\n# kind = "telegram"\n# id   = 8675309\n')
    return f"""\
# Who the door serves. Written once by `sarathi dvara`; it is yours now
# (dvara's format: its tutorial explains every key). Anyone not in this
# file gets no answer at all. Edits are picked up without a restart.

[actor.owner]
permissions = "ask"     # you may be asked before an agent changes anything
# Your own accounts (Gmail, Home Assistant...) from your phone too --
# the same sign-ins this computer's page uses, and /connect, /disconnect
# from the chat reach them:
# setu = "~/.local/state/setu"
# setu_manage = true

{channel}
# Someone else, with a Setu folder of their own (they connect their
# accounts from the chat with /connect gmail):
#
# [actor.priya]
# agents = ["greeter"]
# max_usd_per_day = 0.50
# setu = true
# [[actor.priya.channel]]
# kind = "telegram"
# id   = 1234567
"""


def dvara_examples(found: Found) -> Path | None:
    """dvara's own example agents, from the checkout its program lives in."""
    if found.program is None:
        return None
    checkout = Path(found.program).resolve().parent.parent.parent   # .venv/bin/dvara
    agents = checkout / "examples" / "agents"
    return agents if agents.is_dir() else None


def run(args, found: Found, *, ask: Callable[[str], str] = input,
        ask_secret: Callable[[str], str] = getpass.getpass,
        interactive: bool | None = None) -> int:
    if interactive is None:
        interactive = sys.stdin.isatty()
    try:
        config = load()
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.off:
        settings_path().write_text(render(replace(config, door=None)))
        print("Dvara is off in sarathi.toml; `sarathi down && sarathi up` to stop it")
        return 0
    if found.program is None:
        print("error: dvara was not found -- install it, or set SARATHI_DVARA=/path/to/dvara "
              "(see `sarathi status`)", file=sys.stderr)
        return 2

    door = config.door or Door()
    said: list[str] = []
    telegram = args.telegram if args.telegram is not None else door.telegram
    if args.telegram is None and interactive and not door.telegram:
        telegram = ask("Which agent should a Telegram bot answer as? "
                       "(Enter: no bot, only Dvara's HTTP address) ").strip() or None
    door = replace(door, telegram=telegram or None,
                   port=args.port or door.port or DEFAULT_DOOR_PORT,
                   window_host=getattr(args, "window_host", None) or door.window_host,
                   window_port=getattr(args, "window_port", None) or door.window_port,
                   window_url=getattr(args, "window_url", None) or door.window_url)
    asked = getattr(args, "voices", None)
    if asked is not None:
        names = tuple(dict.fromkeys(v.strip() for v in asked.split(",") if v.strip()))
        wrong = [v for v in names if not VOICE_NAME.match(v)]
        if wrong:
            print(f"error: {', '.join(wrong)}: not a voice's name, like "
                  "hi_IN-pratham-medium (https://huggingface.co/rhasspy/piper-voices)",
                  file=sys.stderr)
            return 2
        door = replace(door, voices=names)
        if config.road == "podman":
            said.append(f"voices: {', '.join(names) or 'none'} -- `sarathi image` puts "
                        "them in the image")
        else:
            said.extend(fetch_voices(names))
            said.append(f"voices: {', '.join(names) or 'none'}")
    whisper = getattr(args, "whisper", None)
    if whisper is not None:
        from sarathi.editing import EditError, _address
        try:
            door = replace(door, whisper=_address(whisper, "--whisper"))
        except EditError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        said.append(f"voice notes heard by: {door.whisper or 'a local Ollama model that hears'}")
    for key, what, said_as in (("ntfy_url", "--ntfy-url", "phones subscribe at"),
                               ("ntfy_upstream", "--ntfy-upstream", "iPhones woken through")):
        value = getattr(args, key, None)
        if value is None:
            continue
        from sarathi.editing import EditError, _address
        try:
            door = replace(door, **{key: _address(value, what)})
        except EditError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        shown = getattr(door, key)
        said.append(f"{said_as}: {shown}" if shown else
                    ("phones subscribe at the house's own address" if key == "ntfy_url"
                     else "iPhones woken through: nothing (Android needs none)"))
    ntfy = getattr(args, "ntfy", None)
    if ntfy is not None or getattr(args, "ntfy_port", None):
        door = replace(door, ntfy_port=None if ntfy is False else
                       getattr(args, "ntfy_port", None) or door.ntfy_port
                       or DEFAULT_NTFY_PORT)

    have = read_secrets()
    if DOOR_TOKEN not in have:
        save_secret(DOOR_TOKEN, random.token_hex(24))
        said.append(f"made Dvara's own token ({DOOR_TOKEN}, in secrets.env)")
    if door.telegram and BOT_TOKEN not in have:
        if os.environ.get(BOT_TOKEN):
            save_secret(BOT_TOKEN, os.environ[BOT_TOKEN])
            said.append(f"{BOT_TOKEN} from your environment saved to secrets.env "
                        "(the units cannot see your shell)")
        elif interactive:
            value = ask_secret(f"Your bot's token from BotFather ({BOT_TOKEN}; hidden as "
                               "you type; Enter to skip): ").strip()
            if value:
                save_secret(BOT_TOKEN, value)
                said.append(f"{BOT_TOKEN} saved to secrets.env (readable only by you)")
        if BOT_TOKEN not in read_secrets():
            said.append(f"no {BOT_TOKEN} yet: run `sarathi dvara` in a terminal to paste "
                        "it; until then Dvara will not start")

    actors = door.path("actors")
    if not actors.exists():
        actors.parent.mkdir(parents=True, exist_ok=True)
        actors.write_text(starter_actors(args.telegram_id))
        said.append(f"wrote {door.actors}: you, as the owner"
                    + ("" if args.telegram_id else " (your Telegram id still to add)"))
    elif args.telegram_id:
        said.append(f"{door.actors} is already there and was left alone: add your id "
                    "to it yourself")
    root = door.path("root")
    if not root.is_dir() or not any(root.iterdir()):
        examples = dvara_examples(found)
        if examples is None:
            said.append(f"no agents at {door.root}, and dvara's examples were not found "
                        "to copy: put an agent package there")
        else:
            shutil.copytree(examples, root, dirs_exist_ok=True)
            names = ", ".join(sorted(p.name for p in root.iterdir() if p.is_dir()))
            said.append(f"copied dvara's example agents to {door.root} ({names}): "
                        "replace them with your own")
    if door.telegram and not (root / door.telegram).is_dir():
        said.append(f"there is no agent {door.telegram!r} in {door.root} for the bot "
                    "to answer as")

    settings_path().write_text(render(replace(config, door=door)))
    bot = f", a Telegram bot answering as {door.telegram}" if door.telegram else ""
    if door.ntfy_port:
        said.append(f"ntfy on port {door.ntfy_port}: each person finds how to subscribe "
                    "under Notices on this device, on the home page")
    print(f"Dvara is on in {settings_path()}: port {door.port}{bot}")
    for line in said:
        print(f"  {line}")
    print("next: `sarathi down && sarathi up` (or just `sarathi up`)")
    return 0


def strangers(log_lines: list[str]) -> list[str]:
    """Who messaged the door and is not in the actors file, newest last."""
    seen: list[str] = []
    for line in log_lines:
        if STRANGER in line:
            who = line.split("telegram:", 1)[-1].split(STRANGER)[0].strip().split()[0]
            if who not in seen:
                seen.append(who)
    return seen
