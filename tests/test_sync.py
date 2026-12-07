from datetime import datetime, timedelta, timezone

from agendapop.config import Config
from agendapop.models import Event
from agendapop.sync import SyncService

UTC = timezone.utc
NOW = datetime(2026, 12, 8, 12, tzinfo=UTC)


def ev(uid="e1"):
    return Event(uid=uid, calendar="c", title="T", start=NOW + timedelta(hours=1),
                 end=NOW + timedelta(hours=2), all_day=False, meeting_url="https://meet.google.com/a-b-c",
                 platform="Google Meet")


def test_success_writes_cache_and_reloads(tmp_path):
    seen = {}

    def fetch(config, start, end):
        seen["window"] = (start, end)
        return [ev()]

    s = SyncService(Config(source="google"), tmp_path / "cache.json", fetchers={"google": fetch})
    assert s.sync(NOW) == [ev()]
    assert s.last_error is None
    assert seen["window"] == (NOW - timedelta(hours=1), NOW + timedelta(hours=36))
    s2 = SyncService(Config(), tmp_path / "cache.json", fetchers={})
    (e,) = s2.cached()
    assert e == ev() and e.start.tzinfo is not None


def test_failure_keeps_previous_cache(tmp_path):
    ok = SyncService(Config(), tmp_path / "cache.json", fetchers={"google": lambda c, a, b: [ev()]})
    ok.sync(NOW)

    def boom(config, start, end):
        raise ConnectionError("sem rede")

    s = SyncService(Config(), tmp_path / "cache.json", fetchers={"google": boom})
    assert s.sync(NOW) == [ev()]
    assert "sem rede" in s.last_error


def test_ical_source_selected(tmp_path):
    s = SyncService(Config(source="ical"), tmp_path / "c.json",
                    fetchers={"google": lambda *a: [], "ical": lambda *a: [ev("ical")]})
    assert [e.uid for e in s.sync(NOW)] == ["ical"]


def test_corrupt_cache_is_empty(tmp_path):
    p = tmp_path / "c.json"
    p.write_text("nao é json")
    assert SyncService(Config(), p, fetchers={}).cached() == []
