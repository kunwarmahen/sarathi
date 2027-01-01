"""`sarathi doctor`: what's wrong, green / amber / red, and its fix.

Two biases, pulling against each other:

* **A problem a program already knew, not said.** Setu's expired mark,
  Samay's failed run, a stopped unit, a shut firewall port, an image older
  than the code, a model that holds less than Yantra plans for, a voice
  asked for that Dvara doesn't have: each one must come out red or amber,
  with a fix to type.
* **A doctor that cries wolf.** A cloud model isn't tried (that costs a
  call), a turned-off piece isn't missing, the memory store's own
  databases aren't "on an old image", rules nobody can read aren't
  called open OR shut -- and anything unknown is amber, never red.
"""

from __future__ import annotations

import tempfile

import json
from dataclasses import replace
from pathlib import Path

from sarathi import doctor
from sarathi.config import Config
from sarathi.home import Home, HomeServer
from sarathi.siblings import NOT_ASKED, SIBLINGS, Found

from test_home import GOOD, get


def found(name: str, status: dict | None = None, *, program: str | None = "/bin/x",
          said: str | None = "ok", error: str | None = None) -> Found:
    sibling = next(s for s in SIBLINGS if s.name == name)
    return Found(sibling, program=program, how="path", status=status, said=said,
                 error=error)


def world(**override) -> list[Found]:
    """Every sibling answering well, unless told otherwise."""
    statuses = {
        "yantra": {"provider": "ollama", "model": "qwen3.8-64k", "context_window": 65536,
                   "local": {"answering": True, "pulled": True, "holds": 65536,
                             "holds_from": "num_ctx"}, "problems": []},
        "setu": {"connections": [{"ref": "gmail:me", "expired": None}], "problems": []},
        "samay": {"serving": True, "recent": {"runs": 3, "failed": 0, "named": []}},
        "prahari": {"serving": True},
        "dvara": {"serving": True, "problems": []},
        "sparsh": {"phones": [], "named": []},
    }
    statuses.update(override)
    out = [found(name, data) for name, data in statuses.items()]
    return out + [found("smritikosh", None)]


def probes(**kw) -> doctor.Probes:
    return doctor.Probes(image=kw.get("image", lambda c: {"exists": True, "made": 0,
                                                          "newer": [], "behind": []}),
                         firewall=kw.get("firewall", lambda c: None),
                         disk=kw.get("disk", lambda p: 50 * 1024**3),
                         disk_paths=lambda: [Path("/")],
                         # never this computer's backups or counts in a test
                         backups=kw.get("backups", lambda c: [
                             {"made": "Thu 12 Nov 2026 02:30", "mtime": NOW - 3600}]),
                         counts=kw.get("counts", lambda: Path(tempfile.mkdtemp()) / "c.json"),
                         drilled=lambda: kw.get("drilled", {"at": NOW - 86400, "ok": True,
                                                             "memories": 84, "places": 20}),
                         tests=lambda: kw.get("tests"),
                         # never this computer's address, nor its usage file
                         host=lambda: kw.get("host", {"now": "10.0.0.5", "told": "10.0.0.5"}),
                         usage=kw.get("usage", lambda c: (QUIET_DAY, QUIET_DAY)),
                         tidy=kw.get("tidy", lambda c: {"stale": []}),
                         now=lambda: kw.get("now", NOW))


QUIET_DAY = {"day_usd": 0.0, "day_minutes": 0, "billed_usd": 0.0, "minutes": 0.0,
             "usd_reached": False, "usd_near": False, "minutes_passed": False}


NOW = 1_800_000_000.0
CONFIG = Config(provider="ollama")
STARTED = [{"name": "yantra", "alive": True, "log": []}]


def lines(found_=None, config=CONFIG, started=STARTED, memory=None, **kw):
    return doctor.examine(config, found_ or world(), started, memory, probes(**kw))


def level(got, about):
    return [line.level for line in got if line.about == about]


class TestAProblemAlreadyKnownIsSaid:
    def test_all_well_is_all_green_and_exits_well(self):
        got = lines()
        assert {line.level for line in got} == {"green"}
        assert doctor.report(got)["ok"] is True

    def test_a_puck_nobody_answers_is_red_and_one_with_no_key_amber(self):
        voiced = replace(CONFIG, voice_on=True)
        down = lines(world(vaani={"serving": False, "pucks": [
            {"name": "kitchen", "key": "missing"}]}), config=voiced)
        assert level(down, "vaani") == ["red", "amber"]
        well = lines(world(vaani={"serving": True, "pucks": [
            {"name": "kitchen", "key": "readable"}]}), config=voiced)
        assert level(well, "vaani") == ["green"]
        refused = lines(world(vaani={"serving": True, "pucks": [
            {"name": "kitchen", "key": "readable", "listening": False,
             "problem": "The device is using plaintext protocol"}]}), config=voiced)
        assert level(refused, "vaani") == ["red"]                # running isn't listening
        assert any("kitchen puck isn't listening" in line.said for line in refused)
        assert level(lines(world(vaani={"serving": False})), "vaani") == []   # off

    def test_an_expired_sign_in_is_red_with_the_command(self):
        got = lines(world(setu={"connections": [
            {"ref": "gmail:me", "connector": "gmail", "account": "me",
             "expired": "2026-10-20"}], "problems": []}))
        red = [line for line in got if line.level == "red"]
        assert red[0].about == "setu" and "gmail:me" in red[0].said
        assert red[0].fix.startswith("setu connect gmail --as me")
        assert doctor.report(got)["ok"] is False

    def test_a_failed_schedule_is_named_by_its_own_words(self):
        got = lines(world(samay={"serving": True, "recent": {
            "runs": 2, "failed": 1, "named": [{"prompt": "check my inbox",
                                               "at": "2026-10-23T08:00:00+00:00",
                                               "outcome": "timed_out",
                                               "summary": "no answer in 600s"}]}}))
        amber = next(line for line in got if line.about == "samay")
        assert amber.level == "amber"
        assert '"check my inbox"' in amber.said and "timed out" in amber.said
        assert "no answer in 600s" in amber.said

    def test_a_stopped_piece_is_red_with_the_end_of_its_log(self):
        got = lines(started=[{"name": "dvara", "alive": False,
                              "log": ["starting", "Traceback: port taken", ""]}])
        red = next(line for line in got if line.about == "dvara" and line.level == "red")
        assert "Traceback: port taken" in red.said and red.fix.startswith("sarathi up")

    def test_a_model_holding_less_than_the_plan_is_red(self):
        problem = ("qwen3.8 holds 8192 tokens but Yantra plans for 65536: ... "
                   "Set OLLAMA_CONTEXT_WINDOW=8192, or use a model")
        got = lines(world(yantra={"provider": "ollama", "model": "qwen3.8",
                                  "context_window": 65536, "problems": [problem],
                                  "local": {"answering": True, "pulled": True,
                                            "holds": 8192}}))
        red = next(line for line in got if line.about == "model")
        assert red.level == "red" and red.fix.endswith("context_window = 8192")

    def test_a_model_that_says_nothing_of_its_window_is_amber(self):
        got = lines(world(yantra={"provider": "ollama", "model": "qwen3.8",
                                  "context_window": 8192, "problems": [],
                                  "local": {"answering": True, "pulled": True,
                                            "holds": None}}))
        assert level(got, "model") == ["amber"]

    def test_an_image_older_than_the_code_is_amber_and_says_which(self):
        got = lines(config=replace(CONFIG, road="podman"),
                    image=lambda c: {"exists": True, "made": 0,
                                     "newer": ["yantra ac1a9a7"], "behind": []})
        amber = next(line for line in got if line.about == "image")
        assert "yantra ac1a9a7" in amber.said and "sarathi image" in amber.fix

    def test_a_rolled_back_house_says_so_and_offers_no_rebuild_of_the_same_code(self):
        got = lines(config=replace(CONFIG, road="podman"),
                    image=lambda c: {"exists": True, "made": 0, "set_aside": 90_000,
                                     "newer": [], "behind": []})
        amber = [line for line in got if line.about == "image"]
        assert len(amber) == 1 and amber[0].level == "amber" and amber[0].act is None
        assert "rolled back" in amber[0].said and "sarathi rollback" in amber[0].fix

    def test_a_voice_asked_for_and_not_here_is_amber_with_the_fetch(self):
        from sarathi.config import Door
        wants = replace(CONFIG, door=Door(voices=("en_US-lessac-medium",
                                                  "hi_IN-pratham-medium")))
        here = {"serving": True, "problems": [],
                "voice": {"speaks": True, "why": None, "voices": ["en_US-lessac-medium"]}}
        line = next(x for x in lines(world(dvara=here), config=wants) if x.about == "voice")
        assert line.level == "amber" and "no hi_IN-pratham-medium voice here" in line.said
        assert line.fix == "sarathi dvara --voices en_US-lessac-medium,hi_IN-pratham-medium"
        mute = {**here, "voice": {"speaks": False, "voices": [],
                                  "why": "Piper isn't installed here (pip install piper-tts)"}}
        line = next(x for x in lines(world(dvara=mute), config=wants) if x.about == "voice")
        assert line.said == ("Dvara can't read answers aloud: Piper isn't installed here "
                             "(pip install piper-tts)")
        both = {**here, "voice": {"speaks": True, "why": None,
                                  "voices": ["en_US-lessac-medium", "hi_IN-pratham-medium"]}}
        assert level(lines(world(dvara=both), config=wants), "voice") == ["green"]

    def test_on_podman_the_images_voices_count_not_this_computers(self):
        from sarathi.config import Door
        wants = replace(CONFIG, road="podman",
                        door=Door(voices=("en_US-lessac-medium", "hi_IN-pratham-medium")))
        mute = {"serving": True, "problems": [],
                "voice": {"speaks": False, "why": "no voice", "voices": []}}
        built = {"exists": True, "made": 0, "newer": [], "behind": [],
                 "voices": ["en_US-lessac-medium"]}
        got = lines(world(dvara=mute), config=wants, image=lambda c: built)
        line = next(x for x in got if x.about == "voice")        # the image's, once
        assert "the image has no hi_IN-pratham-medium voice" in line.said
        assert line.fix == "sarathi image && sarathi up" and level(got, "voice") == ["amber"]
        # an image from before the label: not known, so nothing said
        older = {**built, "voices": None}
        assert level(lines(world(dvara=mute), config=wants, image=lambda c: older),
                     "voice") == []

    def test_no_image_on_the_podman_road_is_red(self):
        got = lines(config=replace(CONFIG, road="podman"),
                    image=lambda c: {"exists": False})
        assert level(got, "image") == ["red"]

    def test_a_shut_port_is_red_with_the_line_that_opens_it(self):
        wall = {"host": "192.168.1.44", "ports": [8760, 8792], "wall": "ufw",
                "open": {8760}, "command": "sudo ufw allow ... 8760,8792"}
        got = lines(firewall=lambda c: wall)
        red = next(line for line in got if line.about == "firewall")
        assert red.level == "red" and "8792" in red.said and "8760" not in red.said
        assert red.fix == "sudo ufw allow ... 8760,8792"

    def test_the_iphones_signature_close_to_its_end_is_amber_and_past_it_red(self):
        soon = lines(world(sparsh={"phones": [], "wda": {"days_left": 1.2,
                                                        "note": "runs out Sat"}}))
        gone = lines(world(sparsh={"phones": [], "wda": {"days_left": -0.5}}))
        assert level(soon, "phone") == ["amber"] and level(gone, "phone") == ["red"]

    def test_a_named_phone_not_connected_says_why(self):
        got = lines(world(sparsh={"phones": [{"serial": "1.2.3.4:5555", "state": "offline",
                                              "note": "not answering over Wi-Fi"}],
                                  "named": [{"name": "nexus", "kind": "Android",
                                             "where": "1.2.3.4:5555"}]}))
        amber = next(line for line in got if line.about == "phone")
        assert "nexus isn't connected: not answering over Wi-Fi" == amber.said

    def test_little_disk_is_red(self):
        got = lines(disk=lambda p: 1024**3)
        assert level(got, "disk") == ["red"]

    def test_a_required_program_missing_is_red(self):
        got = lines([*world()[1:], found("yantra", program=None, said=None)])
        assert level(got, "yantra") == ["red"]

    def test_red_comes_first(self):
        got = lines(disk=lambda p: 1024**3)
        assert got[0].level == "red"


class TestADoctorThatCriesWolf:
    def test_a_cloud_model_is_not_tried(self):
        got = lines(world(yantra={"provider": "anthropic", "model": "claude-opus-5-5",
                                  "context_window": 200000, "problems": []}))
        assert level(got, "model") == ["green"]
        assert "isn't tried" in next(x.said for x in got if x.about == "model")

    def test_unreadable_firewall_rules_are_amber_never_red(self):
        wall = {"host": "192.168.1.44", "ports": [8760], "wall": "ufw", "open": None,
                "command": "sudo ufw allow ..."}
        assert level(lines(firewall=lambda c: wall), "firewall") == ["amber"]

    def test_a_turned_off_door_is_not_asked_and_not_missing(self):
        off = [f for f in world() if f.sibling.name != "dvara"]
        off.append(found("dvara", None, said=NOT_ASKED))
        assert level(lines(off), "dvara") == []

    def test_samay_turned_off_is_not_a_problem(self):
        got = lines(world(samay={"serving": False}),
                    config=replace(CONFIG, clock_on=False))
        assert level(got, "samay") == []

    def test_an_optional_program_missing_is_said_nowhere(self):
        got = lines([*world()[:-1], found("smritikosh", program=None, said=None)])
        assert level(got, "smritikosh") == []

    def test_64000_planned_on_a_65536_model_is_fine(self):
        got = lines(world(yantra={"provider": "ollama", "model": "qwen3.8-64k",
                                  "context_window": 64000, "problems": [],
                                  "local": {"answering": True, "pulled": True,
                                            "holds": 65536}}))
        assert level(got, "model") == ["green"]

    def test_one_disk_is_one_line(self):
        many = doctor.Probes(image=lambda c: None, firewall=lambda c: None,
                             host=lambda: {"now": "10.0.0.5", "told": "10.0.0.5"},
                             disk=lambda p: 50 * 1024**3,
                             disk_paths=lambda: [Path("/"), Path("/")])
        got = doctor.examine(CONFIG, world(), STARTED, None, many)
        assert level(got, "disk") == ["green"]

    def test_ufw_status_is_read_with_lists_and_ranges(self):
        said = ("Status: active\n\nTo                         Action      From\n"
                "--                         ------      ----\n"
                "8760,8775/tcp              ALLOW       192.168.1.0/24\n"
                "8790:8792/tcp              ALLOW       192.168.1.0/24\n"
                "22                         DENY        Anywhere\n")
        assert doctor.ufw_open(said) == {8760, 8775, 8790, 8791, 8792}


class TestThePagesCheck:
    def test_check_is_the_owners_and_says_the_same(self, tmp_path):
        from test_home import config
        answer = doctor.report(lines())
        home = Home(config(tmp_path), lambda: {}, doctor=lambda: answer)
        server = HomeServer(home, GOOD, port=0)
        server.start()
        try:
            assert get(server, "/api/doctor", token=None).status_code == 401
            got = get(server, "/api/doctor")
            assert got.status_code == 200 and got.json() == json.loads(json.dumps(answer))
        finally:
            server.stop()

    def test_the_check_button_is_on_the_settings_page(self):
        js = (Path(doctor.__file__).parent / "static" / "settings.js").read_text()
        assert '["check", "Check"]' in js and "/api/doctor" in js


def test_the_text_form_puts_each_fix_under_its_line():
    got = lines(disk=lambda p: 1024**3)
    shown = doctor.text(got)
    assert shown.splitlines()[0].startswith("1 to fix")
    assert "      fix: free some space" in shown


# ---- a Google sign-in's end, the buttons, what's new, the morning road -----------

def ends_in(days: float) -> str:
    from datetime import UTC, datetime, timedelta
    return (datetime.now(UTC) + timedelta(days=days)).isoformat(timespec="seconds")


class TestAGoogleSignInsEnd:
    def setu(self, **row):
        return world(setu={"connections": [{"ref": "gmail:me", "connector": "gmail",
                                            "account": "me", "expired": None, **row}],
                           "problems": []})

    def test_in_its_last_days_it_is_amber_with_setus_page(self):
        line = next(x for x in lines(self.setu(ends=ends_in(2))) if x.about == "setu")
        assert line.level == "amber" and "Google ends this sign-in" in line.said
        assert "setu config google-published on" in line.fix
        assert line.act == doctor.SETU_PAGE

    def test_a_week_away_or_none_is_fine(self):
        assert level(lines(self.setu(ends=ends_in(5))), "setu") == ["green"]
        assert level(lines(self.setu(ends=None)), "setu") == ["green"]

    def test_an_expired_one_is_red_once_not_also_ending(self):
        got = lines(self.setu(ends=ends_in(-1), expired={"since": "x"}))
        assert level(got, "setu") == ["red"]


class TestAServerThatStoppedAnswering:
    def setu(self, since: float, last: float = 0, *, said="502", whole=True, **row):
        """Times in days from now, as ``ends_in`` takes them."""
        return world(setu={"connections": [{
            "ref": "fit:me", "connector": "fit", "account": "me", "expired": None,
            "server": {"url": "https://fit.example.com/mcp"},
            "down": {"since": ends_in(since), "last": ends_in(last), "tries": 9,
                     "said": said, "whole": whole}, **row}], "problems": []})

    def line(self, *args, **kwargs):
        return next(x for x in lines(self.setu(*args, **kwargs)) if x.about == "setu")

    def test_it_is_red_with_where_since_when_and_what_to_do(self):
        line = self.line(-2)
        assert line.level == "red" and "fit.example.com isn't answering (HTTP 502)" in line.said
        assert "at least" not in line.said and "at least" in self.line(-2, whole=False).said
        assert "start that program again" in line.fix
        assert "setu connect --server NEW-ADDRESS --id fit --as me" in line.fix

    def test_a_restart_is_only_worth_a_look(self):
        assert self.line(-2 / 1440).level == "amber"

    def test_one_nobody_tried_for_a_day_may_be_back(self):
        line = self.line(-5, -2)
        assert line.level == "amber" and "may be back" in line.said

    def test_nobody_there_at_all_is_a_computer_that_is_off(self):
        line = self.line(-2, said="failed")
        assert "nothing there" in line.said and "is on and reachable" in line.fix

    def test_a_site_that_is_not_yours_has_nothing_for_you_to_start(self):
        line = self.line(-2, server=None, base_url="https://gmail.example.com")
        assert "gmail.example.com" in line.said and "nothing to change here" in line.fix

    def test_a_stopped_sign_in_is_said_once_and_an_answering_one_is_fine(self):
        assert level(lines(self.setu(-2, expired={"since": "x"})), "setu") == ["red"]
        assert level(lines(self.setu(-2, down={})), "setu") == ["green"]


class TestAButtonOnlyWhereThePageCanDoIt:
    def test_a_stopped_piece_offers_starting_again(self):
        got = lines(started=[{"name": "dvara", "alive": False, "log": []}])
        assert next(x for x in got if x.about == "dvara").act == doctor.UP

    def test_an_old_image_offers_the_rebuild(self):
        got = lines(config=replace(CONFIG, road="podman"),
                    image=lambda c: {"exists": True, "made": 0,
                                     "newer": ["yantra x"], "behind": []})
        assert next(x for x in got if x.about == "image").act["do"] == "image"

    def test_a_window_too_small_for_the_plan_offers_the_right_number(self):
        problem = ("m holds 8192 tokens but Yantra plans for 65536: ... "
                   "Set OLLAMA_CONTEXT_WINDOW=8192, or use a model")
        got = lines(world(yantra={"provider": "ollama", "model": "m", "problems": [problem],
                                  "context_window": 65536, "local": {}}))
        act = next(x for x in got if x.about == "model").act
        assert act["do"] == "window" and act["value"] == 8192

    def test_an_android_offers_bring_it_back_and_an_iphone_nothing(self):
        named = [{"name": "nexus", "kind": "Android", "where": "a"},
                 {"name": "iphone", "kind": "iPhone", "where": "b"}]
        got = [x for x in lines(world(sparsh={"phones": [], "named": named}))
               if x.about == "phone"]
        assert got[0].act == {"do": "phone", "name": "nexus",
                              "label": "Bring it back (plugged in first)"}
        assert got[1].act is None

    def test_root_and_the_mac_get_no_button(self):
        wall = {"host": "h", "ports": [1], "wall": "ufw", "open": set(), "command": "c"}
        got = lines(firewall=lambda c: wall, disk=lambda p: 1024**3)
        assert all(x.act is None for x in got if x.about in ("firewall", "disk"))


class TestWhatsNewSinceTheLastMorning:
    def test_once_said_it_is_not_new_and_a_fix_is_gone(self, tmp_path):
        told = tmp_path / "told.json"
        first = doctor.report(lines(started=[{"name": "dvara", "alive": False, "log": []}]))
        assert [x["about"] for x in doctor.news(first, told)["news"]["new"]] == ["dvara"]
        assert doctor.news(first, told)["news"]["new"] == []
        fixed = doctor.news(doctor.report(lines()), told)["news"]
        assert fixed["new"] == [] and [x["about"] for x in fixed["gone"]] == ["dvara"]


    def test_what_stays_wrong_is_said_again_once_a_week(self, tmp_path):
        told, day = tmp_path / "told.json", 86400
        bad = doctor.report(lines(started=[{"name": "dvara", "alive": False, "log": []}]))
        said = [doctor.news(bad, told, NOW + n * day)["news"] for n in range(16)]
        assert [n for n, x in enumerate(said) if x["new"]] == [0]
        assert [n for n, x in enumerate(said) if x["still"]] == [7, 14]
        assert said[7]["still"][0]["about"] == "dvara" and said[7]["still"][0]["days"] == 7

    def test_a_younger_trouble_waits_and_a_fixed_one_starts_over(self, tmp_path):
        told, day = tmp_path / "told.json", 86400
        bad = doctor.report(lines(started=[{"name": "dvara", "alive": False, "log": []}]))
        good = doctor.report(lines())
        doctor.news(good, told, NOW)
        doctor.news(bad, told, NOW + 3 * day)
        assert doctor.news(bad, told, NOW + 7 * day)["news"]["still"] == []
        doctor.news(good, told, NOW + 8 * day)
        doctor.news(bad, told, NOW + 9 * day)
        assert doctor.news(bad, told, NOW + 14 * day)["news"]["still"] == []

    def test_the_file_kept_before_this_is_read(self, tmp_path):
        told = tmp_path / "told.json"
        bad = doctor.report(lines(started=[{"name": "dvara", "alive": False, "log": []}]))
        told.write_text(json.dumps([x for x in bad["lines"] if x["level"] != "green"]))
        assert doctor.news(bad, told, NOW)["news"] == {"new": [], "gone": [], "still": []}

    def test_a_count_of_days_going_up_is_not_new(self, tmp_path):
        told = tmp_path / "told.json"

        def drill(days):
            last = {"at": NOW - 100 * 86400, "ok": True}
            return doctor.report(lines(drilled=last, now=NOW + (days - 100) * 86400,
                                       backups=lambda c: [{"made": "now", "mtime":
                                                           NOW + (days - 100) * 86400}]))
        assert doctor.news(drill(100), told, NOW)["news"]["new"]
        assert doctor.news(drill(101), told, NOW)["news"]["new"] == []


class TestTheNightsKeptTests:
    def night(self, **row):
        row = {"agent": "yantra", "person": "", "cases": 5, "red": [], "error": "",
               "asks": {"kept-1": "what are the accounts", "kept-2": "x" * 90}, **row}
        from datetime import UTC, datetime
        return {"format": "yantra.tests.v1", "suites": [row], "cases": 5,
                "green": not row["red"] and not row["error"],
                "at": datetime.fromtimestamp(NOW - 3600, UTC).isoformat()}

    def said(self, last):
        return [x for x in lines(tests=last) if x.about == "tests"]

    def test_a_failed_one_is_named_by_its_question(self):
        line, = self.said(self.night(red=["kept-1", "kept-2"]))
        assert line.level == "amber" and "2 of 5" in line.said
        assert '"what are the accounts"' in line.said and "x" * 61 not in line.said

    def test_one_deleted_since_is_not_failing(self):
        line, = self.said(self.night(red=["kept-gone"]))
        assert line.level == "green"

    def test_another_persons_question_is_not_shown(self):
        line, = self.said(self.night(red=["kept-1"], person="asha"))
        assert "kept-1" in line.said and "accounts" not in line.said

    def test_a_suite_that_could_not_run_and_nights_that_stopped(self):
        line, = self.said(self.night(error="no model"))
        assert line.level == "amber" and "couldn't run: no model" in line.said
        line, = self.said({**self.night(), "at": "2020-01-01T03:00:00+00:00"})
        assert line.level == "amber" and "last ran" in line.said

    def test_all_passed_is_green_and_none_kept_says_nothing(self):
        line, = self.said(self.night())
        assert line.level == "green" and "all 5" in line.said
        assert self.said(None) == [] and self.said({"suites": []}) == []

    def test_yantras_file_is_read_with_its_questions(self, tmp_path, monkeypatch):
        monkeypatch.setenv("YANTRA_TESTS", str(tmp_path))
        assert doctor._last_tests() is None
        suite = tmp_path / "yantra"
        suite.mkdir()
        (suite / "cases.toml").write_text('[[case]]\nid = "kept-1"\nuser_message = "hi"\n')
        (tmp_path / "last.json").write_text(json.dumps(
            {**self.night(), "suites": [{"suite": str(suite), "red": ["kept-1"]}]}))
        assert doctor._last_tests()["suites"][0]["asks"] == {"kept-1": "hi"}


class TestASiteThatSignedYouOut:
    def setu(self, **row):
        return world(setu={"connections": [{
            "ref": "yahoo:me", "connector": "yahoo", "account": "me", "expired": None,
            **row}], "problems": []})

    def test_it_is_worth_a_look_with_how_to_sign_in(self):
        line = next(x for x in lines(self.setu(signed_out={"times": 3, "last": "x"}))
                    if x.about == "setu")
        assert line.level == "amber" and "yahoo:me" in line.said
        assert "setu connect yahoo --as me" in line.fix and line.act == doctor.SETU_PAGE

    def test_signed_in_or_an_older_setu_is_fine(self):
        assert level(lines(self.setu(signed_out={})), "setu") == ["green"]
        assert level(lines(self.setu()), "setu") == ["green"]


class TestTheDoctorKey:
    def served(self, tmp_path, told):
        from test_home import config
        answer = doctor.report(lines(started=[{"name": "dvara", "alive": False,
                                               "log": []}]))
        home = Home(config(tmp_path), lambda: {}, doctor=lambda: answer)
        server = HomeServer(home, GOOD, port=0, doctor_key="the-doctor-key-long-enough")
        server.start()
        return server

    def test_it_opens_the_doctor_with_news_and_nothing_else(self, tmp_path, monkeypatch):
        monkeypatch.setenv("SARATHI_STATE", str(tmp_path / "state"))
        server = self.served(tmp_path, tmp_path / "told.json")
        try:
            key = "the-doctor-key-long-enough"
            got = get(server, "/api/doctor?news=1", token=key)
            assert got.status_code == 200 and got.json()["news"]["new"]
            assert get(server, "/api/doctor?news=1", token=key).json()["news"]["new"] == []
            for path in ("/api/pieces", "/api/settings", "/api/people", "/api/chat"):
                assert get(server, path, token=key).status_code == 401
            assert "news" not in get(server, "/api/doctor").json()
        finally:
            server.stop()


class TestTheMorningRoad:
    def test_samay_is_asked_once(self, tmp_path):
        from test_home import config
        asked = []

        def samay(cfg, method, path, body=None):
            asked.append((method, body))
            return {"schedules": [{"runner": "doctor"}]
                    if ("POST", doctor_home_morning()) in asked else []}
        home = Home(config(tmp_path), lambda: {}, ask_samay=samay)
        assert home.morning()[0] == 200
        assert [a for a in asked if a[0] == "POST"] == [("POST", doctor_home_morning())]
        assert "already" in home.morning()[1]

    def test_a_time_of_your_own_and_another_time_moves_it(self, tmp_path):
        from test_home import config
        asked, rows = [], []

        def samay(cfg, method, path, body=None):
            asked.append((method, path, body))
            if method == "POST":
                rows[:] = [{"id": "m2", "runner": "doctor", "when": {"at": body["when"][3:]}}]
            if method == "DELETE":
                rows.clear()
            return {"schedules": list(rows)}
        home = Home(config(tmp_path), lambda: {}, ask_samay=samay)
        code, said = home.morning("06:45")
        assert code == 200 and said.startswith("Every morning at 06:45")
        assert asked[-1] == ("POST", "schedules", {**doctor_home_morning(), "when": "at 06:45"})
        assert "already" in home.morning("06:45")[1]
        asked.clear()
        code, said = home.morning("08:15")
        assert code == 200 and said.startswith("Moved: every morning at 08:15")
        assert [a[0] for a in asked] == ["GET", "DELETE", "GET", "POST"]
        assert asked[1][1] == "schedules/m2"
        assert home.morning("8 o'clock") == (400, "\"8 o'clock\" isn't a time like 06:45")

    def test_the_page_can_see_the_morning_check_is_already_on(self, tmp_path):
        from test_home import config

        def samay(cfg, method, path, body=None):
            return {"schedules": [{"id": "bfaea182", "runner": "doctor", "state": "active",
                                   "sentence": "every day at 07:30"}]}
        got = Home(config(tmp_path), lambda: {}, ask_samay=samay).house_schedules()
        assert got["samay"] and got["doctor"] == {"id": "bfaea182", "state": "active",
                                                  "at": None,
                                                  "when": "every day at 07:30"}
        assert got["backup"] is None and got["tests"] is None

        def gone(cfg, method, path, body=None):
            raise OSError("refused")
        home = Home(config(tmp_path), lambda: {}, ask_samay=gone)
        assert home.house_schedules()["samay"] is False

    def test_samay_is_told_where_and_with_which_key(self, tmp_path, monkeypatch):
        from sarathi import services
        from sarathi.config import Pages
        monkeypatch.setenv("SARATHI_STATE", str(tmp_path))
        env = services.doctor_env(replace(CONFIG, pages=Pages(on=True)))
        assert env["SAMAY_DOCTOR_URL"].endswith("/api/doctor?news=1")
        assert len(env["SAMAY_DOCTOR_TOKEN"]) >= 16
        assert services.doctor_env(replace(CONFIG, pages=Pages(on=False))) == {}

    def test_the_rebuild_runs_behind_the_answer(self, tmp_path, monkeypatch):
        from test_home import config
        monkeypatch.setenv("SARATHI_STATE", str(tmp_path))
        ran = []
        home = Home(config(tmp_path), lambda: {}, rebuild=lambda: ran.append(1))
        assert "Rebuilding the image" in home.rebuild() and ran == [1]


def doctor_home_morning():
    from sarathi.home import MORNING
    return MORNING


class TestTheBadDaysAreSeen:
    """The checks the house's own bad days asked for: a night with no
    backup, memories that went missing, a watch that stopped itself."""

    def test_last_nights_backup_missing_is_amber_and_a_week_red(self):
        old = [{"made": "Mon 2 Nov 2026 02:30", "mtime": NOW - 40 * 3600}]
        assert level(lines(backups=lambda c: old), "backup") == ["amber"]
        older = [{"made": "Mon 2 Nov 2026 02:30", "mtime": NOW - 9 * 86400}]
        assert level(lines(backups=lambda c: older), "backup") == ["red"]
        assert level(lines(), "backup") == ["green"]
        assert level(lines(backups=lambda c: []), "backup") == ["amber"]

    def test_memories_that_fell_away_are_red_until_they_come_back(self, tmp_path):
        from dataclasses import replace
        config = replace(CONFIG, memory="smritikosh")
        counts = tmp_path / "counts.json"
        seen = lambda n: lines(config=config, memory={"up": True, "memories": n},  # noqa: E731
                               counts=lambda: counts)
        assert level(seen(99), "memory") == ["green"]
        lost = seen(3)
        assert level(lost, "memory") == ["red"]
        assert "held 99" in next(x.said for x in lost if x.about == "memory")
        assert level(seen(3), "memory") == ["red"]        # still lost the next day
        assert level(seen(95), "memory") == ["green"]     # put back

    def test_a_few_memories_tidied_away_is_not_a_loss(self, tmp_path):
        from dataclasses import replace
        config = replace(CONFIG, memory="smritikosh")
        counts = tmp_path / "c.json"
        lines(config=config, memory={"up": True, "memories": 10}, counts=lambda: counts)
        assert level(lines(config=config, memory={"up": True, "memories": 2},
                           counts=lambda: counts), "memory") == ["green"]

    def test_a_watch_prahari_stopped_itself_is_amber_and_a_persons_pause_is_not(self):
        stopped = world(prahari={"serving": True, "stopped_itself": [
            {"kind": "watch", "name": "Ice cream", "why": "failed 5 times in a row"}]})
        got = lines(stopped)
        assert level(got, "prahari") == ["amber"]
        assert "Ice cream" in next(x.said for x in got if x.about == "prahari")
        assert level(lines(world(prahari={"serving": True, "stopped_itself": []})),
                     "prahari") == ["green"]


class TestABackupNobodyOpened:
    def test_never_drilled_is_amber_failed_red_long_ago_amber_lately_green(self):
        assert level(lines(drilled=None), "drill") == ["amber"]
        assert level(lines(drilled={"at": NOW - 86400, "ok": False,
                                    "problems": ["the dump didn't restore"]}), "drill") == ["red"]
        assert level(lines(drilled={"at": NOW - 40 * 86400, "ok": True}), "drill") == ["amber"]
        assert level(lines(), "drill") == ["green"]

    def test_with_no_backup_at_all_the_drill_says_nothing(self):
        assert level(lines(backups=lambda c: [], drilled=None), "drill") == []
