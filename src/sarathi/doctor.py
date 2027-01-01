"""`sarathi doctor`: what's wrong, in plain words, and the line that fixes it.

`sarathi status` says what each piece is doing. The question a person
has when something stops working is different: *what's broken, and
what do I type?* A phone that can't open a page, an image built before
yesterday's fix, a Gmail sign-in Google ended, a schedule that failed
at 08:00 -- each of those is already known to some program here, and
each is otherwise found only by the thing it breaks.

So the doctor reads, it doesn't guess. Every line comes from a program
that knows: each sibling's own ``status --json`` (Setu's expired
sign-ins, Samay's failed runs of the last day, Sparsh's phones and the
iPhone's signature, Yantra's model and how much it really holds, Dvara's
problems), what ``up`` started and whether it is still running, Podman's
image against each checkout's last commit, the firewall, and the disk.

GREEN, AMBER, RED, AND NOTHING CHANGED. Red is broken now: something
you rely on doesn't work until it's fixed. Amber is worth a look: it
works, or nobody can tell from here, and it may not tomorrow. Green is
fine. Every red and amber line carries its fix as a command or a place
to click, and the doctor runs none of them: opening a port needs root,
a rebuild takes minutes, a sign-in needs the person. It exits 1 when
anything is red, so a script can ask it too.

A BUTTON ONLY WHERE THE PAGE CAN ALREADY DO IT. On the home page's Check
tab a line may carry ``act``: start everything again (Apply), rebuild
the image and start again, set ``context_window`` to what the model
holds, bring a Wi-Fi phone back from its cable, open Setu's page to
sign in. Each is a button the page already had somewhere, offered where
the problem is said, and pressed by the person. Nothing that needs root
or a Mac gets one.

A GOOGLE SIGN-IN'S END, BEFORE IT HAPPENS. Setu says the day each
Google sign-in will end (an app in Testing: 7 days after it was made),
and in its last three days that's an amber line here.

A SERVER THAT STOPPED ANSWERING. Setu says since when one of your
connections has had no answer, from the requests it already logged
(``down``): red once it has lasted ten minutes, amber before that and
when nobody has tried for a day, since it may be back.

WHAT'S NEW SINCE THE LAST MORNING. Samay's doctor road asks with
``news``: the answer then also says which red and amber lines weren't
there last time (``new``) and which are gone (``gone``), and the doctor
remembers this answer for the next. A phone left unplugged all week is
told once.

AND ONCE A WEEK, WHAT IS STILL WRONG. Told once is forgotten once: a
sign-in that ended on a busy morning stayed ended. So every seventh day
that answer also lists the lines that have been there a week or more
(``still``), with how many days.

THE NIGHT'S KEPT TESTS. Yantra writes what the last night's run found
(``last.json``). A test that failed is amber, by the question it asks,
until a run passes it; a suite that couldn't run is too. Samay tells the
morning something broke and then stays quiet: for days 0 of 5 passed and
this page said the house was fine.

A SITE THAT SIGNED YOU OUT. A browser connection has no sign-in to
expire, but its tools say when they meet the sign-in page (Setu's
``signed_out``). Amber until you connect again, or a week passes without
it happening: a visit that goes well isn't noted, so it can't be red.

THE HOST'S ADDRESS, AS THE CONTAINERS WERE TOLD IT. On the Podman road
each container reaches this computer at the address ``sarathi
host-address`` wrote as it started (podman.py). The router handing out a
new one moves this computer out from under them, and Ollama goes quiet in
every container at once: that's red, with Start everything again, which
writes the new address and starts them again.

THE HOUSE'S DAY, AGAINST ITS LINES. With ``[usage]`` set, the billed
dollars and minutes of answering today and yesterday (usage.py) are put
beside ``day_usd`` and ``day_minutes``: amber near the dollar ceiling, at
it (billed turns are waiting for midnight), when yesterday reached it, and
when a day went past its minutes. Yesterday's is the morning's news: the
day the house ran out is told the morning after, once.

WHAT LOOKS FINISHED WITH. A reminder long past, a watch paused and
forgotten (tidy.py): one amber line for all of them, told the morning
there is a first one and weekly after that, however the list changes.

WHAT IT CAN'T SEE, IT SAYS. ufw's rules are root's to read; the doctor
tries ``sudo -n`` (which never asks for a password) and, when that
can't, says so in amber with the line to run, instead of guessing
"open". A Google sign-in's end is known only by using it, which Setu
does once a day; the doctor reports Setu's mark, not a new try.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from sarathi.siblings import NOT_ASKED, Found, env_name

FORMAT = "sarathi.doctor.v1"
LEVELS = ("red", "amber", "green")

#: Below this, a local model's window is small for tools plus a talk.
SMALL_WINDOW = 16384
#: Free space under which something will soon fail to write.
DISK_RED, DISK_AMBER = 2 * 1024**3, 10 * 1024**3
#: A model holding this many times what Yantra plans for is room unused
#: (64000 planned on a 65536 model is the docs' own advice, not a waste).
ROOM = 1.25
#: The iPhone's signature, this close to its end, is worth a look.
WDA_DAYS = 3.0
#: A Google sign-in this close to its end (an app in Testing) too.
SIGN_IN_DAYS = 3.0
#: No answer for this long is down and not a restart; not tried for the
#: second, it may be back.
DOWN_SECONDS, DOWN_STALE = 600, 86400
#: The newest backup older than this means last night's didn't happen;
#: older than the second, the house has gone a week unsaved.
BACKUP_AMBER_HOURS, BACKUP_RED_HOURS = 30, 7 * 24
#: Memories falling below this share of the most seen lately is a loss
#: (a test once wiped the store: 99 facts, then 0), not a tidy-up; looked
#: at only once there are this many, and the most is kept this long.
MEMORY_DROP, MEMORY_AT_LEAST, MEMORY_PEAK_DAYS = 0.7, 20, 14
#: Something wrong this long is said again, this often (``news``).
STILL_DAYS = 7
#: No run of the kept tests for this long means the nights stopped.
TESTS_DAYS = 3
#: Where the doctor keeps the most memories it has seen lately.
COUNTS_FILE = "doctor-counts.json"
UP = {"do": "up", "label": "Start everything again"}
TIDY = {"do": "tidy", "label": "Look through them"}
SETU_PAGE = {"do": "page", "page": "setu", "label": "Open Setu's page"}


@dataclass
class Line:
    level: str          # red | amber | green
    about: str          # the piece: "setu", "image", "firewall"
    said: str           # what is the matter, in plain words
    fix: str = ""       # what to type or click; "" for green
    #: The page's button for it, when the page can do the fix itself:
    #: {"do": "up"|"image"|"window"|"phone"|"page"|"tidy", "label", ...}.
    act: dict | None = None

    def as_json(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Probes:
    """Everything the doctor asks of this computer beyond the siblings'
    own answers, as functions, so a test hands in its own world."""

    image: Callable[[Any], dict | None] = lambda config: image_state(config)
    firewall: Callable[[Any], dict | None] = lambda config: firewall_state(config)
    disk: Callable[[Path], int] = lambda path: shutil.disk_usage(path).free
    disk_paths: Callable[[], list[Path]] = field(default=lambda: disk_paths())
    #: The backups made, newest first (backup.listing), each with its file.
    backups: Callable[[Any], list[dict]] = field(default=lambda config: backups_made(config))
    #: The file the most memories seen lately is kept in.
    counts: Callable[[], Path] = field(default=lambda: _counts_file())
    now: Callable[[], float] = field(default=lambda: time.time())
    #: The last restore drill's answer (drill.json), or None.
    drilled: Callable[[], dict | None] = field(default=lambda: _last_drill())
    #: The last night's kept tests (Yantra's last.json), or None.
    tests: Callable[[], dict | None] = field(default=lambda: _last_tests())
    #: This computer's address now, and the one the containers were told.
    host: Callable[[], dict] = field(default=lambda: host_state())
    #: Today's and yesterday's use beside [usage] (usage.against).
    usage: Callable[[Any], tuple[dict, dict]] = field(default=lambda config: _days(config))
    #: What looks finished with (tidy.look).
    tidy: Callable[[Any], dict] = field(default=lambda config: _stale(config))


def examine(config: Any, found: list[Found], started: list[dict],
            memory: dict | None, probes: Probes | None = None) -> list[Line]:
    """Every line, red first."""
    probes = probes or Probes()
    lines: list[Line] = []
    if config is None:
        lines.append(Line("red", "sarathi", "there is no sarathi.toml yet, so nothing "
                          "here knows which model to ask", "sarathi init"))
    for f in found:
        lines += _sibling(f, config)
    lines += _started(started, config)
    if config is not None:
        if config.road == "podman":
            lines += _image(probes.image(config), config)
            lines += _host(probes.host())
        lines += _firewall(probes.firewall(config))
        lines += _memory(config, memory, probes)
        lines += _backups(probes.backups(config), probes.now())
        lines += _drilled(probes.drilled(), probes.backups(config), probes.now())
        lines += _tests(probes.tests(), probes.now())
        kept = getattr(config, "usage", None)
        if kept is not None and (kept.day_usd or kept.day_minutes):
            lines += _usage(*probes.usage(config))
        lines += _tidy(probes.tidy(config))
    lines += _disk(probes)
    return sorted(lines, key=lambda line: LEVELS.index(line.level))


def report(lines: list[Line]) -> dict[str, Any]:
    counts = {level: sum(1 for line in lines if line.level == level) for level in LEVELS}
    return {"format": FORMAT, "ok": counts["red"] == 0, **counts,
            "lines": [line.as_json() for line in lines]}


def news(answer: dict[str, Any], told: Path, now: float | None = None) -> dict[str, Any]:
    """``answer`` with ``news``: its red and amber lines that weren't in the
    last answer kept at ``told`` (``new``), the ones ``gone`` since, and,
    every STILL_DAYS, the ones there that long or more (``still``). This
    answer is kept there for the next time. A first time has everything new."""
    now = time.time() if now is None else now

    def key(line: dict) -> str:
        if line.get("about") == "tidy":        # one line, whatever is on the list
            return "tidy|"
        # "63 days ago" tomorrow is the same line
        return f"{line.get('about', '')}|" + re.sub(
            r"\d+ days ago", "days ago", str(line.get("said", "")))

    bad = [line for line in answer.get("lines", []) if line.get("level") != "green"]
    try:
        kept = json.loads(told.read_text())
    except (OSError, ValueError):
        kept = {}
    if isinstance(kept, list):         # as it was kept before ``since``
        kept = {"lines": kept}
    if not isinstance(kept, dict):
        kept = {}
    before = [x for x in kept.get("lines") or [] if isinstance(x, dict)]
    since = kept.get("since") if isinstance(kept.get("since"), dict) else {}
    was, here = {key(line) for line in before}, {key(line) for line in bad}
    since = {k: float(since.get(k) or now) for k in here}
    reminded = float(kept.get("reminded") or now)
    still: list[dict] = []
    # an hour's slack: a morning check is never to the second
    if now - reminded >= STILL_DAYS * 86400 - 3600:
        for line in bad:
            days = (now - since[key(line)] + 3600) / 86400
            if key(line) in was and days >= STILL_DAYS:
                still.append({**line, "days": int(days)})
        reminded = now
    told.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    staged = told.with_suffix(".tmp")
    staged.write_text(json.dumps({"lines": bad, "since": since, "reminded": reminded}))
    os.replace(staged, told)
    return {**answer, "news": {
        "new": [line for line in bad if key(line) not in was],
        "gone": [line for line in before if key(line) not in here],
        "still": still}}


MARK = {"red": "✗ needs fixing", "amber": "! worth a look", "green": "✓ fine"}
COLOUR = {"red": "\033[31m", "amber": "\033[33m", "green": "\033[32m"}


def text(lines: list[Line], colour: bool = False) -> str:
    counts = report(lines)
    head = (f"{counts['red']} to fix, {counts['amber']} worth a look, "
            f"{counts['green']} fine")
    out = [head, ""]
    for line in lines:
        mark = MARK[line.level]
        if colour:
            mark = f"{COLOUR[line.level]}{mark}\033[0m"
        out.append(f"{mark}  {line.about}: {line.said}")
        if line.fix:
            out.append(f"      fix: {line.fix}")
    return "\n".join(out)


# ---- what each sibling says ------------------------------------------------------


def _sibling(f: Found, config: Any) -> list[Line]:
    s = f.sibling
    if f.program is None:
        if s.optional:
            return []
        return [Line("red", s.name, f"not found on this computer ({s.role})",
                     f"install it, or set {env_name(s)}=/path/to/{s.program}")]
    if f.error:
        return [Line("red", s.name, f"found, but it didn't answer: {f.error}",
                     f"{f.program} status")]
    if f.said == NOT_ASKED or f.status is None:
        return []
    read = READERS.get(s.name)
    return read(f.status, config) if read else []


def _yantra(data: dict, config: Any) -> list[Line]:
    lines = [Line("red", "model", problem, _model_fix(problem),
                  act=_window(_held(problem)) if _held(problem) else None)
             for problem in data.get("problems") or []]
    provider, model = data.get("provider"), data.get("model")
    local = data.get("local") or {}
    if provider == "ollama" and local.get("answering") and local.get("pulled"):
        holds, plans = local.get("holds"), data.get("context_window")
        if holds is None:
            lines.append(Line(
                "amber", "model", f"Ollama doesn't say how many tokens {model} holds, so "
                f"its own default applies -- often less than the {plans} Yantra plans "
                f"for, and past it the start of a talk (the tools first) is dropped "
                f"without a word",
                "use a model made with a num_ctx (as qwen3.8-64k is), and set "
                "[model] context_window to it in Settings → Sarathi"))
        elif holds < SMALL_WINDOW:
            lines.append(Line(
                "amber", "model", f"{model} holds {holds} tokens: a connection with many "
                f"tools (Notion brings 65) and a long talk may not fit",
                "a model made with num_ctx 65536, then [model] context_window = 65536"))
        elif plans and holds > plans * ROOM:
            lines.append(Line(
                "amber", "model", f"{model} holds {holds} tokens but Yantra plans for "
                f"{plans}, so long talks are shortened sooner than they need to be",
                f"Settings → Sarathi → [model] context_window = {holds}",
                act=_window(holds)))
        if not any(line.level != "green" for line in lines):
            lines.append(Line("green", "model", f"{model} is pulled and answering"
                              + (f"; it holds {holds} tokens" if holds else "")))
    elif provider and not lines:
        lines.append(Line("green", "model", f"{provider} {model} (a cloud model isn't "
                          f"tried here: that costs a call)"))
    return lines


def _held(problem: str) -> int | None:
    """The tokens a "holds N tokens but Yantra plans for M" problem names."""
    if "OLLAMA_CONTEXT_WINDOW=" not in problem:
        return None
    said = problem.split("OLLAMA_CONTEXT_WINDOW=", 1)[1].split(",")[0].strip()
    return int(said) if said.isdigit() else None


def _window(tokens: int) -> dict:
    return {"do": "window", "value": tokens, "label": f"Set it to {tokens} and restart"}


def _model_fix(problem: str) -> str:
    if "ollama serve" in problem:
        return "ollama serve (or: systemctl start ollama)"
    if "ollama pull" in problem:
        return "ollama pull " + problem.split("ollama pull ", 1)[1].rstrip(")")
    if "OLLAMA_CONTEXT_WINDOW=" in problem:
        holds = problem.split("OLLAMA_CONTEXT_WINDOW=", 1)[1].split(",")[0]
        return f"Settings → Sarathi → [model] context_window = {holds}"
    return ""


def _setu(data: dict, config: Any) -> list[Line]:
    rows = data.get("connections") or []
    lines = [Line("red", "setu", f"{c.get('ref')}: the sign-in stopped working "
                  f"(the site ended it); your agents can't use it",
                  f"setu connect {c.get('connector')} --as {c.get('account')}, "
                  f"or sign in again on Setu's page", act=SETU_PAGE)
             for c in rows if c.get("expired")]
    now = time.time()
    for c in rows:
        end = _epoch(c.get("ends"))
        if c.get("expired") or end is None or end - now > SIGN_IN_DAYS * 86400:
            continue
        when = time.strftime("%a %d %b %H:%M", time.localtime(end))
        lines.append(Line(
            "amber", "setu", f"{c.get('ref')}: Google ends this sign-in {when} (an app "
            f"in Testing signs you out 7 days after you sign in)",
            f"sign in again before then: setu connect {c.get('connector')} --as "
            f"{c.get('account')}; or publish the Google app, then `setu config "
            f"google-published on`", act=SETU_PAGE))
    lines += [_signed_out(c) for c in rows if c.get("signed_out") and not c.get("expired")]
    lines += [_down(c, now) for c in rows if c.get("down") and not c.get("expired")]
    lines += [Line("amber", "setu", str(p), "") for p in data.get("problems") or []]
    if not lines:
        lines.append(Line("green", "setu", f"{len(rows)} account"
                          f"{'s' * (len(rows) != 1)}, none marked stopped "
                          f"(Setu tries each sign-in once a day)"))
    return lines


def _signed_out(c: dict) -> Line:
    """One website connection whose tools met its sign-in page."""
    return Line("amber", "setu", f"{c.get('ref')}: the site had you signed out when your "
                "agents last said so; until you sign in again they may not be able to read it",
                f"setu connect {c.get('connector')} --as {c.get('account')}, or sign in "
                "again on Setu's page", act=SETU_PAGE)


def _down(c: dict, now: float) -> Line:
    """One connection whose server has stopped answering."""
    from urllib.parse import urlparse

    down = c["down"]
    since, last = _epoch(down.get("since")) or now, _epoch(down.get("last")) or now
    said = str(down.get("said") or "")
    host = (urlparse(str((c.get("server") or {}).get("url") or "")).hostname
            or urlparse(str(c.get("base_url") or "")).hostname or "its site")

    def day(at: float) -> str:
        return time.strftime("%a %d %b %H:%M", time.localtime(at))

    stale = now - last > DOWN_STALE
    words = (f"{c.get('ref')}: {host} isn't answering "
             f"({'nothing there' if said == 'failed' else f'HTTP {said}'}), since "
             f"{'' if down.get('whole') else 'at least '}{day(since)}; your agents can't use it")
    if stale:
        words = (f"{c.get('ref')}: {host} wasn't answering when last tried, {day(last)}; "
                 "it may be back")
    fix = (f"check that {host} is on and reachable from this computer" if said == "failed" else
           f"a web server answers at {host} but the program behind it doesn't: start that "
           "program again")
    if (c.get("server") or {}).get("url"):
        fix += (f"; if it has moved: setu connect --server NEW-ADDRESS --id "
                f"{c.get('connector')} --as {c.get('account')}")
    else:
        fix = f"nothing to change here if {host} is having trouble; otherwise check your network"
    return Line("red" if not stale and now - since >= DOWN_SECONDS else "amber",
                "setu", words, fix)


def _samay(data: dict, config: Any) -> list[Line]:
    if config is not None and not config.clock_on:
        return []
    if not data.get("serving"):
        return [Line("red", "samay", "Samay isn't running: nothing scheduled runs",
                     "sarathi up", act=UP)]
    recent = data.get("recent") or {}
    lines = [Line("amber", "samay",
                  f"a schedule {row.get('outcome', 'failed').replace('_', ' ')} at "
                  f"{_when(row.get('at'))}: \"{row.get('prompt')}\""
                  + (f" -- {row['summary']}" if row.get("summary") else ""),
                  "Samay's page (Your pages) shows the run and its schedule")
             for row in recent.get("named") or []]
    more = int(recent.get("failed") or 0) - len(lines)
    if more > 0:
        lines.append(Line("amber", "samay", f"and {more} more failed runs in the last "
                          f"{recent.get('hours', 24)} hours", "Samay's page"))
    if not lines:
        runs = recent.get("runs")
        lines.append(Line("green", "samay", "Samay is running" + (
            f"; {runs} run{'s' * (runs != 1)} in the last day, none failed"
            if isinstance(runs, int) else "")))
    return lines


def _prahari(data: dict, config: Any) -> list[Line]:
    if config is not None and not getattr(config, "watch_on", True):
        return []
    if not data.get("serving"):
        return [Line("red", "prahari", "Prahari isn't running: no watch looks or "
                     "hears a knock", "sarathi up", act=UP)]
    # paused by Prahari itself, not by a person: gone quiet, and nobody knows
    lines = [Line("amber", "prahari", f"Prahari paused the {item.get('kind', 'watch')} "
                  f"\"{item.get('name')}\" by itself: {item.get('why')}",
                  "Prahari's page: Mend or Resume it, or say so in a chat")
             for item in data.get("stopped_itself") or [] if isinstance(item, dict)]
    return lines or [Line("green", "prahari", "Prahari is watching")]


def _vidhi(data: dict, config: Any) -> list[Line]:
    if config is not None and not getattr(config, "routine_on", True):
        return []
    if not data.get("serving"):
        return [Line("red", "vidhi", "Vidhi isn't running: no routine starts, and a "
                     "run waiting on your answer stays waiting", "sarathi up", act=UP)]
    waiting = (data.get("runs") or {}).get("waiting") or 0
    if waiting:
        return [Line("amber", "vidhi", f"{waiting} routine run{'s' * (waiting != 1)} "
                     "waiting for your answer", "/routines")]
    return [Line("green", "vidhi", "Vidhi is running routines")]


def _vaani(data: dict, config: Any) -> list[Line]:
    if config is not None and not getattr(config, "voice_on", False):
        return []
    if data.get("problem"):
        return [Line("red", "vaani", f"Vaani can't start: {data['problem']}",
                     "vaani init, then vaani key")]
    lines = [Line("amber", "vaani", f"the {p['name']} puck has no key file",
                  "vaani key FLASH.bin (from `vaani backup`)")
             for p in data.get("pucks") or [] if p.get("key") != "readable"]
    if not data.get("serving"):
        lines.insert(0, Line("red", "vaani", "Vaani isn't listening: the pucks light up "
                             "and nobody answers", "sarathi up", act=UP))
        return lines
    # running is not listening: each puck says whether it is held, and why not
    lines += [Line("red", "vaani", f"the {p['name']} puck isn't listening: "
                   f"{p.get('problem') or 'not reached'}",
                   "if Home Assistant still has it, delete it there; else "
                   "`podman logs sarathi-vaani`")
              for p in data.get("pucks") or [] if p.get("listening") is False]
    if not lines:
        names = ", ".join(p["name"] for p in data.get("pucks") or [])
        lines.append(Line("green", "vaani", f"Vaani is listening ({names})"))
    return lines


def _dvara(data: dict, config: Any) -> list[Line]:
    lines = [Line("amber", "dvara", str(p), "") for p in data.get("problems") or []]
    if not data.get("serving"):
        lines.insert(0, Line("red", "dvara", "Dvara isn't serving: Telegram and the "
                             "home page's chat get no answer", "sarathi up", act=UP))
    elif not lines:
        lines.append(Line("green", "dvara", "Dvara is serving"))
    # on Podman its voices are the image's (_image); here, this computer's
    if config is not None and config.road != "podman" and data.get("voice"):
        lines += _voices_here(data["voice"], _wanted_voices(config))
    return lines


def _wanted_voices(config: Any) -> tuple[str, ...]:
    door = getattr(config, "door", None)
    return tuple(door.voices) if door is not None else ()


def _voices_here(voice: dict, wanted: tuple[str, ...]) -> list[Line]:
    """Whether Dvara can read answers aloud on this computer, and has
    every voice `[dvara] voices` asks for. None asked for: nothing said."""
    if not wanted:
        return []
    fix = f"sarathi dvara --voices {','.join(wanted)}"
    if not voice.get("speaks"):
        return [Line("amber", "voice", "Dvara can't read answers aloud: "
                     f"{voice.get('why') or 'no voice here'}", fix)]
    missing = [v for v in wanted if v not in (voice.get("voices") or [])]
    if missing:
        return [Line("amber", "voice", f"Dvara has no {', '.join(missing)} voice here, "
                     "which [dvara] voices asks for", fix)]
    return [Line("green", "voice", f"Dvara reads answers aloud ({', '.join(wanted)})")]


def _sparsh(data: dict, config: Any) -> list[Line]:
    lines = []
    phones = {p.get("serial"): p for p in data.get("phones") or []}
    for each in data.get("named") or []:
        if not isinstance(each, dict) or not each.get("name"):
            continue
        phone = phones.get(each.get("where")) or {}
        if phone.get("state") == "device":
            lines.append(Line("green", "phone", f"{each['name']} is connected"))
            continue
        iphone = each.get("kind") == "iPhone"
        lines.append(Line(
            "amber", "phone", f"{each['name']} isn't connected"
            + (f": {phone['note']}" if phone.get("note") else ""),
            "plug it in, unlock it, then `sparsh iphone`" if iphone else
            "plug it in by cable, then Bring it back (or `sparsh tcpip`)",
            act=None if iphone else {"do": "phone", "name": each["name"],
                                     "label": "Bring it back (plugged in first)"}))
    wda = data.get("wda") or {}
    left = wda.get("days_left")
    if isinstance(left, (int, float)) and left <= 0:
        lines.append(Line("red", "phone", "the iPhone's WebDriverAgent signature ran "
                          "out: the iPhone can't be worked until it's rebuilt",
                          "on the Mac: ./build-wda-on-mac.sh, then `sparsh iphone WDA.ipa`"))
    elif isinstance(left, (int, float)) and left < WDA_DAYS:
        lines.append(Line("amber", "phone", wda.get("note") or "the iPhone's "
                          "signature runs out soon",
                          "on the Mac: ./build-wda-on-mac.sh, then `sparsh iphone WDA.ipa`"))
    if data.get("adb") not in (None, "ok"):
        lines.append(Line("amber", "phone", str(data["adb"]), ""))
    return lines


READERS: dict[str, Callable[[dict, Any], list[Line]]] = {
    "yantra": _yantra, "setu": _setu, "samay": _samay, "prahari": _prahari,
    "vidhi": _vidhi, "dvara": _dvara, "sparsh": _sparsh, "vaani": _vaani}


def _epoch(at: Any) -> float | None:
    if not at:
        return None
    try:
        from datetime import datetime

        return datetime.fromisoformat(str(at)).timestamp()
    except ValueError:
        return None


def _when(at: str | None) -> str:
    if not at:
        return "some time today"
    try:
        from datetime import datetime

        return datetime.fromisoformat(at).astimezone().strftime("%a %H:%M")
    except ValueError:
        return at


# ---- what `up` started -----------------------------------------------------------


def _started(started: list[dict], config: Any) -> list[Line]:
    if config is None:
        return []
    if not started:
        return [Line("amber", "running", "nothing `sarathi up` starts is running",
                     "sarathi up")]
    lines = []
    for row in started:
        if row.get("alive"):
            continue
        last = next((x for x in reversed(row.get("log") or []) if x.strip()), "")
        lines.append(Line("red", row["name"], "stopped" + (f"; its log ends: {last.strip()}"
                                                          if last else ""),
                          "sarathi up (`sarathi status` shows the end of its log)",
                          act=UP))
    alive = sum(1 for row in started if row.get("alive"))
    if alive:
        lines.append(Line("green", "running", f"{alive} of {len(started)} pieces "
                          f"`sarathi up` started are running"))
    return lines


# ---- the image, on the podman road -----------------------------------------------


def image_state(config: Any) -> dict | None:
    """The image's age against each checkout's last commit, and the
    containers still on an older image."""
    from sarathi import podman, version

    if not podman.image_exists():
        return {"exists": False}
    created = podman.run(["podman", "image", "inspect", podman.IMAGE, "--format",
                          "{{.Created.Unix}}"]).stdout.strip()
    try:
        made = int(created)
    except ValueError:
        return None
    # the voices it was built with (a label); an image from before it: unknown
    label = podman.run(["podman", "image", "inspect", podman.IMAGE, "--format",
                        '{{index .Config.Labels "sarathi.voices"}}']).stdout.strip()
    voices = None if label in ("", "<no value>") else label.split()
    # rolled back: what the newer image held isn't news, only what came after it
    left = version.set_aside(made)
    newer = []
    try:
        repos = podman.checkouts()
    except Exception:
        repos = {}
    memory = config.smritikosh.path() if config is not None else None
    if memory is not None and (memory / ".git").exists():
        repos[podman.MEMORY_CHECKOUT] = memory
    for name, repo in repos.items():
        said = podman.run(["git", "-C", str(repo), "log", "-1",
                           "--format=%h %ct"]).stdout.split()
        if len(said) == 2 and said[1].isdigit() and int(said[1]) > (left or made):
            newer.append(f"{name} {said[0]}")
    newest = podman.image_id(podman.IMAGE)
    behind = []
    for name, unit in podman.UNITS.items():
        if name in podman.SERVICE_UNITS + podman.OWN_IMAGE or not podman.active(unit):
            continue
        # only containers made from Sarathi's image: the memory store's
        # databases run their own (Postgres, Neo4j), which `image` never builds
        made_from = podman.run(["podman", "container", "inspect", unit, "--format",
                                "{{.ImageName}}"]).stdout.strip()
        if made_from == podman.IMAGE and podman.image_id(unit) not in ("", newest):
            behind.append(name)
    return {"exists": True, "made": made, "newer": newer, "behind": behind,
            "voices": voices, "set_aside": left}


def _image(state: dict | None, config: Any = None) -> list[Line]:
    if state is None:
        return [Line("amber", "image", "Podman didn't say when the image was built", "")]
    if not state.get("exists"):
        return [Line("red", "image", "there is no image yet, and the podman road runs "
                     "everything from it", "sarathi image",
                     act={"do": "image", "label": "Build it and start everything"})]
    lines = []
    if state.get("set_aside"):
        made, left = (time.strftime("%a %d %b %H:%M", time.localtime(state[k]))
                      for k in ("made", "set_aside"))
        lines.append(Line("amber", "image", f"rolled back: the house runs the image of {made}, "
                          f"not the newer one of {left}",
                          "sarathi rollback returns to it; or fix the code, commit, then "
                          "sarathi image && sarathi up"))
    if state.get("newer"):
        lines.append(Line("amber", "image", "the image is older than the code: "
                          + ", ".join(state["newer"]) + " came after it",
                          "sarathi image && sarathi up",
                          act={"do": "image", "label": "Rebuild and restart (minutes)"}))
    if state.get("behind"):
        lines.append(Line("amber", "image", "still running an older image: "
                          + ", ".join(state["behind"]), "sarathi up (it restarts them)",
                          act=UP))
    wanted = _wanted_voices(config) if config is not None else ()
    missing = [v for v in wanted if state.get("voices") is not None
               and v not in state["voices"]]
    if missing:
        lines.append(Line("amber", "voice", f"the image has no {', '.join(missing)} "
                          "voice: [dvara] voices changed after it was built",
                          "sarathi image && sarathi up",
                          act={"do": "image", "label": "Rebuild and restart (minutes)"}))
    if not lines:
        built = time.strftime("%a %d %b %H:%M", time.localtime(state["made"]))
        lines.append(Line("green", "image", f"built {built}, newer than every checkout"))
    return lines


# ---- the firewall, for phones on the house network ------------------------------


def firewall_state(config: Any) -> dict | None:
    """None when no page is published beyond this computer; else which
    firewall, the ports, and which of them it lets in (None: can't read)."""
    from sarathi import podman

    shown = podman.house_ports(config)
    if shown is None:
        return None
    host, ports = shown
    wall = podman.firewall()
    state = {"host": host, "ports": ports, "wall": wall, "open": None,
             "command": "\n".join(podman.firewall_note(config)[1:]).strip()}
    if wall == "ufw":
        said = _quiet(["sudo", "-n", "ufw", "status"])
        state["open"] = ufw_open(said) if said is not None else None
    elif wall == "firewalld":
        said = _quiet(["firewall-cmd", "--list-ports"])
        state["open"] = ({int(p.split("/")[0]) for p in said.split()
                          if p.split("/")[0].isdigit()} if said is not None else None)
    return state


def _quiet(argv: list[str]) -> str | None:
    """A command's output, or None when it can't run without asking."""
    try:
        done = subprocess.run(argv, capture_output=True, text=True, timeout=5,
                              check=False, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout if done.returncode == 0 else None


def ufw_open(said: str) -> set[int]:
    """Ports ``ufw status`` lets in: "8770,8775/tcp", "8790:8799/tcp"."""
    found: set[int] = set()
    for line in said.splitlines():
        if "ALLOW" not in line:
            continue
        first = line.split()[0].split("/")[0]
        for part in first.split(","):
            low, _, high = part.partition(":")
            if low.isdigit() and (not high or high.isdigit()):
                found.update(range(int(low), int(high or low) + 1))
    return found


def _firewall(state: dict | None) -> list[Line]:
    if state is None:
        return []
    ports = state["ports"]
    if state["wall"] is None:
        return [Line("green", "firewall", "no firewall is on, so phones in the house "
                     "reach the pages")]
    if state["open"] is None:
        return [Line("amber", "firewall", f"{state['wall']} is on, and its rules need root "
                     f"to read; if a phone can't open a page on {state['host']}, these "
                     f"ports are shut: {', '.join(map(str, ports))}", state["command"])]
    shut = [p for p in ports if p not in state["open"]]
    if shut:
        return [Line("red", "firewall", f"{state['wall']} keeps phones in the house off "
                     f"{', '.join(map(str, shut))}: those pages just spin on a phone",
                     state["command"])]
    return [Line("green", "firewall", f"{state['wall']} lets the house reach every page")]


# ---- memory and disk -------------------------------------------------------------


def _memory(config: Any, memory: dict | None, probes: Probes | None = None) -> list[Line]:
    if memory is None or not config.remembers_in_smritikosh:
        return []
    if memory.get("up") is False:
        return [Line("red", "memory", "Smritikosh isn't answering: nothing is remembered "
                     "or recalled", "sarathi up", act=UP)]
    count = memory.get("memories")
    if isinstance(count, int) and probes is not None:
        peak, at = _peak(probes.counts(), count, probes.now())
        if peak >= MEMORY_AT_LEAST and count < peak * MEMORY_DROP:
            return [Line("red", "memory", f"Smritikosh holds {count} memories; it held "
                         f"{peak} on {time.strftime('%a %d %b', time.localtime(at))}. That "
                         f"is a loss, not a tidy-up",
                         "put them back from last night's backup: sarathi backup list, "
                         "then sarathi restore FILE --only smritikosh")]
        return [Line("green", "memory", f"Smritikosh is answering, {count} memories")]
    return [Line("green", "memory", "Smritikosh is answering")]


def _counts_file() -> Path:
    from sarathi.config import state_dir
    return state_dir() / COUNTS_FILE


def _peak(path: Path, count: int, now: float) -> tuple[int, float]:
    """The most memories seen in the last ``MEMORY_PEAK_DAYS``, and when,
    with today's count taken in. Kept in ``path``; a file that can't be
    read starts over, never an error."""
    try:
        kept = json.loads(path.read_text())
        peak, at = int(kept["peak"]), float(kept["at"])
    except (OSError, ValueError, KeyError, TypeError):
        peak, at = count, now
    if count >= peak or now - at > MEMORY_PEAK_DAYS * 86400:
        peak, at = count, now
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        staged = path.with_suffix(".tmp")
        staged.write_text(json.dumps({"peak": peak, "at": at}))
        os.replace(staged, path)
    except OSError:
        pass
    return peak, at


def _last_drill() -> dict | None:
    from sarathi import drill
    from sarathi.config import state_dir
    return drill.last(state_dir() / drill.RECORD)


def _drilled(last: dict | None, backups: list[dict], now: float) -> list[Line]:
    """Whether a backup has been opened lately (drill.py): a backup never
    put back is a backup nobody knows works."""
    from sarathi import drill
    if not backups:
        return []
    if last is None:
        return [Line("amber", "drill", "no backup has been opened to see that it comes "
                     "back", "sarathi backup drill (it asks the passphrase; nothing live is "
                     "touched)")]
    days = (now - float(last.get("at") or 0)) / 86400
    when = time.strftime("%a %d %b", time.localtime(float(last.get("at") or 0)))
    if not last.get("ok"):
        why = "; ".join((last.get("problems") or [])[:2]) or "something was missing"
        return [Line("red", "drill", f"the last drill ({when}) found a backup that "
                     f"doesn't all come back: {why}", "sarathi backup drill shows it again; "
                     "make a new one with sarathi backup")]
    if days > drill.DUE_DAYS:
        return [Line("amber", "drill", f"the last drill was {when}, {days:.0f} days ago",
                     "sarathi backup drill")]
    return [Line("green", "drill", f"drilled {when}: "
                 f"{last.get('memories') if last.get('memories') is not None else 'no'} "
                 f"memories and {last.get('places', 0)} places came back")]


def _last_tests() -> dict | None:
    """Yantra's summary of the last night's kept tests, each failed one
    with the question it asks; None when nothing ran or nothing is kept."""
    import tomllib

    from sarathi.home import tests_root
    try:
        last = json.loads((tests_root() / "last.json").read_text())
    except (OSError, ValueError):
        return None
    if not isinstance(last, dict) or last.get("format") != "yantra.tests.v1":
        return None
    for row in last.get("suites") or []:
        try:
            cases = tomllib.loads((Path(row["suite"]) / "cases.toml").read_text())
            row["asks"] = {c["id"]: str(c.get("user_message") or "")
                           for c in cases.get("case") or []}
        except (OSError, ValueError, KeyError, TypeError):
            pass                       # named by their ids instead
    return last


def _tests(last: dict | None, now: float) -> list[Line]:
    """Whether the conversations kept as tests still go well."""
    rows = (last or {}).get("suites") or []
    if last is None or not rows:
        return []
    lines, failed = [], 0
    for row in rows:
        whose = f"{row.get('agent') or 'an agent'}'s"
        if row.get("error"):
            lines.append(Line("amber", "tests", f"{whose} kept tests couldn't run: "
                              f"{str(row['error'])[:200]}", "yantra --tests shows it again"))
            continue
        asks = row.get("asks")
        # one deleted since the run isn't failing any more
        red = [i for i in row.get("red") or [] if asks is None or i in asks]
        if not red:
            continue
        failed += len(red)

        def name(i: str, asks: dict = asks or {}, row: dict = row) -> str:
            # somebody else's question is theirs: only its id
            said = "" if row.get("person") else " ".join(asks.get(i, "").split())
            return f'"{said[:60]}{"…" * (len(said) > 60)}"' if said else i

        lines.append(Line(
            "amber", "tests", f"{len(red)} of {row.get('cases', 0)} of {whose} kept tests "
            f"failed: {'; '.join(name(i) for i in red[:5])}"
            + (f"; and {len(red) - 5} more" if len(red) > 5 else ""),
            "see why on the Kept tests card; delete one that no longer matters"))
    at = _epoch(last.get("at"))
    if at is not None and now - at > TESTS_DAYS * 86400:
        when = time.strftime("%a %d %b", time.localtime(at))
        lines.append(Line("amber", "tests", f"the kept tests last ran {when}",
                          "Run them every night, on the Kept tests card (or yantra --tests)"))
    if not lines:
        lines.append(Line("green", "tests", f"all {last.get('cases', 0)} kept tests passed "
                          "the last time they ran" if not failed and last.get("green")
                          else "no kept test is failing"))
    return lines


def backups_made(config: Any) -> list[dict]:
    from sarathi import backup
    try:
        rows = backup.listing(config.backup.path())
    except OSError:
        return []
    for row in rows:
        try:
            row["mtime"] = Path(row["path"]).stat().st_mtime
        except OSError:
            row["mtime"] = 0.0
    return rows


def _backups(rows: list[dict], now: float) -> list[Line]:
    """Whether last night's backup happened: the newest one's age."""
    if not rows:
        return [Line("amber", "backup", "no backup of the house has been made yet: a disk "
                     "that dies takes the accounts, conversations and memories with it",
                     "sarathi backup, then Settings → Backups → every night")]
    newest = rows[0]
    hours = (now - float(newest.get("mtime") or 0)) / 3600
    said = f"the newest backup is from {newest.get('made')}"
    if hours > BACKUP_RED_HOURS:
        return [Line("red", "backup", f"{said}, {hours / 24:.0f} days ago: nothing since "
                     "has been saved", "sarathi backup now; then see why the nightly one "
                     "stopped (Samay's page: the backup schedule's last run)")]
    if hours > BACKUP_AMBER_HOURS:
        return [Line("amber", "backup", f"{said}, {hours:.0f} hours ago: last night's "
                     "didn't happen", "Samay's page: the backup schedule's last run says "
                     "why; sarathi backup makes one now")]
    return [Line("green", "backup", f"{said} ({len(rows)} kept)")]


def disk_paths() -> list[Path]:
    home = Path.home()
    paths = [home]
    containers = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share") \
        / "containers"
    if containers.exists():
        paths.append(containers)
    return paths


def _disk(probes: Probes) -> list[Line]:
    seen: dict[int, tuple[int, Path]] = {}      # one line per disk
    for path in probes.disk_paths():
        try:
            seen.setdefault(os.stat(path).st_dev, (probes.disk(path), path))
        except OSError:
            continue
    lines = []
    for free, path in seen.values():
        size = f"{free / 1024**3:.1f} GB free where {path} is"
        if free < DISK_RED:
            lines.append(Line("red", "disk", size + ": logs, pictures and sign-ins "
                              "will fail to save", "free some space (podman image prune "
                              "clears old images)"))
        elif free < DISK_AMBER:
            lines.append(Line("amber", "disk", size, "podman image prune clears unnamed images, "
                              "every project's"))
        else:
            lines.append(Line("green", "disk", size))
    return lines


def _days(config: Any) -> tuple[dict, dict]:
    from sarathi import usage

    return (usage.day(config, 0, memory=False)["against"],
            usage.day(config, 1, memory=False)["against"])


SETTINGS_USAGE = "Settings → Sarathi → Which model answers, if the line should move"


def _usage(today: dict, yesterday: dict) -> list[Line]:
    """The house's day against [usage] (usage.against)."""
    lines: list[Line] = []
    ceiling, spent = today["day_usd"], today["billed_usd"]
    if today["usd_reached"]:
        lines.append(Line("amber", "usage", f"the billed models have come to ${spent:.2f} "
                          f"today, the house's ${ceiling:.2f} a day: billed turns wait for "
                          "midnight (a local model standing by answers them)", SETTINGS_USAGE))
    elif today["usd_near"]:
        lines.append(Line("amber", "usage", f"the billed models have come to ${spent:.2f} of "
                          f"today's ${ceiling:.2f}", "sarathi usage says which programs"))
    if yesterday["usd_reached"]:
        lines.append(Line("amber", "usage", f"yesterday the billed models reached the house's "
                          f"${yesterday['day_usd']:.2f} a day (${yesterday['billed_usd']:.2f}): "
                          "turns after that went to a standby or weren't answered",
                          "sarathi usage --days 2 says which programs"))
    for name, d in (("today", today), ("yesterday", yesterday)):
        if d["minutes_passed"]:
            lines.append(Line("amber", "usage", f"{d['minutes']:.0f} minutes of answering "
                              f"{name}, past the house's {d['day_minutes']} a day",
                              "sarathi usage says which programs"))
    if not lines:
        said = []
        if ceiling:
            said.append(f"${spent:.2f} billed of ${ceiling:.2f} a day")
        if today["day_minutes"]:
            said.append(f"{today['minutes']:.0f} of {today['day_minutes']} minutes")
        lines.append(Line("green", "usage", "today: " + ", ".join(said)))
    return lines


def _stale(config: Any) -> dict:
    from sarathi import tidy

    return tidy.look(owners=tidy.owners_of(config))


def _tidy(seen: dict) -> list[Line]:
    """One line for everything that looks finished with; none for none."""
    from sarathi import tidy

    stale = seen.get("stale") or []
    if not stale:
        return []
    names = ", ".join(f"\"{s['name'][:40]}\"" for s in stale[:3])
    more = f" and {len(stale) - 3} more" if len(stale) > 3 else ""
    return [Line("amber", "tidy", f"{tidy.counted(len(stale))} finished with: {names}{more}",
                 "sarathi tidy lists them; you choose what goes", TIDY)]


def host_state() -> dict:
    from sarathi import podman

    return {"now": podman.this_address(), "told": podman.written_host_address()}


def _host(state: dict) -> list[Line]:
    """Whether the containers still look for this computer where it is."""
    now, told = state.get("now"), state.get("told")
    if told is None:
        return [Line("amber", "host", "the containers haven't been told this computer's "
                     "address yet, so Ollama may not answer them", "sarathi up", UP)]
    if now is None:
        return [Line("amber", "host", f"this computer has no address on a network right "
                     f"now; the containers look for it at {told}")]
    if now != told:
        return [Line("red", "host", f"this computer's address moved from {told} to {now}: "
                     "the containers still look for it at the old one, so Ollama doesn't "
                     "answer them", "sarathi up (it tells them, and starts them again)", UP)]
    return [Line("green", "host", f"the containers reach this computer at {now}")]
