from agendapop.links import find_meeting_url


def test_google_meet():
    assert find_meeting_url("entre em https://meet.google.com/abc-defg-hij agora") == (
        "https://meet.google.com/abc-defg-hij", "Google Meet")


def test_zoom_keeps_query():
    url = "https://us02web.zoom.us/j/123456789?pwd=abcXYZ"
    assert find_meeting_url(f"Zoom: {url}") == (url, "Zoom")


def test_teams_inside_html_is_unescaped():
    html = '<a href="https://teams.microsoft.com/l/meetup-join/19%3ameeting_x/0?context=%7b%7d&amp;a=1">Join</a>'
    url, platform = find_meeting_url(html)
    assert platform == "Microsoft Teams"
    assert url == "https://teams.microsoft.com/l/meetup-join/19%3ameeting_x/0?context=%7b%7d&a=1"


def test_trailing_punctuation_is_dropped():
    assert find_meeting_url("(https://meet.google.com/abc-defg-hij).")[0] == "https://meet.google.com/abc-defg-hij"
    assert find_meeting_url("<https://meet.jit.si/MinhaSala>")[0] == "https://meet.jit.si/MinhaSala"


def test_no_link_returns_none():
    assert find_meeting_url("Sala 3, prédio B", None, "") is None


def test_first_text_with_match_wins():
    r = find_meeting_url("https://zoom.us/j/1", "https://meet.google.com/aaa-bbbb-ccc")
    assert r == ("https://zoom.us/j/1", "Zoom")


def test_other_platforms():
    assert find_meeting_url("https://acme.webex.com/meet/fulano")[1] == "Webex"
    assert find_meeting_url("https://whereby.com/sala")[1] == "Whereby"
    assert find_meeting_url("https://discord.gg/abc123")[1] == "Discord"


def test_generic_url_is_not_a_meeting():
    assert find_meeting_url("veja https://docs.google.com/document/d/1") is None


def test_active_until_has_minimum_length():
    from datetime import datetime, timedelta, timezone
    from agendapop.models import Event
    t = datetime(2026, 12, 8, tzinfo=timezone.utc)
    e = Event(uid="u", calendar="c", title="t", start=t, end=t, all_day=False)
    assert e.active_until == t + timedelta(minutes=5)
    long = Event(uid="u", calendar="c", title="t", start=t, end=t + timedelta(hours=1), all_day=False)
    assert long.active_until == t + timedelta(hours=1)


def test_webinar_platforms():
    cases = {
        "https://event.on24.com/wcc/r/5562909/CCF13DAC52812B08B2771682AC8E4B3E": "ON24",
        "https://app.v2.gather.town/app/verzel-8b9/meeting/54daae1b": "Gather",
        "https://www.youtube.com/live/abc123": "YouTube",
        "https://youtube.com/watch?v=abc123": "YouTube",
        "https://youtu.be/abc123": "YouTube",
        "https://www.linkedin.com/events/7270000000000000000/": "LinkedIn Live",
        "https://streamyard.com/watch/abc": "StreamYard",
        "https://app.livestorm.co/empresa/evento": "Livestorm",
        "https://events.zoom.us/ev/abc": "Zoom Events",
        "https://attendee.gotowebinar.com/register/123": "GoTo Webinar",
        "https://www.twitch.tv/awsonair": "Twitch",
        "https://vimeo.com/event/123": "Vimeo",
        "https://www.bigmarker.com/serie/evento": "BigMarker",
        "https://www.airmeet.com/e/abc": "Airmeet",
        "https://www.crowdcast.io/c/abc": "Crowdcast",
        "https://app.hopin.com/events/abc": "Hopin",
    }
    for url, name in cases.items():
        assert find_meeting_url(f"Link do Evento: {url} Obrigado") == (url, name), url


def test_youtube_channel_page_is_not_a_meeting():
    assert find_meeting_url("https://www.youtube.com/@canal") is None
