"""Every settings file, from the owner's home page.

A person who installed Sarathi should never have to open a TOML file:
who may talk to their agents, each agent, the standing answers, Setu's
settings and each site's rules, Sarathi's own settings and its keys are
all changed from the page. The files stay the record; the page is
another way to write them.

EACH PROGRAM WRITES ITS OWN FILE, AND CHECKS IT FIRST. Sarathi parses and
writes ``sarathi.toml`` (config.parse) and ``secrets.env``. Dvara's
files go through ``dvara settings`` (people, rules, agents), Setu's
through ``setu config`` and ``setu site file``. Each refuses a change it
could not load, with the words a hand edit would have got, so the page
can never leave a file that stops a program at its next start. Sarathi
holds no logic here: it finds the program, passes the change, and shows
what came back.

FORMS, AND THE WHOLE FILE AS TEXT. The page has a form for each setting
the programs know, and an "Edit as text" view of every file for anything
else. Text goes through the same check.

THE PHONE, FROM THIS COMPUTER (``phone``). Its Wi-Fi address can be typed
like any setting, but a phone that restarted stops listening and may
move: the page's buttons run Sparsh's own ``tcpip``, ``connect`` and
``pair`` here, where the USB cable is (phone.py says why), and save the
address that answered. The containers reach it only after ``sarathi up``
gives them a new address; the same address needs no restart, since
Sparsh reconnects by itself. An iPhone is one more button, ``iphone``:
Sparsh is asked whether WebDriverAgent answers at the address, and only
then is it saved, in place of any Android (Sarathi gives out one phone).

KEYS GO IN, NEVER OUT. A cloud key or the bot's token can be typed in;
the page is only ever told whether one is set.

PRAHARI'S FLOORS, ASKED OF IT RUNNING. How often one site may be called
is kept in Prahari's own store, not a file, so the page asks Prahari's
API with its page key (``/api/floors``), the way Samay's schedules are
asked. Prahari refuses a site it can't read, in its own words.

THE OWNER'S ALONE. Every route here answers 403 to a person signed in
(home.py): these files decide what everybody else may do.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path
from typing import Any

from sarathi.config import (
    AWAKE,
    BOT_TOKEN,
    DEFAULT_NTFY_PORT,
    KEY_NAMES,
    MEMORY_ROADS,
    PHONE_NAME,
    PROVIDERS,
    ROADS,
    VOICE_NAME,
    Config,
    ConfigError,
    Door,
    House,
    NamedPhone,
    Phone,
    load,
    parse,
    read_secrets,
    render,
    save_secret,
    settings_path,
    with_phone,
    without_phone,
)

#: How long one program may take to answer.
WITHIN = 60.0
#: The keys the page may set (never read back).
KEYS = (*KEY_NAMES.values(), BOT_TOKEN)


class EditError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        super().__init__(detail)
        self.status = status


def program(name: str) -> str | None:
    from sarathi.siblings import SIBLINGS, find

    sibling = next(s for s in SIBLINGS if s.name == name)
    return find(sibling, ask=False).program


def _run(argv: list[str], stdin: str = "", env: dict | None = None,
         within: float = WITHIN) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(argv, input=stdin, capture_output=True, text=True,
                              timeout=within, env={**os.environ, **(env or {})})
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise EditError(502, f"{Path(argv[0]).name} didn't answer: {exc}") from None


# ---- Dvara's files ---------------------------------------------------------------

def _dvara(config: Config) -> list[str]:
    door = config.door
    if door is None:
        raise EditError(409, "Dvara is off: turn it on under Settings first")
    found = program("dvara")
    if found is None:
        raise EditError(409, "dvara wasn't found on this computer (see `sarathi status`)")
    return [found, "--root", str(door.path("root")), "--actors", str(door.path("actors")),
            "--state", str(door.path("state")), "--owner", door.owner]


def dvara(config: Config, args: list[str], body: Any = None, *,
          within: float = WITHIN, model: bool = False) -> dict:
    """``dvara settings ARGS`` with ``body`` (JSON, or text as is) on stdin.
    ``model``: the call asks a model, so it gets this house's own."""
    stdin = body if isinstance(body, str) else (json.dumps(body) if body is not None else "")
    which = (["--provider", config.provider] + (["--model", config.model]
                                                if config.model else [])) if model else []
    done = _run(_dvara(config) + which + ["settings", *args], stdin, within=within)
    try:
        out = json.loads(done.stdout)
    except ValueError:
        raise EditError(502, (done.stderr or done.stdout).strip()[-400:]
                        or "dvara said nothing") from None
    if not out.get("ok"):
        raise EditError(400, out.get("error") or "dvara refused it")
    return out


#: A skill made a tool: one model call, maybe a retry, and its test.
TOOL_WITHIN = 300.0


def make_tool(config: Config, agent: str, person: str, skill: str) -> dict:
    """A person's learned skill made a tool (Dvara's promoting.py): its
    script runs once as a test, and it is kept only if that passes."""
    if not person or not skill:
        raise EditError(400, "say whose skill, and which")
    return dvara(config, ["tool", agent, "--person", person, "--skill", skill],
                 within=TOOL_WITHIN, model=True).get("tool") or {}


def unmake_tool(config: Config, agent: str, person: str, skill: str) -> str:
    """The tool taken back; the skill stays a recipe."""
    if not person or not skill:
        raise EditError(400, "say whose skill, and which")
    return dvara(config, ["tool", agent, "--person", person, "--skill", skill,
                          "--remove"]).get("untool") or skill


def dvara_examples(config: Config) -> str | None:
    from sarathi.door import dvara_examples as find_examples
    from sarathi.siblings import SIBLINGS, find

    found = find(next(s for s in SIBLINGS if s.name == "dvara"), ask=False)
    where = find_examples(found)
    return str(where) if where else None


# ---- Setu's ------------------------------------------------------------------------

def setu_settings() -> dict:
    setu = program("setu")
    if setu is None:
        return {"found": False, "settings": {}, "sites": []}
    done = _run([setu, "config"])
    settings = {}
    for line in done.stdout.splitlines():
        name, _, value = line.partition(": ")
        settings[name.strip()] = None if value.strip() == "(not set)" else value.strip()
    sites = []
    from sarathi.siblings import read_status
    try:
        status = read_status(setu, "setu.status.v1")
        sites = [c["id"] for c in status.get("connectors", []) if c.get("local")]
    except (ValueError, KeyError, TypeError):
        pass
    texts = {}
    for site in sites:
        try:
            texts[site] = setu_site(site)
        except EditError:
            pass
    return {"found": True, "settings": settings,
            "sites": [{"id": s, "text": texts.get(s, "")} for s in sites]}


def setu_set(name: str, value: str | None) -> str:
    setu = program("setu")
    if setu is None:
        raise EditError(409, "setu wasn't found on this computer")
    argv = [setu, "config", name] + (["--unset"] if value in (None, "") else [value])
    done = _run(argv)
    if done.returncode:
        raise EditError(400, (done.stderr or done.stdout).strip().removeprefix("error: "))
    return done.stdout.strip()


def setu_site(site: str, text: str | None = None) -> str:
    setu = program("setu")
    if setu is None:
        raise EditError(409, "setu wasn't found on this computer")
    done = _run([setu, "site", "file", site] + (["--set"] if text is not None else []),
                text or "")
    if done.returncode:
        raise EditError(400, (done.stderr or done.stdout).strip().removeprefix("error: "))
    return done.stdout


# ---- Vaani's ------------------------------------------------------------------------
# Vaani's settings: who each puck answers, and which people it tells
# apart. Vaani writes its own file (`vaani puck`); Settings only asks.
# What the pucks did, and their voices, are on Vaani's own page.

VAANI_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def _vaani() -> str:
    found = program("vaani")
    if found is None:
        raise EditError(409, "vaani wasn't found on this computer (see `sarathi status`)")
    return found


def _vaani_json(args: list[str]) -> dict:
    done = _run([_vaani(), *args, "--json"])
    try:
        return json.loads(done.stdout)
    except ValueError:
        raise EditError(502, (done.stderr or done.stdout).strip()[-400:]
                        or "vaani said nothing") from None


def vaani_view(config: Config) -> dict:
    """Settings → Vaani: each puck's person, agent, people and each
    person's own agent there, and the
    voices known (so a person ticked with no voice yet can be said)."""
    if not config.voice_on:
        return {"on": False}
    got = _vaani_json(["runs", "--limit", "1"])
    # each puck's wake words, as the puck itself told the running Vaani
    wakes = {p.get("name"): p.get("wake_words") or {}
             for p in _vaani_json(["status"]).get("pucks", [])}
    return {"on": True, "voices": got.get("voices", []),
            "language": got.get("language", "en"), "languages": got.get("languages", {}),
            "pucks": [{**p, "wake_words": wakes.get(p.get("name"), {})}
                      for p in got.get("pucks", [])]}


def vaani_do(config: Config, body: dict) -> str:
    """{"do": "puck", "puck", "person"?, "agent"?, "people"?, "fresh_after"?,
    "wake_word"?, "follow_up"?, "agents"?, "language"?}: done by Vaani.
    ``agents`` is {person: agent}, "" for the puck's own again, each sent as
    ``--agent-for``. ``language`` is a Whisper code, "auto", or "" for Vaani's
    own [hear] one."""
    if not config.voice_on:
        raise EditError(409, "Vaani is off: turn it on under Settings → Sarathi first")
    do = body.get("do")
    names = {k: str(body.get(k) or "") for k in ("person", "puck")}
    for key in [k for k, v in names.items() if v]:
        if not VAANI_NAME.match(names[key]):
            raise EditError(400, f"{names[key]!r} isn't a {key}'s name")
    if do == "puck":
        if not names["puck"]:
            raise EditError(400, "which puck?")
        argv = ["puck", names["puck"]]
        for key in ("person", "agent"):
            if body.get(key) is not None:
                argv += [f"--{key}", str(body[key])]
        if body.get("wake_word") is not None:
            word = str(body["wake_word"]).strip()
            if not re.fullmatch(r"[A-Za-z0-9 _-]{1,40}", word):
                raise EditError(400, "a wake word the puck offers, like Hey Jarvis")
            argv += ["--wake-word", word]
        if body.get("follow_up") is not None:
            if not isinstance(body["follow_up"], bool):
                raise EditError(400, "follow_up is true or false")
            argv += ["--follow-up", "on" if body["follow_up"] else "off"]
        if body.get("language") is not None:
            language = str(body["language"]).strip()
            if not re.fullmatch(r"[a-z]{2,3}|auto|", language):
                raise EditError(400, "a language code like en or hi, auto (Whisper "
                                "guesses), or empty for Vaani's own")
            argv += ["--language", language]
        if body.get("fresh_after") is not None:
            quiet = body["fresh_after"]
            if isinstance(quiet, str) and quiet.strip().isdigit():
                quiet = int(quiet)
            if isinstance(quiet, bool) or not isinstance(quiet, int) \
                    or not 0 <= quiet <= 10080:
                raise EditError(400, "a new conversation after how many minutes? "
                                "0 (never) to 10080 (a week)")
            argv += ["--fresh-after", str(quiet)]
        if body.get("people") is not None:
            people = body["people"]
            if not isinstance(people, list) or not all(isinstance(x, str) and
                                                       VAANI_NAME.match(x) for x in people):
                raise EditError(400, "people is a list of names from People")
            argv += ["--people", ",".join(people)]
        if body.get("agents") is not None:
            agents = body["agents"]
            if not isinstance(agents, dict) or not all(
                    isinstance(k, str) and VAANI_NAME.match(k) and isinstance(v, str)
                    and (not v or VAANI_NAME.match(v)) for k, v in agents.items()):
                raise EditError(400, "agents is {person: agent}, names from People "
                                "and Agents")
            for person, agent in agents.items():
                argv += ["--agent-for", f"{person}={agent}"]
    else:
        raise EditError(400, "do: puck (voices are learned on Vaani's own page)")
    done = _run([_vaani(), *argv])
    if done.returncode != 0:
        raise EditError(400, (done.stderr or done.stdout).strip().removeprefix("error: ")
                        [-400:] or "vaani said no")
    return done.stdout.strip().splitlines()[-1] if done.stdout.strip() else "Done."


# ---- Sarathi's own -----------------------------------------------------------------

# ---- Prahari's floors -------------------------------------------------------------
#
# How often one site may be called, for the whole house (prahari floors.py).
# Prahari keeps and checks them; the page asks its running API with its
# token, the way Samay's schedules are asked (home.py, _samay), so the same
# road works whether Prahari runs as a program or in its container.

_FLOOR_SITE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,99}$")


def _prahari(config: Config, method: str, path: str, body: dict | None = None,
             env: dict[str, str] | None = None) -> dict:
    import urllib.error
    import urllib.request

    from sarathi.services import HOST

    env = os.environ if env is None else env
    if not config.watch_on:
        raise EditError(409, "Prahari is off: turn it on under Settings → Sarathi first")
    token = env.get("PRAHARI_TOKEN", "").strip()
    if not token:
        state = Path(env.get("PRAHARI_STATE", "").strip()
                     or Path.home() / ".prahari").expanduser()
        try:
            token = (state / "serve.token").read_text().strip()
        except OSError:
            raise EditError(409, "Prahari's page key wasn't found: is Prahari running? "
                                 "(sarathi up)") from None
    request = urllib.request.Request(
        f"http://{HOST}:{config.watch_port}/api/{path}", method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return json.loads(answer.read() or b"{}")
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read() or b"{}").get("detail")
        except ValueError:
            detail = None
        raise EditError(exc.code if 400 <= exc.code < 500 else 502,
                        detail or f"Prahari said {exc.code}") from None
    except (OSError, ValueError) as exc:
        raise EditError(502, f"Prahari didn't answer at port {config.watch_port}: "
                             f"{exc}") from None


def prahari_floors(config: Config) -> dict:
    """Settings → Prahari's site floors: every floor Prahari keeps."""
    if not config.watch_on:
        return {"on": False, "floors": []}
    got = _prahari(config, "GET", "floors")
    return {"on": True, "floors": got.get("floors", []), "least": got.get("least", 300)}


def prahari_floor(config: Config, body: dict) -> str:
    """{"site", "every", "why"?}: set a floor; {"remove": site}: back to the
    five minutes every call has. Prahari refuses what it can't keep."""
    removing = str(body.get("remove") or "").strip()
    if removing:
        if not _FLOOR_SITE.match(removing):
            raise EditError(400, f"{removing!r} isn't a site")
        _prahari(config, "DELETE", f"floors/{removing}")
        return f"{removing} is back to once every five minutes at most."
    got = _prahari(config, "POST", "floors",
                   {"site": str(body.get("site") or ""), "every": str(body.get("every")
                                                                       or ""),
                    "why": str(body.get("why") or "")})
    slowed = got.get("slowed") or []
    return (f"Saved: {got.get('said') or got.get('site')}."
            + ("".join(f"\n{line[0].upper()}{line[1:]}." for line in slowed)))


def sarathi_view(config: Config) -> dict:
    """sarathi.toml as the form shows it, and which keys are set."""
    door, phone = config.door, config.phone
    have = {**read_secrets(), **{k: v for k, v in os.environ.items() if k in KEYS}}
    try:
        text = settings_path().read_text()
    except OSError:
        text = ""
    return {
        "text": text, "providers": list(PROVIDERS), "roads": list(ROADS),
        "awake": list(AWAKE), "memory_roads": list(MEMORY_ROADS),
        "model": {"provider": config.provider, "model": config.model,
                  "base_url": config.base_url, "context_window": config.context_window,
                  "fallback": config.fallback},
        "yantra": {"port": config.web_port},
        "samay": {"on": config.clock_on, "port": config.clock_port},
        "vaani": {"on": config.voice_on, "port": config.voice_port,
                  "page_port": config.voice_page_port},
        "prahari": {"on": config.watch_on, "port": config.watch_port,
                    "inlet_port": config.watch_inlet_port,
                    "public_url": config.watch_public,
                    "see_model": config.watch_see_model,
                    "people": list(config.watch_people)},
        "vidhi": {"on": config.routine_on, "port": config.routine_port,
                  "market_port": config.routine_market_port,
                  "market_url": config.routine_market_url},
        "run": {"road": config.road},
        "pages": {"on": config.pages.on, "sarathi_port": config.pages.home_port,
                  "setu_port": config.pages.setu_port, "dvara_port": config.pages.door_port,
                  "sparsh_port": config.pages.sparsh_port},
        "dvara": None if door is None else {
            "port": door.port, "telegram": door.telegram, "owner": door.owner,
            "window_host": door.window_host, "window_port": door.window_port,
            "window_url": door.window_url, "ntfy": door.ntfy_port is not None,
            "ntfy_port": door.ntfy_port or DEFAULT_NTFY_PORT,
            "ntfy_url": door.ntfy_url or "", "ntfy_upstream": door.ntfy_upstream or "",
            "voices": list(door.voices), "whisper": door.whisper or "",
            "yolo": door.yolo},
        "phone": None if phone is None else {
            "address": phone.address, "wda": phone.wda, "awake": phone.awake,
            "named": [{"name": p.name, "kind": p.kind, "where": p.where, "awake": p.awake,
                       "spare": p.spare}
                      for p in phone.named]},
        "memory": {"via": config.memory},
        "backup": {"folder": config.backup.folder, "keep": config.backup.keep,
                   "also": list(config.backup.also)},
        "usage": {"day_usd": config.usage.day_usd, "day_minutes": config.usage.day_minutes},
        "house": None if config.house is None else {"name": config.house.name,
                                                    "address": config.house.address},
        "keys": {k: k in have for k in KEYS},
    }


def _voices(value, before: tuple[str, ...]) -> tuple[str, ...]:
    """Piper voices, from a list or "a, b" as typed; refused by name."""
    if value is None:
        return before
    names = value.split(",") if isinstance(value, str) else value
    if not isinstance(names, list):
        raise EditError(400, "voices are names, with commas")
    names = [str(v).strip() for v in names if str(v).strip()]
    wrong = [v for v in names if not VOICE_NAME.match(v)]
    if wrong:
        raise EditError(400, f"{', '.join(wrong)}: not a voice's name, like "
                             "hi_IN-pratham-medium (huggingface.co/rhasspy/piper-voices)")
    return tuple(dict.fromkeys(names))


def _address(value, what: str) -> str | None:
    """An http(s) address, or None for blank."""
    text = str(value or "").strip().rstrip("/")
    if text and not re.match(r"^https?://[^\s/]+(:\d+)?(/\S*)?$", text):
        raise EditError(400, f"{what} is an address like http://127.0.0.1:11435, "
                             f"not {text!r}")
    return text or None


def _num(value, what: str, *, low: int = 1, high: int = 65535) -> int | None:
    if value in (None, ""):
        return None
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise EditError(400, f"{what} must be a number, not {value!r}") from None
    if not low <= number <= high:
        raise EditError(400, f"{what} must be between {low} and {high}")
    return number


def sarathi_apply(changes: dict) -> Config:
    """Apply the form's changes to sarathi.toml: checked by reading the
    result back as `up` will, the old file kept as .bak."""
    try:
        config = load()
    except ConfigError as exc:
        raise EditError(409, str(exc)) from None
    if "model" in changes:
        m = changes["model"]
        config = replace(config, provider=m.get("provider", config.provider),
                         model=m.get("model", config.model) or None,
                         base_url=m.get("base_url", config.base_url) or None,
                         context_window=_num(m.get("context_window", config.context_window),
                                             "the context window", low=1024,
                                             high=10_000_000),
                         fallback=str(m.get("fallback", config.fallback) or "").strip())
    if "yantra" in changes:
        config = replace(config, web_port=_num(changes["yantra"].get("port"),
                                               "Yantra's port") or config.web_port)
    if "samay" in changes:
        s = changes["samay"]
        config = replace(config, clock_on=bool(s.get("on", config.clock_on)),
                         clock_port=_num(s.get("port"), "Samay's port") or config.clock_port)
    if "prahari" in changes:
        w = changes["prahari"]
        config = replace(config, watch_on=bool(w.get("on", config.watch_on)),
                         watch_port=_num(w.get("port"), "Prahari's port") or config.watch_port)
        if "inlet_port" in w:
            config = replace(config, watch_inlet_port=_num(
                w.get("inlet_port"), "Prahari's inlet port", low=0) or 0)
        if "public_url" in w:
            config = replace(config, watch_public=str(w.get("public_url") or "")
                             .strip().rstrip("/"))
        if "see_model" in w:
            config = replace(config, watch_see_model=str(w.get("see_model") or "").strip())
        if "people" in w:
            people = w.get("people") or []
            if isinstance(people, str):
                people = [n for n in people.replace(",", " ").split()]
            config = replace(config, watch_people=tuple(str(n).strip() for n in people
                                                        if str(n).strip()))
    if "vidhi" in changes:
        r = changes["vidhi"]
        config = replace(config, routine_on=bool(r.get("on", config.routine_on)),
                         routine_port=_num(r.get("port"), "Vidhi's port")
                         or config.routine_port)
        if "market_port" in r:
            config = replace(config, routine_market_port=_num(
                r.get("market_port"), "Vidhi's marketplace port", low=0) or 0)
        if "market_url" in r:
            config = replace(config, routine_market_url=str(r.get("market_url") or "")
                             .strip().rstrip("/"))
    if "vaani" in changes:
        v = changes["vaani"]
        config = replace(config, voice_on=bool(v.get("on", config.voice_on)),
                         voice_port=_num(v.get("port"), "Vaani's port") or config.voice_port,
                         voice_page_port=_num(v.get("page_port"), "Vaani's page port")
                         or config.voice_page_port)
    if "run" in changes:
        config = replace(config, road=changes["run"].get("road", config.road))
    if "pages" in changes:
        p, pages = changes["pages"], config.pages
        config = replace(config, pages=replace(
            pages, on=bool(p.get("on", pages.on)),
            home_port=_num(p.get("sarathi_port"), "the home page's port") or pages.home_port,
            setu_port=_num(p.get("setu_port"), "Setu's page's port") or pages.setu_port,
            door_port=_num(p.get("dvara_port"), "Dvara's page's port") or pages.door_port,
            sparsh_port=_num(p.get("sparsh_port"), "Sparsh's page's port")
            or pages.sparsh_port))
    if "dvara" in changes:
        d = changes["dvara"]
        if d is None or d.get("on") is False:
            config = replace(config, door=None)
        else:
            door = config.door or Door()
            ntfy = d.get("ntfy", door.ntfy_port is not None)
            config = replace(config, door=replace(
                door, port=_num(d.get("port"), "Dvara's port") or door.port,
                telegram=d.get("telegram", door.telegram) or None,
                owner=d.get("owner", door.owner) or "owner",
                window_host=d.get("window_host", door.window_host) or None,
                window_port=_num(d.get("window_port", door.window_port), "the window's port"),
                window_url=d.get("window_url", door.window_url) or None,
                ntfy_port=(_num(d.get("ntfy_port"), "ntfy's port") or door.ntfy_port
                           or DEFAULT_NTFY_PORT) if ntfy else None,
                ntfy_url=_address(d.get("ntfy_url", door.ntfy_url), "ntfy's address"),
                ntfy_upstream=_address(d.get("ntfy_upstream", door.ntfy_upstream),
                                       "the server that wakes iPhones"),
                voices=_voices(d.get("voices"), door.voices),
                whisper=_address(d.get("whisper", door.whisper), "Whisper's address"),
                yolo=d.get("yolo", door.yolo) is True))
    if "phone" in changes:
        ph = changes["phone"]
        named = config.phone.named if config.phone else ()
        config = replace(config, phone=None if ph is None or ph.get("on") is False else
                         Phone(named=named) if named else
                         Phone(address=ph.get("address") or None,
                               wda=ph.get("wda") or None,
                               awake=ph.get("awake") or None))
    if "memory" in changes:
        config = replace(config, memory=changes["memory"].get("via", config.memory))
    if "backup" in changes:
        b, kept = changes["backup"], config.backup
        also = list(kept.also)
        for path in b.get("add_also") or []:
            if path not in also:
                also.append(path)
        also = [a for a in also if a not in (b.get("drop_also") or [])]
        if "also" in b:
            also = [str(a).strip() for a in b["also"] or [] if str(a).strip()]
        copy_to = list(kept.copy_to)
        for place in b.get("add_copy_to") or []:
            if place not in copy_to:
                copy_to.append(place)
        copy_to = [c for c in copy_to if c not in (b.get("drop_copy_to") or [])]
        from sarathi.config import COPY_TO
        for place in copy_to:
            if not COPY_TO.match(place):
                raise EditError(400, f"{place!r} isn't a place to copy to: a folder here, "
                                     "or another computer's (pi.local:sarathi-backups)")
        folder = str(b.get("folder") or kept.folder).strip()
        config = replace(config, backup=replace(
            kept, folder=folder, also=tuple(also), copy_to=tuple(copy_to),
            copy_keep=kept.copy_keep if b.get("copy_keep") in (None, "") else
            _num(b.get("copy_keep"), "how many copies are kept", low=0, high=10_000),
            keep=kept.keep if b.get("keep") in (None, "") else
            _num(b.get("keep"), "how many backups are kept", low=0, high=10_000)))
    if "usage" in changes:
        u, kept = changes["usage"], config.usage
        raw = u.get("day_usd", kept.day_usd)
        try:
            day_usd = float(raw) if raw not in (None, "") else 0.0
        except (TypeError, ValueError):
            raise EditError(400, f"the most a day must be dollars, like 2.50, "
                                 f"not {raw!r}") from None
        if not 0 <= day_usd <= 100_000:
            raise EditError(400, "the most a day must be between 0 and 100000 dollars")
        config = replace(config, usage=replace(
            kept, day_usd=day_usd,
            day_minutes=_num(u.get("day_minutes", kept.day_minutes), "minutes a day",
                             low=0, high=1440) or 0))
    if "house" in changes:
        h = changes["house"]
        config = replace(config, house=None if not h or not h.get("name") else
                         House(name=str(h["name"]).strip(),
                               address=str(h.get("address") or "").strip() or None))
    return sarathi_text(render(config))


def sarathi_text(text: str) -> Config:
    """The whole of sarathi.toml as text: read as `up` reads it, then written."""
    try:
        config = parse(text, str(settings_path()))
    except ConfigError as exc:
        raise EditError(400, str(exc)) from None
    path = settings_path()
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".bak"))
    tmp = path.with_name(f".{path.name}.new")
    tmp.write_text(text)
    os.replace(tmp, path)
    return config


def phones_now(config: Config) -> dict:
    """Each phone in Settings, connected or not, AS IT IS NOW: Sparsh asked
    with the names' addresses, as Yantra and Dvara ask it. ``phones``: one
    row per named phone (connected, its model, and why not); ``one``: the
    single unnamed phone's. Asked after the card is drawn, never before,
    because an iPhone's answer can take seconds."""
    import json as _json

    from sarathi import phone as phone_cmd
    from sarathi.services import phone_env
    from sarathi.siblings import SIBLINGS, find

    phone = config.phone
    if phone is None:
        return {"phones": [], "one": None}
    found = find(next(s for s in SIBLINGS if s.name == "sparsh"), ask=False)
    if found.program is None:
        raise EditError(409, "sparsh wasn't found on this computer (see `sarathi status`)")
    code, said = phone_cmd._sparsh(found, "status", "--json", env=phone_env(config))
    try:
        data = _json.loads(said) if code == 0 else {}
    except ValueError:
        data = {}
    if code != 0 or not isinstance(data, dict):
        raise EditError(502, "sparsh status didn't answer: " + " ".join(said.split())[:200])
    seen = data.get("phones") or []
    by = {p.get("serial"): p for p in seen}
    rows = []
    for each in phone.named:
        now = by.get(each.where) or {}
        up = now.get("state") == "device"
        why = "" if up else (now.get("note") or (
            "plug it in, unlock it, and run sparsh iphone" if each.kind == "iPhone"
            else f"nothing answers at {each.where}"))
        rows.append({"name": each.name, "connected": up,
                     "model": now.get("model") or "", "why": why})
    one = None
    if not phone.named:
        ready = [p for p in seen if p.get("state") == "device"]
        one = {"connected": bool(ready),
               "model": ", ".join(p.get("model") or p.get("serial") or "?" for p in ready),
               "why": "" if ready else (
                   "attached but not ready: " + ", ".join(
                       f"{p.get('serial')} {p.get('state')}" for p in seen)
                   if seen else "no phone answers")}
    return {"phones": rows, "one": one}


def phone_step(config: Config, body: dict) -> tuple[str, bool]:
    """One of the phone card's buttons: ``tcpip``, ``connect``, ``pair``
    or ``iphone`` (module docstring). (What to say, whether `sarathi up`
    is needed)."""
    from sarathi import phone as phone_cmd
    from sarathi.siblings import SIBLINGS, find

    found = find(next(s for s in SIBLINGS if s.name == "sparsh"), ask=False)
    if found.program is None:
        raise EditError(409, "sparsh wasn't found on this computer (see `sarathi status`)")
    do = str(body.get("do") or "")
    address = str(body.get("address") or "").strip()
    name = str(body.get("name") or "").strip()
    if do == "spare":
        mine = next((p for p in (config.phone.named if config.phone else ())
                     if p.name == name), None)
        if mine is None:
            raise EditError(400, f"there is no phone called {name!r}")
        on = body.get("on") is True
        try:
            sarathi_text(render(replace(config, phone=with_phone(
                config.phone, replace(mine, spare=on)))))
        except ConfigError as exc:
            raise EditError(400, str(exc)) from None
        return ((f"{name} is a spare phone: a watch may read a page on it unasked. "
                 if on else f"{name} is not a spare phone. ") + "Apply.", True)
    if do == "remove":
        try:
            sarathi_text(render(replace(config, phone=without_phone(config.phone, name))))
        except ConfigError as exc:
            raise EditError(400, str(exc)) from None
        return (f"{name} removed. Apply; and take it out of anyone's phones in Dvara's "
                "people.", True)
    if do != "pair" and not name and config.phone is not None and config.phone.named:
        raise EditError(400, "your phones have names: say which one this is "
                             f"({', '.join(p.name for p in config.phone.named)}, or a new one)")
    if name and do in ("iphone", "tcpip", "connect", "cable"):
        return _named_step(config, found, do, name, address, body)
    if do == "pair":
        code = str(body.get("code") or "").strip()
        if not address or not code:
            raise EditError(400, "pairing needs both the address and the six digits the "
                                 "phone's 'Pair device with pairing code' screen shows")
        status, said = phone_cmd._sparsh(found, "pair", address, code)
        if status:
            raise EditError(400, said.removeprefix("sparsh: "))
        return (f"{said}. Now Connect, with the address on the Wireless debugging page "
                "itself (not the pairing one).", False)
    if do == "iphone":
        url = str(body.get("wda") or "").strip() or phone_cmd.WDA_HERE
        ok, said = phone_cmd.iphone_ready(found, url)
        if not ok:
            raise EditError(400, f"{said} -- not saved")
        old = config.phone
        sarathi_apply({"phone": {"on": True, "wda": url,
                                 "address": old.address if old else None,
                                 "awake": old.awake if old else None}})
        if old is not None and old.wda == url:
            return f"{said}. Same address as before: nothing to restart.", False
        return (f"{said}; saved, beside any Android (the one plugged in is used). Apply, "
                "so Yantra and Dvara can use the iPhone.", True)
    if do == "tcpip":
        status, address, said = phone_cmd.from_cable(found)
        if status:
            raise EditError(400, said.removeprefix("sparsh: "))
    elif do == "connect":
        if not address:
            raise EditError(400, "type the phone's address first, like 192.168.1.23:5555")
        status, said = phone_cmd._sparsh(found, "connect", address)
        if status:
            raise EditError(400, f"{said.removeprefix('sparsh: ')} -- not saved. Is the "
                                 "phone listening? Turn it on from the cable, or check its "
                                 "Wireless debugging page")
    else:
        raise EditError(400, "the phone's steps are tcpip, connect, pair and iphone")
    old = config.phone
    moved = old is None or old.address != address
    sarathi_apply({"phone": {"on": True, "address": address,
                             "wda": old.wda if old else None,
                             "awake": old.awake if old else None}})
    if moved:
        return (f"{said}; saved. Apply, so the containers reach it at {address}.", True)
    return (f"{said}. Same address as before: nothing to restart. Yantra's phone panel "
            "finds it on its next look.", False)


def _named_step(config: Config, found, do: str, name: str, address: str,
                body: dict) -> tuple[str, bool]:
    """A phone button with a name: that phone added, or put in place of
    the one by its name (``[phone.NAME]``, phone.py's ``add``)."""
    from sarathi import phone as phone_cmd

    if not PHONE_NAME.fullmatch(name):
        raise EditError(400, "a phone's name is lower case letters, digits and dashes "
                             "(nexus, asha-iphone)")
    awake = body.get("awake") or None
    if awake is not None and awake not in AWAKE:
        raise EditError(400, f"awake is one of {', '.join(AWAKE)}")
    if do == "iphone":
        url = str(body.get("wda") or "").strip() or phone_cmd.WDA_HERE
        ok, said = phone_cmd.iphone_ready(found, url)
        if not ok:
            raise EditError(400, f"{said} -- not saved")
        new = NamedPhone(name=name, wda=url, awake=awake)
    elif do == "cable":
        serial, said = phone_cmd.cable_serial(found)
        if serial is None:
            raise EditError(400, said)
        new = NamedPhone(name=name, serial=serial, awake=awake)
    else:
        if do == "tcpip":
            status, address, said = phone_cmd.from_cable(found)
        elif not address:
            raise EditError(400, "type the phone's address first, like 192.168.1.23:5555")
        else:
            status, said = phone_cmd._sparsh(found, "connect", address)
        if status:
            raise EditError(400, said.removeprefix("sparsh: ") + " -- not saved")
        new = NamedPhone(name=name, address=address, awake=awake)
    try:
        sarathi_text(render(replace(config, phone=with_phone(config.phone, new))))
    except ConfigError as exc:
        raise EditError(400, str(exc)) from None
    return (f"{said}; saved as {name} ({new.kind} at {new.where}). Apply, then give it "
            "to someone in People (their phones).", True)


def set_key(name: str, value: str) -> None:
    if name not in KEYS:
        raise EditError(400, f"the keys set here are {', '.join(KEYS)}")
    value = (value or "").strip()
    if not value or "\n" in value:
        raise EditError(400, "paste the key on one line")
    save_secret(name, value)


# ---- one look at everything --------------------------------------------------------

def snapshot(config: Config, strangers: list[str] | None = None) -> dict:
    """Everything the owner's Settings draws, each program asked once."""
    out: dict[str, Any] = {"sarathi": sarathi_view(config), "setu": setu_settings(),
                           "strangers": strangers or []}
    try:
        examples = dvara_examples(config) if config.door else None
        out["dvara"] = dvara(config, ["show"] + (["--examples", examples]
                                                 if examples else []))
        out["dvara_problem"] = None
    except EditError as exc:
        out["dvara"], out["dvara_problem"] = None, str(exc)
    return out
