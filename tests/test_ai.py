from datetime import datetime, timedelta, timezone

from agendapop.ai import LinkAI
from agendapop.models import Event

T0 = datetime(2026, 12, 8, 17, tzinfo=timezone.utc)


def ev(desc, uid="e1", url=None):
    return Event(uid=uid, calendar="c", title="X", start=T0, end=T0 + timedelta(hours=1),
                 all_day=False, description=desc, meeting_url=url)


class FakeClient:
    def __init__(self, answer=None, exc=None):
        self.answer, self.exc, self.calls = answer, exc, 0
        self.chat = self
        self.completions = self

    def create(self, **kw):
        self.calls += 1
        if self.exc:
            raise self.exc
        msg = type("M", (), {"content": self.answer})
        choice = type("C", (), {"message": msg})
        return type("R", (), {"choices": [choice]})


DESC = "Link da sala: https://salas.empresa.com.br/r/123 (senha 42)"


def test_applies_url_present_in_text(tmp_path):
    c = FakeClient('{"url": "https://salas.empresa.com.br/r/123"}')
    (e,) = LinkAI("k", "gpt-4o-mini", tmp_path / "c.json", client=c).enrich([ev(DESC)])
    assert e.meeting_url == "https://salas.empresa.com.br/r/123"
    assert e.platform == "Videochamada"


def test_rejects_hallucinated_url(tmp_path):
    c = FakeClient('{"url": "https://inventado.com/x"}')
    (e,) = LinkAI("k", "m", tmp_path / "c.json", client=c).enrich([ev(DESC)])
    assert e.meeting_url is None


def test_exception_leaves_event(tmp_path):
    c = FakeClient(exc=RuntimeError("sem crédito"))
    (e,) = LinkAI("k", "m", tmp_path / "c.json", client=c).enrich([ev(DESC)])
    assert e.meeting_url is None


def test_cache_avoids_second_call(tmp_path):
    c = FakeClient('{"url": "https://salas.empresa.com.br/r/123"}')
    LinkAI("k", "m", tmp_path / "c.json", client=c).enrich([ev(DESC)])
    c2 = FakeClient('{"url": null}')
    (e,) = LinkAI("k", "m", tmp_path / "c.json", client=c2).enrich([ev(DESC)])
    assert c2.calls == 0
    assert e.meeting_url == "https://salas.empresa.com.br/r/123"


def test_negative_answer_cached_too(tmp_path):
    c = FakeClient('{"url": null}')
    ai = LinkAI("k", "m", tmp_path / "c.json", client=c)
    ai.enrich([ev(DESC)])
    ai.enrich([ev(DESC)])
    assert c.calls == 1


def test_no_http_never_calls(tmp_path):
    c = FakeClient('{"url": null}')
    LinkAI("k", "m", tmp_path / "c.json", client=c).enrich([ev("sala 3")])
    assert c.calls == 0


def test_event_with_link_untouched(tmp_path):
    c = FakeClient('{"url": null}')
    LinkAI("k", "m", tmp_path / "c.json", client=c).enrich([ev(DESC, url="https://meet.google.com/a-b-c")])
    assert c.calls == 0
