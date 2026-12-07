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


def _ev(title, start, minutes=30):
    from agendapop.models import Event
    return Event(uid=title, calendar="c", title=title, start=start, end=start + timedelta(minutes=minutes), all_day=False)


def test_summary_success_with_next_event():
    from agendapop.text import sync_summary
    evs = [_ev("Já passou", T0 - timedelta(hours=2)), _ev("Webinar AWS", T0 + timedelta(hours=1)), _ev("Aula", T0 + timedelta(hours=3))]
    ok, title, detail = sync_summary(evs, None, T0)
    assert ok is True
    assert title == "✓ Agenda conectada"
    assert "2 eventos nos próximos 7 dias" in detail
    assert "Webinar AWS" in detail


def test_summary_success_empty():
    from agendapop.text import sync_summary
    ok, title, detail = sync_summary([], None, T0)
    assert ok and detail == "Nenhum evento nos próximos 7 dias"


def test_summary_error():
    from agendapop.text import sync_summary
    ok, title, detail = sync_summary([], "PermissionError: Google Agenda não conectada", T0)
    assert ok is False
    assert title == "✗ Não foi possível sincronizar"
    assert "não conectada" in detail


def test_upcoming_rows():
    from dataclasses import replace
    from agendapop.text import upcoming_rows
    meet = replace(_ev("Aula", T0 + timedelta(hours=2)), meeting_url="https://teams.microsoft.com/meet/1", platform="Microsoft Teams")
    plain = _ev("Webinar sem link", T0 + timedelta(days=1))
    page = replace(_ev("Com página", T0 + timedelta(days=2)), html_link="https://calendar.google.com/x")
    past = _ev("Passado", T0 - timedelta(hours=3))
    declined = replace(_ev("Recusado", T0 + timedelta(hours=1)), declined=True)
    rows = upcoming_rows([plain, meet, past, declined, page], T0)
    assert [r[1] for r in rows] == ["Aula", "Webinar sem link", "Com página"]
    assert rows[0][2] == "Microsoft Teams"
    assert rows[1][2] == "sem link"
    assert rows[2][2] == "sem link (abre o evento)"
    assert rows[0][3] == "https://teams.microsoft.com/meet/1"
