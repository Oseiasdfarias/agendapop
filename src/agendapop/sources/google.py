"""Fonte de eventos via Google Calendar API (OAuth, somente leitura)."""
from __future__ import annotations

import logging
from datetime import date, datetime

from ..links import find_meeting_url, platform_of
from ..models import Event
from ..secrets import get_secret, set_secret
from ..timeutil import to_utc

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]
TOKEN = "google_token"
log = logging.getLogger(__name__)


def _when(value: dict) -> tuple[datetime, bool]:
    if "dateTime" in value:
        return to_utc(datetime.fromisoformat(value["dateTime"].replace("Z", "+00:00")))
    return to_utc(date.fromisoformat(value["date"]))


def event_from_api(item: dict, calendar: str) -> Event | None:
    if item.get("status") == "cancelled":
        return None
    start, all_day = _when(item["start"])
    end, _ = _when(item.get("end", item["start"]))
    location = item.get("location", "") or ""
    description = item.get("description", "") or ""
    meeting_url = platform = None
    if item.get("hangoutLink"):
        meeting_url = item["hangoutLink"]
    else:
        for ep in (item.get("conferenceData") or {}).get("entryPoints", []):
            if ep.get("entryPointType") == "video" and ep.get("uri"):
                meeting_url = ep["uri"]
                break
    if meeting_url:
        platform = platform_of(meeting_url) or "Videochamada"
    else:
        found = find_meeting_url(location, description)
        if found:
            meeting_url, platform = found
    declined = any(a.get("self") and a.get("responseStatus") == "declined"
                   for a in item.get("attendees", []))
    return Event(
        uid=item.get("id", ""),
        calendar=calendar,
        title=item.get("summary") or "(sem título)",
        start=start,
        end=end,
        all_day=all_day,
        meeting_url=meeting_url,
        platform=platform,
        location=location,
        description=description,
        html_link=item.get("htmlLink"),
        declined=declined,
    )


class GoogleSource:
    def __init__(self, client_secret_path: str, service=None):
        self.client_secret_path = client_secret_path
        self._service = service
        self._names: dict[str, str] = {}

    # --- autenticação -------------------------------------------------
    def _credentials(self):
        import json

        from google.auth.exceptions import RefreshError
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials

        raw = get_secret(TOKEN)
        if not raw:
            return None
        creds = Credentials.from_authorized_user_info(json.loads(raw), SCOPES)
        if creds.valid:
            return creds
        if creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                log.warning("token do Google revogado ou expirado; reconecte nas configurações")
                return None
            set_secret(TOKEN, creds.to_json())
            return creds
        return None

    def is_authorized(self) -> bool:
        try:
            return self._credentials() is not None
        except Exception:
            return False

    def authorize(self) -> None:
        from google_auth_oauthlib.flow import InstalledAppFlow

        flow = InstalledAppFlow.from_client_secrets_file(self.client_secret_path, SCOPES)
        creds = flow.run_local_server(port=0, open_browser=True,
                                      success_message="agendapop conectado. Pode fechar esta aba.")
        set_secret(TOKEN, creds.to_json())
        self._service = None

    def disconnect(self) -> None:
        set_secret(TOKEN, None)
        self._service = None

    def service(self):
        if self._service is None:
            from googleapiclient.discovery import build

            creds = self._credentials()
            if creds is None:
                raise PermissionError("Google Agenda não conectada")
            self._service = build("calendar", "v3", credentials=creds, cache_discovery=False)
        return self._service

    # --- leitura -------------------------------------------------------
    def list_calendars(self) -> list[tuple[str, str]]:
        out, token = [], None
        while True:
            resp = self.service().calendarList().list(pageToken=token).execute()
            for c in resp.get("items", []):
                name = c.get("summaryOverride") or c.get("summary") or c["id"]
                out.append((c["id"], name))
                self._names[c["id"]] = name
                if c.get("primary"):
                    self._names["primary"] = name
            token = resp.get("nextPageToken")
            if not token:
                return out

    def fetch(self, calendar_ids: list[str], start: datetime, end: datetime) -> list[Event]:
        if not self._names:
            try:
                self.list_calendars()
            except Exception:
                pass
        events: list[Event] = []
        for cal_id in calendar_ids:
            token = None
            while True:
                kw = dict(calendarId=cal_id, timeMin=start.isoformat(), timeMax=end.isoformat(),
                          singleEvents=True, orderBy="startTime", maxResults=250)
                if token:
                    kw["pageToken"] = token
                resp = self.service().events().list(**kw).execute()
                for it in resp.get("items", []):
                    ev = event_from_api(it, self._names.get(cal_id, cal_id))
                    if ev is not None:
                        events.append(ev)
                token = resp.get("nextPageToken")
                if not token:
                    break
        return sorted(events, key=lambda e: e.start)
