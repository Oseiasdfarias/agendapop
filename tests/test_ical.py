from datetime import datetime, timedelta, timezone
from pathlib import Path

from agendapop.sources.ical import parse_ical

DATA = (Path(__file__).parent / "data" / "sample.ics").read_bytes()
UTC = timezone.utc
START = datetime(2026, 12, 1, tzinfo=UTC)
END = datetime(2026, 12, 31, tzinfo=UTC)


def events():
    return parse_ical(DATA, START, END, calendar="Minha agenda")


def by_title(title):
    return [e for e in events() if e.title == title]


def test_simple_event_in_utc_with_conference():
    (e,) = by_title("Reunião simples")
    assert e.start == datetime(2026, 12, 8, 17, 0, tzinfo=UTC)
    assert e.start.tzinfo is not None
    assert e.meeting_url == "https://meet.google.com/abc-defg-hij"
    assert e.platform == "Google Meet"
    assert e.calendar == "Minha agenda"


def test_rrule_expanded_skipping_exdate():
    starts = sorted(e.start for e in events() if e.uid == "semanal@google.com")
    days = [s.day for s in starts]
    assert 15 not in days
    assert days == [1, 8, 22, 29]


def test_moved_instance_uses_new_time():
    (e,) = by_title("Daily semanal (remarcada)")
    assert e.start == datetime(2026, 12, 8, 13, 0, tzinfo=UTC)
    assert e.platform == "Zoom"


def test_cancelled_removed():
    assert by_title("Cancelado") == []


def test_all_day_flag():
    (e,) = by_title("Feriado")
    assert e.all_day is True
    assert e.start.tzinfo is not None
    assert e.end - e.start == timedelta(days=1)


def test_out_of_window_excluded():
    assert by_title("Fora da janela") == []


def test_keys_unique_per_instance():
    keys = [e.key for e in events()]
    assert len(keys) == len(set(keys))


def test_fetch_converts_webcal(monkeypatch):
    import agendapop.sources.ical as mod

    seen = {}

    class R:
        content = DATA
        def raise_for_status(self):
            pass

    def fake_get(url, **kw):
        seen["url"] = url
        return R()

    monkeypatch.setattr(mod.requests, "get", fake_get)
    mod.fetch_ical("webcal://calendar.google.com/x/basic.ics", START, END)
    assert seen["url"] == "https://calendar.google.com/x/basic.ics"
