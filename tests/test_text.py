from datetime import datetime, timedelta, timezone

from agendapop.text import countdown_text

T0 = datetime(2026, 12, 8, 17, tzinfo=timezone.utc)


def test_future_minutes():
    assert countdown_text(T0, T0 - timedelta(minutes=5)) == "em 5 min"
    assert countdown_text(T0, T0 - timedelta(minutes=4, seconds=10)) == "em 5 min"


def test_under_a_minute():
    assert countdown_text(T0, T0 - timedelta(seconds=30)) == "em 30 s"


def test_now():
    assert countdown_text(T0, T0) == "começando agora"
    assert countdown_text(T0, T0 + timedelta(seconds=40)) == "começando agora"


def test_started():
    assert countdown_text(T0, T0 + timedelta(minutes=3)) == "começou há 3 min"


def test_hours():
    assert countdown_text(T0, T0 - timedelta(hours=1, minutes=20)) == "em 1 h 20 min"
