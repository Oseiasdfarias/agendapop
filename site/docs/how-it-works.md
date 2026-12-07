# How it works

<p class="kicker">Architecture and the decisions that keep reminders reliable</p>

```mermaid
flowchart LR
    subgraph sources [Calendar source]
        A[Google Calendar API<br/>OAuth, read-only]
        B[Secret iCal URL]
    end
    A --> S[SyncService<br/>every 5 min, on wake,<br/>retry after 1 min on failure]
    B --> S
    S --> L[Link finder<br/>23 platforms]
    L -. no link found .-> AI[OpenAI<br/>optional, cached]
    S <--> C[(Event cache<br/>~/.cache)]
    S --> T{{Tick every 15 s}}
    T --> R[Scheduler<br/>wall clock vs. reminders]
    R <--> ST[(Shown and snoozed<br/>~/.local/state)]
    R --> P[Popup<br/>Join · Snooze · OK]
    P -->|Join| BR[Browser / meeting app]
```

## Modules

| Module | Responsibility |
|---|---|
| `sources/google.py` | Calendar API: OAuth desktop flow, `events.list` with `singleEvents`, conference data, your reply to the invitation |
| `sources/ical.py` | Downloads and expands `.ics`: `RRULE`, `EXDATE`, `RECURRENCE-ID`, `STATUS:CANCELLED`, `webcal://` |
| `links.py` | Finds and labels meeting and webinar URLs in text and HTML |
| `scheduler.py` | Decides which reminder to show, and when |
| `sync.py` | Fetch, optional AI enrichment, on-disk cache, error reporting |
| `ai.py` | Optional OpenAI link finder, with validation and cache |
| `ui/` | Popup, confirmation toast, tray and settings (PySide6), QSS themes |
| `autostart.py` | systemd user unit and XDG autostart entry |

The core (everything outside `ui/`) has no Qt dependency and is covered by tests.

## Decisions

### A tick, not long timers

Timers set for "in 10 minutes" drift or get lost when the computer suspends. Instead, every 15 seconds the app compares the **wall clock** with the reminders it still has to show. A suspend only delays the next tick. If a tick comes more than 60 seconds after the last one, the app knows it just woke up and syncs again.

### One popup per event, never a repeat

A reminder is a pair *(event, minutes before)*. When several reminders of the same event fell due while the computer was asleep, only the closest one is shown. Everything that was shown or snoozed is saved to `state.json`, with an atomic write, so restarting the app does not repeat anything. The key includes the start time, so a rescheduled event gets reminders again at its new time. Events that ended more than a day ago are pruned.

### Events in progress and events with no duration

If you turn the computer on while an event is still running, you get one popup for it, because it may still be worth joining. Events with no duration are treated as lasting 5 minutes, so their "starting now" reminder still shows.

### Joining silences the event

Clicking **Entrar** (join) marks the event as done, so no reminder comes after you're already in.

### Offline first

Each successful sync is cached on disk, and reminders always come from that cache. If the network fails, the app keeps the last list and tries again in 1 minute. Every network call has a 30-second timeout, so a stuck connection can't freeze syncing.

### Links: rules first, AI only as a fallback

1. Structured field: `hangoutLink` and video `conferenceData` entry points from the API, and `X-GOOGLE-CONFERENCE` and `URL` from iCal.
2. Rules for 23 platforms, applied to the location and description, with HTML unescaped and trailing punctuation removed.
3. Optional OpenAI, only for events that have a URL but no known platform. The answer is **rejected unless the URL appears literally in the event**, so the model cannot invent a link. Results are cached per event and text.

### Popup outside the window manager

On X11 the popup is an *override-redirect* window, like `dunst` notifications. It appears on every workspace, including in tiling window managers like i3, and never takes the keyboard focus. The trade-off: it can't receive keyboard input, so it is closed with clicks.

### Starting with the session

`graphical-session.target` is not activated by every session (i3 is one example), so a plain systemd unit would never start. Two pieces are combined:

- an XDG autostart entry, which works everywhere, imports `DISPLAY` into the user's systemd and starts the service;
- the service, which restarts the app if it crashes (`Restart=on-failure`).

A local socket keeps a single instance running. Launching the app again asks the running instance to sync or to open its settings.

### Secrets

The OAuth token and the OpenAI key go to the system keyring. If there is no keyring, they go to a `0600` file. Calendar access uses only the read-only `calendar.readonly` scope.

## Roadmap

- [x] Linux: popup, tray, settings, autostart, OAuth and iCal
- [x] Webinar platforms, *Próximos* tab, confirmation after saving
- [ ] Windows: Task Scheduler autostart, packaged build
- [ ] macOS: LaunchAgent, menu bar
- [ ] Wayland (layer-shell popup)
- [ ] PyPI, AUR, Flatpak packages
- [ ] English interface
