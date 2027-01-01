"""`sarathi rollback`: the image before this one, back in use.

The bias is A SWAP THAT LOSES NOTHING: both images keep a name whatever
happens, a refusal changes nothing, and memory is never stopped by
surprise. git is real; podman is a small table of names.
"""

from __future__ import annotations

import json
import subprocess

import pytest

from sarathi import cli, podman, rollback, version
from sarathi.config import Config, ConfigError, Pages
from test_version import commit, git

CONFIG = Config("ollama", road="podman", pages=Pages(on=False))


@pytest.fixture
def house(world, monkeypatch):
    """Two images of one project (named smritikosh), and what `up` did."""
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    repo = world / "memory"
    repo.mkdir()
    git(repo, "init", "-q")
    monkeypatch.setattr(version, "checkouts", lambda _c: {"smritikosh": repo})

    class House:
        tags: dict[str, str] = {}
        images: dict[str, tuple[int, dict]] = {}
        ups: list[str] = []
        ok, refuse, fail_tag = True, "", ""

        def image(self, name: str, tag: str, made: int) -> None:
            self.tags[tag] = name
            self.images[name] = (made, {"smritikosh": version.commit(repo)})

    it = House()
    it.tags, it.images, it.ups, it.repo = {}, {}, [], repo
    real = podman.run

    def run(argv, **kw):
        if argv[:3] == ["podman", "image", "inspect"]:
            ref = next(a for a in argv if a.startswith("localhost/"))
            if ref not in it.tags:
                return subprocess.CompletedProcess(argv, 125, "", "not known")
            name = it.tags[ref]
            made, projects = it.images[name]
            label = json.dumps({"format": version.BUILD_FORMAT, "projects": projects})
            out = name if "{{.Id}}" in argv else f"{made} {json.dumps({version.LABEL: label})}"
            return subprocess.CompletedProcess(argv, 0, out + "\n", "")
        if argv[:2] == ["podman", "tag"]:
            if argv[3] == it.fail_tag:
                return subprocess.CompletedProcess(argv, 1, "", "no space")
            it.tags[argv[3]] = argv[2]
        if argv[0] in ("podman", "systemctl"):
            return subprocess.CompletedProcess(argv, 0, "", "")
        return real(argv, **kw)

    def up(_config):
        if it.refuse:
            raise ConfigError(it.refuse)
        it.ups.append(it.tags[podman.IMAGE])
        return ["yantra up"], it.ok

    monkeypatch.setattr(podman, "run", run)
    monkeypatch.setattr(podman, "up", up)
    commit(repo, "the first")
    it.image("old", podman.PREVIOUS, 1000)
    commit(repo, "a bad idea")
    it.image("new", podman.IMAGE, 2000)
    return it


NEW = {podman.IMAGE: "new", podman.PREVIOUS: "old"}
OLD = {podman.IMAGE: "old", podman.PREVIOUS: "new"}


def test_it_goes_back_and_the_same_command_goes_forward(house):
    lines, ok = rollback.rollback(CONFIG)
    assert ok and house.tags == OLD and house.ups == ["old"]
    assert lines[0].startswith("back to") and any("- " in x and "a bad idea" in x for x in lines)
    got = version.report(CONFIG)
    assert got["image"]["set_aside"] == 2000 and "rolled back" in version.headline(got)
    lines, ok = rollback.rollback(CONFIG)
    assert ok and house.tags == NEW and house.ups == ["old", "new"]
    assert lines[0].startswith("forward to") and any("+ " in x for x in lines)
    assert version.report(CONFIG)["image"]["set_aside"] is None


def test_show_changes_nothing(house):
    lines, ok = rollback.rollback(CONFIG, show=True)
    assert ok and house.tags == NEW and not house.ups and "nothing changed" in lines[-1]


def test_no_image_before_and_the_same_one_twice_are_said(house):
    house.tags[podman.PREVIOUS] = "new"
    with pytest.raises(ConfigError, match="already in use"):
        rollback.rollback(CONFIG)
    del house.tags[podman.PREVIOUS]
    with pytest.raises(ConfigError, match="no image to go back to"):
        rollback.rollback(CONFIG)
    with pytest.raises(ConfigError, match="git"):
        rollback.rollback(Config("ollama", road="process"))


def test_going_back_past_memorys_new_tables_is_refused_unless_told(house, monkeypatch):
    monkeypatch.setattr(Config, "remembers_in_smritikosh", property(lambda _s: True))
    (house.repo / rollback.TABLES).mkdir(parents=True)
    (house.repo / rollback.TABLES / "0033_more.py").write_text("x")
    commit(house.repo, "more tables")
    house.image("new", podman.IMAGE, 3000)
    lines, ok = rollback.rollback(CONFIG)
    assert not ok and house.tags == NEW and not house.ups
    assert any("0033_more.py" in x for x in lines)
    _, ok = rollback.rollback(CONFIG, anyway=True)
    assert ok and house.ups == ["old"]
    assert rollback.rollback(CONFIG)[1] and house.tags == NEW     # forward needs no asking


def test_when_up_refuses_the_names_go_back(house):
    house.refuse = "the image has no dvara"
    with pytest.raises(ConfigError, match="no dvara"):
        rollback.rollback(CONFIG)
    assert house.tags == NEW


def test_a_name_podman_wont_give_leaves_the_house_as_it_was(house):
    house.fail_tag = podman.PREVIOUS
    with pytest.raises(ConfigError, match="no space"):
        rollback.rollback(CONFIG)
    assert house.tags == NEW and not house.ups


def test_something_that_didnt_come_up_is_said_and_the_command_fails(house, monkeypatch, capsys):
    house.ok = False
    monkeypatch.setattr(cli, "load", lambda: CONFIG)
    assert cli.main(["rollback"]) == 1
    assert "sarathi doctor" in capsys.readouterr().out
