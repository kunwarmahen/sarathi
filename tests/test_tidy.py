"""`sarathi tidy`: what looks finished with, and one yes to clear it.

The bias is A THING STILL WANTED, GONE. So: nothing active is ever
listed, somebody else's never is, one started again since the list was
drawn isn't touched, and what goes is written down whole first.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from sarathi import cli, doctor, tidy
from sarathi.home import Home, HomeServer
from test_doctor import CONFIG, lines
from test_home import GOOD, ask, get

NOW = 1_800_000_000.0


def ago(days: float) -> str:
    return datetime.fromtimestamp(NOW - days * 86400, UTC).isoformat()


def schedule(ident, state, days, **kw):
    return {"id": ident, "owner": "owner", "prompt": f"say {ident}", "state": state,
            "runner": "dvara", "created_at": ago(100), "changed_at": "",
            "last_run": {"ended_at": ago(days)}, **kw}


def watch(ident, state, days, **kw):
    return {"id": ident, "owner": "owner", "name": f"see {ident}", "state": state,
            "created_at": ago(100), "last_look": {"started_at": ago(days)}, **kw}


class House:
    """Samay and Prahari, answering ``list`` and ``rm``."""

    def __init__(self, samay=(), prahari=()):
        self.rows = {"samay": list(samay), "prahari": list(prahari)}
        self.removed, self.deaf = [], ()

    def __call__(self, program, *args):
        if program in self.deaf:
            raise tidy.TidyError(f"{program} didn't answer (TimeoutExpired)")
        if args[0] == "list":
            return 0, json.dumps(self.rows[program]), ""
        self.removed.append((program, args[1]))
        self.rows[program] = [r for r in self.rows[program] if r["id"] != args[1]]
        return 0, "", ""


def keys(house, tmp_path, **kw):
    return [s["key"] for s in tidy.look(house, NOW, tmp_path, **kw)["stale"]]


def test_only_what_a_date_settles_is_listed(tmp_path):
    house = House(
        samay=[schedule("past", "done", 20), schedule("justdone", "done", 3),
               schedule("quiet", "active", 90), schedule("stopped", "paused", 45),
               schedule("stoppednow", "paused", 1),
               schedule("edited", "paused", 45, changed_at=ago(2)),
               schedule("never", "paused", 0, last_run=None)],
        prahari=[watch("bus", "paused", 20, ends=ago(10)), watch("old", "paused", 31),
                 watch("new", "paused", 29), watch("summer", "active", 90, ends=ago(10)),
                 watch("ended", "ended", 90, ended_at=ago(15)),
                 watch("endednow", "ended", 90, ended_at=ago(2))])
    assert sorted(keys(house, tmp_path)) == [
        "prahari:bus", "prahari:ended", "prahari:old", "samay:never", "samay:past",
        "samay:stopped"]
    why = {s["key"]: s["why"] for s in tidy.look(house, NOW, tmp_path)["stale"]}
    assert why["samay:past"] == "it was for once, and ran 20 days ago"
    assert why["prahari:bus"] == "paused, and its last day was 10 days ago"
    assert house.removed == []


def test_somebody_elses_are_not_listed_and_cannot_be_removed(tmp_path):
    house = House(samay=[schedule("hers", "done", 60, owner="asha")])
    assert keys(house, tmp_path) == []
    with pytest.raises(tidy.TidyError, match="not on the list"):
        tidy.remove(["samay:hers"], house, NOW, tmp_path)
    assert house.removed == []


def test_one_that_goes_is_written_down_whole_first(tmp_path):
    house = House(prahari=[watch("old", "paused", 31, then="tell me"), watch("b", "paused", 40)])
    gone, wrong = tidy.remove(["prahari:old"], house, NOW, tmp_path)
    assert gone == ["see old"] and wrong == [] and house.removed == [("prahari", "old")]
    kept = json.loads((tmp_path / tidy.TIDIED_FILE).read_text())
    assert kept["was"]["then"] == "tell me"
    assert (tmp_path / tidy.TIDIED_FILE).stat().st_mode & 0o077 == 0


def test_one_started_again_since_the_list_was_drawn_stays(tmp_path):
    house = House(prahari=[watch("old", "paused", 31), watch("b", "paused", 31)])
    picked = keys(house, tmp_path)
    house.rows["prahari"][0]["state"] = "active"
    with pytest.raises(tidy.TidyError, match="prahari:old"):
        tidy.remove(picked, house, NOW, tmp_path)
    assert house.removed == [], "not even the other one: look again"


def test_kept_is_not_listed_until_its_state_changes(tmp_path):
    house = House(prahari=[watch("old", "paused", 31)])
    tidy.keep(["prahari:old"], house, NOW, tmp_path)
    seen = tidy.look(house, NOW, tmp_path)
    assert seen["stale"] == [] and seen["kept"] == 1
    house.rows["prahari"][0].update(state="ended", ended_at=ago(15))
    assert keys(house, tmp_path) == ["prahari:old"]


def test_one_program_that_is_deaf_does_not_hide_the_other(tmp_path):
    house = House(samay=[schedule("past", "done", 20)])
    house.deaf = ("prahari",)
    seen = tidy.look(house, NOW, tmp_path)
    assert [s["key"] for s in seen["stale"]] == ["samay:past"]
    assert seen["unread"] == ["prahari didn't answer (TimeoutExpired)"]


def test_picks_are_numbers_ranges_ids_or_all():
    stale = [{"key": f"samay:{x}"} for x in ("a1", "b2", "c3", "12345678")]
    assert tidy.picks(["1", "2-3", "2"], stale) == ["samay:a1", "samay:b2", "samay:c3"]
    assert tidy.picks(["12345678"], stale) == ["samay:12345678"]
    assert len(tidy.picks(["all"], stale)) == 4
    for wrong in ("5", "0", "3-2", "zz"):
        with pytest.raises(tidy.TidyError):
            tidy.picks([wrong], stale)


def test_the_doctor_has_one_line_and_tells_it_once_then_weekly(tmp_path):
    def answer(*names):
        seen = {"stale": [{"name": n} for n in names]}
        return doctor.report(lines(config=CONFIG, tidy=lambda c: seen))

    line = next(x for x in answer("a", "b", "c", "d")["lines"] if x["about"] == "tidy")
    assert line["level"] == "amber" and line["act"]["do"] == "tidy"
    assert line["said"] == '4 things look finished with: "a", "b", "c" and 1 more'
    assert not [x for x in answer()["lines"] if x["about"] == "tidy"]
    told = tmp_path / "told.json"
    assert len(doctor.news(answer("a", "b"), told, NOW)["news"]["new"]) == 1
    assert doctor.news(answer("b"), told, NOW + 86400)["news"]["new"] == []
    still = doctor.news(answer("b", "c"), told, NOW + 7 * 86400)["news"]["still"]
    assert [x["about"] for x in still] == ["tidy"]


def test_the_page_lists_and_clears_only_for_the_owner(world, monkeypatch, tmp_path):
    house = House(prahari=[watch("old", "paused", 31), watch("b", "paused", 40)])
    monkeypatch.setattr(tidy.look, "__defaults__", (house, NOW, tmp_path, ("owner",)))
    monkeypatch.setattr(tidy.remove, "__defaults__", (house, NOW, tmp_path, ("owner",)))
    config = SimpleNamespace(door=SimpleNamespace(owner="owner"))
    home = Home(CONFIG, lambda: {})
    home.config = config
    assert home.tidy({})[0] == 400
    code, got = home.tidy({"remove": ["prahari:old"]})
    assert code == 200 and got["said"] == "Removed 1."
    assert [s["key"] for s in got["stale"]] == ["prahari:b"]
    assert home.tidy({"remove": ["prahari:old"]})[0] == 409
    server = HomeServer(Home(CONFIG, lambda: {}), GOOD, port=0)
    server.start()
    try:
        assert get(server, "/api/tidy", token=None).status_code == 401
        assert ask(server, "/api/tidy", token=None, method="POST").status_code == 401
        assert get(server, "/api/tidy", token=server.doctor_key).status_code == 401
    finally:
        server.stop()


def test_the_command_lists_then_removes(world, monkeypatch, tmp_path, capsys):
    house = House(prahari=[watch("old", "paused", 31)])
    for each in (tidy.look, tidy.remove):
        monkeypatch.setattr(each, "__defaults__", (house, NOW, tmp_path, ("owner",)))
    monkeypatch.setattr(tidy, "owners_of", lambda config: ("owner",))
    assert cli.main(["tidy"]) == 0
    assert "1 thing looks finished with:" in capsys.readouterr().out
    assert cli.main(["tidy", "--remove", "2"]) == 2 and house.removed == []
    assert cli.main(["tidy", "--remove", "1"]) == 0
    assert house.removed == [("prahari", "old")]
