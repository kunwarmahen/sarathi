"""`sarathi tidy`: what looks finished with, and one yes to clear it.

A house that is talked to fills up. A reminder that came and went stays
on Samay's page; a watch for a bus on the 29th is still there in
January, paused; four watches stopped one evening are still being read
past a month later. None of it is broken, so nothing said so.

ONLY WHAT A DATE CAN SETTLE. No model is asked whether something is
still wanted. Three things count:

    a schedule that ran its last time 14 days ago or more
    a watch whose own last day is 7 days past, or that ended 14 days ago
    a watch or a schedule that is paused and hasn't run for 30 days

Nothing that is active is ever listed, however quiet: a watch waiting
for a hot day is doing its job in winter. Routines aren't either: one
that nothing starts may still be started from a chat.

LOOKING CHANGES NOTHING, AND A REMOVAL IS KEPT. Each one removed is
first written out whole to ``tidied.jsonl`` in Sarathi's state folder
(the newest 200), so what it said can be read and made again. Each is
looked up again at that moment: one you started again since the list was
drawn is no longer stale, and isn't touched.

SAID ONCE, THEN WEEKLY, UNTIL IT IS ANSWERED. The doctor has one amber
line for the lot, so the morning check tells it the day it is new and
again each week (doctor.news). KEEP answers it too: the thing stays and
isn't listed again, unless it changes state.

YOURS ONLY. Somebody else's reminders are theirs: only this computer's
own and the owner's are read.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from sarathi import siblings
from sarathi.config import state_dir

FORMAT = "sarathi.tidy.v1"
DAY = 86400
#: Days after which each is finished with.
DONE_DAYS, PAST_DAYS, PAUSED_DAYS = 14, 7, 30
KEPT_FILE, TIDIED_FILE = "tidy-kept.json", "tidied.jsonl"
#: How many removed things are remembered.
TIDIED_KEPT = 200
#: How long a program may take to list, or to remove one.
ASK_SECONDS = 20
WORDS = {"samay": "schedule", "prahari": "watch"}


class TidyError(Exception):
    """A program that didn't answer, or a pick that isn't on the list."""


@dataclass
class Stale:
    key: str            # samay:487a10e6
    what: str           # schedule | watch
    name: str
    why: str            # "paused, and it last looked 42 days ago"
    at: float           # since when, for the order
    state: str

    def as_json(self) -> dict[str, Any]:
        return asdict(self)


def _run(program: str, *args: str) -> tuple[int, str, str]:
    """(exit code, stdout, stderr) of one of the programs, here."""
    found = next((s for s in siblings.SIBLINGS if s.name == program), None)
    hit = siblings.locate(found) if found else None
    if hit is None:
        raise TidyError(f"{program} isn't here")
    try:
        done = subprocess.run([hit[0], *args], capture_output=True, text=True,
                              timeout=ASK_SECONDS, stdin=subprocess.DEVNULL, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise TidyError(f"{program} didn't answer ({type(exc).__name__})") from None
    return done.returncode, done.stdout, done.stderr


Run = Callable[..., tuple[int, str, str]]


def _rows(program: str, run: Run) -> list[dict]:
    code, out, err = run(program, "list", "--json")
    try:
        rows = json.loads(out) if code == 0 else None
    except ValueError:
        rows = None
    if not isinstance(rows, list):
        raise TidyError(f"{program} didn't say what it keeps"
                        + (f": {err.strip().splitlines()[-1]}" if err.strip() else ""))
    return [r for r in rows if isinstance(r, dict) and r.get("id")]


def _at(text: Any) -> float | None:
    try:
        return datetime.fromisoformat(str(text)).timestamp()
    except ValueError:
        return None


def _ago(at: float, now: float) -> str:
    return f"{int((now - at) / DAY)} days ago"


def _schedule(row: dict, now: float) -> tuple[str, float] | None:
    last = row.get("last_run") or {}
    ran = _at(last.get("ended_at") or last.get("due_at"))
    at = ran or _at(row.get("created_at"))
    if at is None:
        return None
    if row.get("state") == "done" and now - at >= DONE_DAYS * DAY:
        return f"it was for once, and ran {_ago(at, now)}", at
    if row.get("state") == "paused":
        at = max(at, _at(row.get("changed_at")) or 0)
        if now - at >= PAUSED_DAYS * DAY:
            return f"paused, and it last {'ran' if ran else 'changed'} {_ago(at, now)}", at
    return None


def _watch(row: dict, now: float) -> tuple[str, float] | None:
    state = row.get("state")
    if state not in ("paused", "ended"):
        return None
    ended, ends = _at(row.get("ended_at")), _at(row.get("ends"))
    if state == "ended" and ended is not None and now - ended >= DONE_DAYS * DAY:
        return f"it ended {_ago(ended, now)}", ended
    if ends is not None and now - ends >= PAST_DAYS * DAY:
        return f"{state}, and its last day was {_ago(ends, now)}", ends
    looked = _at((row.get("last_look") or {}).get("started_at"))
    at = looked or _at(row.get("created_at"))
    if state == "paused" and at is not None and now - at >= PAUSED_DAYS * DAY:
        return f"paused, and it last {'looked' if looked else 'changed'} {_ago(at, now)}", at
    return None


def _name(row: dict) -> str:
    words = " ".join(str(row.get("name") or row.get("prompt") or row["id"]).split())
    return words if len(words) <= 80 else words[:79] + "…"


def _look(run: Run, now: float, owners: tuple[str, ...]
          ) -> tuple[list[Stale], dict[str, dict], list[str]]:
    """(stale, oldest first; every row by key; what couldn't be asked)."""
    def ask(program: str) -> list[dict] | TidyError:
        try:
            return _rows(program, run)
        except TidyError as exc:
            return exc

    stale: list[Stale] = []
    every: dict[str, dict] = {}
    unread: list[str] = []
    with ThreadPoolExecutor(len(WORDS)) as pool:
        for program, rows in zip(WORDS, pool.map(ask, WORDS), strict=True):
            if isinstance(rows, TidyError):
                unread.append(str(rows))
                continue
            for row in rows:
                if row.get("owner") not in owners:
                    continue
                key = f"{program}:{row['id']}"
                every[key] = row
                found = (_schedule if program == "samay" else _watch)(row, now)
                if found:
                    stale.append(Stale(key, WORDS[program], _name(row), found[0], found[1],
                                       str(row.get("state"))))
    return sorted(stale, key=lambda s: s.at), every, unread


def _kept(folder: Path) -> dict[str, str]:
    """key -> the state it was in when its person said keep."""
    try:
        got = json.loads((folder / KEPT_FILE).read_text())
    except (OSError, ValueError):
        return {}
    return got if isinstance(got, dict) else {}


def look(run: Run = _run, now: float | None = None, folder: Path | None = None,
         owners: tuple[str, ...] = ("local", "owner")) -> dict[str, Any]:
    """What looks finished with, as ``sarathi.tidy.v1``. Changes nothing."""
    now = time.time() if now is None else now
    stale, _, unread = _look(run, now, owners)
    kept = _kept(folder or state_dir())
    shown = [s for s in stale if kept.get(s.key) != s.state]
    return {"format": FORMAT, "stale": [s.as_json() for s in shown],
            "kept": len(stale) - len(shown), "unread": unread}


def keep(keys: list[str], run: Run = _run, now: float | None = None,
         folder: Path | None = None, owners: tuple[str, ...] = ("local", "owner")) -> int:
    """These stay, and aren't listed again while they are as they are."""
    folder = folder or state_dir()
    stale, every, _ = _look(run, time.time() if now is None else now, owners)
    there = {s.key: s.state for s in stale}
    _all_there(keys, there)
    kept = {k: v for k, v in _kept(folder).items() if k in every}
    kept.update({k: there[k] for k in keys})
    _write(folder / KEPT_FILE, json.dumps(kept))
    return len(set(keys))


def remove(keys: list[str], run: Run = _run, now: float | None = None,
           folder: Path | None = None, owners: tuple[str, ...] = ("local", "owner")
           ) -> tuple[list[str], list[str]]:
    """(removed, what went wrong), by name. Written down before it goes."""
    now = time.time() if now is None else now
    folder = folder or state_dir()
    stale, every, _ = _look(run, now, owners)
    there = {s.key: s for s in stale}
    _all_there(keys, there)
    gone, wrong = [], []
    for key in dict.fromkeys(keys):
        program, ident = key.split(":", 1)
        _write_down(folder / TIDIED_FILE, {"at": now, "key": key, "why": there[key].why,
                                           "was": every[key]})
        try:
            code, _, err = run(program, "rm", ident)
        except TidyError as exc:
            code, err = 1, str(exc)
        if code == 0:
            gone.append(there[key].name)
        else:
            said = err.strip().splitlines()
            wrong.append(f"{there[key].name}: {said[-1] if said else 'it said nothing'}")
    return gone, wrong


def _all_there(keys: list[str], there: dict) -> None:
    missing = [k for k in keys if k not in there]
    if missing or not keys:
        raise TidyError(f"not on the list now: {', '.join(missing)}. Look again"
                        if missing else "pick at least one")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    staged = path.with_suffix(".tmp")
    fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as out:
        out.write(text)
    os.replace(staged, path)


def _write_down(path: Path, entry: dict) -> None:
    try:
        lines = path.read_text().splitlines()
    except OSError:
        lines = []
    _write(path, "\n".join([*lines[-(TIDIED_KEPT - 1):], json.dumps(entry)]) + "\n")


def picks(words: list[str], stale: list[dict]) -> list[str]:
    """The keys "1", "3-5", "all" or an id name on the list as shown."""
    out: list[str] = []
    for word in words:
        low, _, high = word.partition("-")
        if word == "all":
            out += [s["key"] for s in stale]
        elif low.isdigit() and len(low) < 4 and (not high or high.isdigit()):
            first, last = int(low), int(high or low)
            if not 1 <= first <= last <= len(stale):
                raise TidyError(f"no number {word}: there are {len(stale)}")
            out += [s["key"] for s in stale[first - 1:last]]
        else:
            hit = [s["key"] for s in stale if word in (s["key"], s["key"].split(":")[1])]
            if not hit:
                raise TidyError(f"{word!r} isn't on the list (a number, all, or an id)")
            out += hit
    return list(dict.fromkeys(out))


def counted(n: int) -> str:
    return "1 thing looks" if n == 1 else f"{n} things look"


def owners_of(config: Any) -> tuple[str, ...]:
    """Whose things are this page's: this computer's, and its owner's."""
    door = getattr(config, "door", None)
    return ("local", door.owner) if door is not None and door.owner else ("local",)


def lines(seen: dict[str, Any]) -> list[str]:
    """The list, for a terminal."""
    out = []
    stale = seen["stale"]
    if stale:
        out.append(f"{counted(len(stale))} finished with:")
        out.append("")
        for n, s in enumerate(stale, 1):
            out.append(f"{n:>3}  {s['what']:<8}  {s['name']}")
            out.append(f"               {s['why']}  ({s['key'].split(':')[1]})")
        out += ["", "remove some:  sarathi tidy --remove 1 3-5   (or all)",
                "leave some:   sarathi tidy --keep 2          (not listed again)"]
    elif not seen["unread"]:
        out.append("nothing looks finished with")
    if seen["kept"]:
        out.append(f"({seen['kept']} more you said to keep)")
    return out + [f"couldn't look: {u}" for u in seen["unread"]]
