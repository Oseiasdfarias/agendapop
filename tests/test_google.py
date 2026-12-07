from datetime import datetime, timezone

from agendapop.sources.google import GoogleSource, event_from_api

UTC = timezone.utc


def item(**kw):
    base = {
        "id": "ev1",
        "status": "confirmed",
        "summary": "Daily",
        "start": {"dateTime": "2026-12-08T14:00:00-03:00"},
        "end": {"dateTime": "2026-12-08T14:15:00-03:00"},
        "htmlLink": "https://www.google.com/calendar/event?eid=x",
    }
    base.update(kw)
    return base


def test_hangout_link():
    e = event_from_api(item(hangoutLink="https://meet.google.com/abc-defg-hij"), "primary")
    assert e.meeting_url == "https://meet.google.com/abc-defg-hij"
    assert e.platform == "Google Meet"
    assert e.start == datetime(2026, 12, 8, 17, 0, tzinfo=UTC)
    assert e.html_link.startswith("https://www.google.com/calendar")


def test_conference_entry_point_zoom():
    cd = {"entryPoints": [
        {"entryPointType": "phone", "uri": "tel:+1-555"},
        {"entryPointType": "video", "uri": "https://us02web.zoom.us/j/1?pwd=a"},
    ]}
    e = event_from_api(item(conferenceData=cd), "primary")
    assert e.meeting_url == "https://us02web.zoom.us/j/1?pwd=a"
    assert e.platform == "Zoom"


def test_unknown_video_entry_point_still_used():
    cd = {"entryPoints": [{"entryPointType": "video", "uri": "https://video.exemplo.com/sala"}]}
    e = event_from_api(item(conferenceData=cd), "primary")
    assert e.meeting_url == "https://video.exemplo.com/sala"
    assert e.platform == "Videochamada"


def test_cancelled_is_none():
    assert event_from_api(item(status="cancelled"), "primary") is None


def test_declined_flag():
    att = [{"email": "eu@x", "self": True, "responseStatus": "declined"},
           {"email": "outro@x", "responseStatus": "accepted"}]
    assert event_from_api(item(attendees=att), "primary").declined is True


def test_all_day():
    e = event_from_api(item(start={"date": "2026-12-08"}, end={"date": "2026-12-09"}), "primary")
    assert e.all_day is True


def test_falls_back_to_text_links():
    e = event_from_api(item(description='<a href="https://meet.jit.si/Sala">x</a>'), "primary")
    assert e.meeting_url == "https://meet.jit.si/Sala"


def test_missing_summary():
    i = item()
    del i["summary"]
    assert event_from_api(i, "primary").title == "(sem título)"


class FakeRequest:
    def __init__(self, resp):
        self.resp = resp

    def execute(self):
        return self.resp


class FakeEvents:
    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    def list(self, **kw):
        self.calls.append(kw)
        return FakeRequest(self.pages[kw.get("pageToken")])


class FakeService:
    def __init__(self, pages):
        self._events = FakeEvents(pages)

    def events(self):
        return self._events


def test_fetch_paginates_and_sorts():
    pages = {
        None: {"items": [item(id="b", start={"dateTime": "2026-12-08T15:00:00Z"},
                              end={"dateTime": "2026-12-08T16:00:00Z"})], "nextPageToken": "p2"},
        "p2": {"items": [item(id="a"), item(id="c", status="cancelled")]},
    }
    svc = FakeService(pages)
    src = GoogleSource("x.json", service=svc)
    evs = src.fetch(["primary"], datetime(2026, 12, 8, tzinfo=UTC), datetime(2026, 12, 9, tzinfo=UTC))
    assert [e.uid for e in evs] == ["b", "a"] or [e.uid for e in evs] == ["a", "b"]
    assert evs[0].start <= evs[1].start
    assert svc._events.calls[0]["singleEvents"] is True
    assert svc._events.calls[0]["timeMin"] == "2026-12-08T00:00:00+00:00"
