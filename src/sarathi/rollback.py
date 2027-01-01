"""``sarathi rollback``: the house back on the image before this one.

``sarathi image`` keeps the image it replaced (podman.PREVIOUS). This swaps
the two names and lets ``up`` restart what runs the other image.

A SWAP, NOT A DELETE. The image left behind takes the other name, so the
same command goes forward again. A build after going back then keeps the
good image as the one before it, and not the bad one.

THE IMAGE GOES BACK, NOTHING ELSE. The ``sarathi`` command runs from its
checkout, and sarathi.toml, conversations and every program's files stay as
they are. Most of that an older program reads, or passes over.

MEMORY'S TABLES DON'T GO BACK. Smritikosh's container brings its tables up
to its own code before it serves, and an older one stops at tables it
doesn't know. So going back past a commit that added some is refused, with
the files named, unless told ``--anyway``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sarathi import podman, version
from sarathi.config import Config, ConfigError

#: Where Smritikosh keeps each step its tables have taken.
TABLES = "alembic/versions"


def _images() -> tuple[dict[str, Any], dict[str, Any]]:
    """(the image in use, the one kept beside it), or why there aren't two."""
    now, other = version.image_build(podman.IMAGE), version.image_build(podman.PREVIOUS)
    if now is None:
        raise ConfigError(f"no image yet ({podman.IMAGE}): run `sarathi image` first")
    if other is None:
        raise ConfigError("there is no image to go back to: `sarathi image` keeps the one "
                          "it replaces, from the second build on")
    if podman.image_id(podman.IMAGE) == podman.image_id(podman.PREVIOUS):
        raise ConfigError("the image kept as the one before is the one already in use")
    return now, other


def new_tables(config: Config, now: dict[str, Any], other: dict[str, Any]) -> list[str]:
    """The table steps in the image in use that the other doesn't have."""
    repo = version.checkouts(config).get(podman.MEMORY_CHECKOUT)
    ours, theirs = (i["projects"].get(podman.MEMORY_CHECKOUT) for i in (now, other))
    if not config.remembers_in_smritikosh or not (repo and ours and theirs):
        return []
    said = version._git(["git", "-C", str(repo), "diff", "--name-only", "--diff-filter=A",
                         theirs["commit"], ours["commit"], "--", TABLES])
    return [Path(line).name for line in said.stdout.splitlines()] \
        if said.returncode == 0 else []


def what_changes(config: Config, now: dict[str, Any], other: dict[str, Any]) -> list[str]:
    back = other["made"] < now["made"]
    lines = [f"{'back' if back else 'forward'} to the image of {version._day(other['made'])}, "
             f"from the one of {version._day(now['made'])}"]
    if not now["projects"] or not other["projects"]:
        return [*lines, "  one of them was built before images said their commits, so what "
                        "differs can't be listed"]
    repos = version.checkouts(config)
    same = 0
    for name in dict.fromkeys([*now["projects"], *other["projects"]]):
        ours, theirs = now["projects"].get(name), other["projects"].get(name)
        if ours and theirs and ours["commit"] == theirs["commit"]:
            same += 1
            continue
        if not theirs or not ours:
            lines.append(f"  {name:<11}" + ("not in that image" if ours else
                                            "only in that image"))
            continue
        lines.append(f"  {name:<11}{ours['version'] or ours['commit']} -> "
                     f"{theirs['version'] or theirs['commit']}")
        since, until = (theirs, ours) if back else (ours, theirs)
        for c in version.changes(repos[name], since["commit"], until["commit"]) \
                if name in repos else []:
            lines.append(f"  {'':<11}{'-' if back else '+'} {c['commit']:<9}{c['subject']}")
    if same:
        lines.append(f"  {same} project{'s' * (same != 1)} the same in both")
    return lines


def swap() -> None:
    """The two names change places. IMAGE names a working image at every
    moment, so a stop in between still leaves ``up`` something to start."""
    now, other = podman.image_id(podman.IMAGE), podman.image_id(podman.PREVIOUS)
    for image, name in ((other, podman.IMAGE), (now, podman.PREVIOUS)):
        done = podman.run(["podman", "tag", image, name])
        if done.returncode != 0:
            podman.run(["podman", "tag", now, podman.IMAGE])
            raise ConfigError(f"podman didn't name the image {name}: {done.stderr.strip()}")


def rollback(config: Config, show: bool = False, anyway: bool = False) -> tuple[list[str], bool]:
    if config.road != "podman":
        raise ConfigError("rollback is for the containers' road, which runs an image. Plain "
                          "programs run their checkouts: go back there with git")
    now, other = _images()
    lines = what_changes(config, now, other)
    tables = new_tables(config, now, other)
    if tables:
        lines.append(f"memory would not start: its tables have had {', '.join(tables)}, "
                     "which that image doesn't know")
    if show:
        return [*lines, "nothing changed: `sarathi rollback` does it"
                + (" only with --anyway" if tables else "")], True
    if tables and not anyway:
        return [*lines, "nothing changed. `sarathi rollback --anyway` does it, with no memory "
                        "until you go forward again"], False
    swap()
    try:
        said, ok = podman.up(config)
    except ConfigError:
        swap()                      # refused before anything restarted: the names as they were
        raise
    lines += ["", *said, ""]
    if not ok:
        lines.append("not everything came up: `sarathi doctor` says what")
    lines.append("sarathi.toml, conversations and the `sarathi` command itself are as they were")
    lines.append("`sarathi rollback` again returns to the image you left")
    return lines, ok
