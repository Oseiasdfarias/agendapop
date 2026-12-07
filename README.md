<p align="center">
<img src="https://img.shields.io/badge/python-3776AB.svg?style=for-the-badge&logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Qt_6_·_PySide6-41CD52.svg?style=for-the-badge&logo=qt&logoColor=white">
<img src="https://img.shields.io/badge/Google_Calendar_API-4285F4.svg?style=for-the-badge&logo=googlecalendar&logoColor=white">
<img src="https://img.shields.io/badge/iCalendar-5A6B7C.svg?style=for-the-badge">
<img src="https://img.shields.io/badge/Linux-FCC624.svg?style=for-the-badge&logo=linux&logoColor=black">
<img src="https://img.shields.io/badge/systemd-30D475.svg?style=for-the-badge">
<img src="https://img.shields.io/badge/OpenAI_(optional)-412991.svg?style=for-the-badge">
<img src="https://img.shields.io/badge/pytest-0A9EDC.svg?style=for-the-badge&logo=pytest&logoColor=white">
<img src="https://img.shields.io/badge/uv-DE5FE9.svg?style=for-the-badge&logo=uv&logoColor=white">
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/logo-dark.svg">
    <img alt="agendapop" src="docs/img/logo-light.svg" width="420">
  </picture>
</h1>

<p align="center">
  <b>Google Calendar reminders you can't miss: a popup that stays on screen until you act, with a one-click <i>Join</i> button for online meetings.</b>
</p>

<p align="center">
<a href="https://github.com/Oseiasdfarias/agendapop/actions/workflows/tests.yml"><img src="https://github.com/Oseiasdfarias/agendapop/actions/workflows/tests.yml/badge.svg?branch=develop"></a>
<img src="https://img.shields.io/badge/python-3.10_|_3.11_|_3.12-3776AB.svg?style=flat-square">
<img src="https://img.shields.io/badge/platform-Linux_(X11)-FCC624.svg?style=flat-square">
<img src="https://img.shields.io/badge/status-alpha-E3A008.svg?style=flat-square">
<img src="https://img.shields.io/badge/calendar_access-read--only-2EA44F.svg?style=flat-square">
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8ec07c.svg?style=flat-square"></a>
</p>

<p align="center">
  <a href="#why">Why</a>
  • <a href="#features">Features</a>
  • <a href="#how-it-works">How it works</a>
  • <a href="#getting-started">Getting started</a>
  • <a href="#connect-your-calendar">Connect your calendar</a>
  • <a href="#faq">FAQ</a>
  • <a href="#roadmap">Roadmap</a>
</p>

<p align="center"><b>English</b> · <a href="README.pt-BR.md">Português</a></p>

> **Status:** alpha, in daily use by the author on Linux (i3/X11). Windows and macOS are on the roadmap: the UI is Qt, so the code already runs there, but autostart and testing on those systems are still to do. The interface is in Brazilian Portuguese.

<p align="center">
  <img src="docs/img/demo.gif" alt="A popup counting down to a meeting: 10 min, 5 min, 1 min, then it turns yellow when the meeting starts" width="430">
</p>
<p align="center"><sub>The popup counts down live and turns yellow when the meeting starts. It stays until you click <b>Entrar</b> (join), <b>Adiar</b> (snooze) or <b>OK</b>.</sub></p>

## Why

The built-in Google Calendar notifications are easy to miss. They disappear after a few seconds, they live in a browser tab that may be closed, and the meeting link is two clicks away. **agendapop** runs as a small desktop app that:

- **won't let a meeting slip by**: the popup stays on top, on every workspace, until you act;
- **gets you in with one click**: Meet, Zoom, Teams, Webex, Jitsi and others are detected and opened directly;
- **survives real life**: suspend/resume, Wi-Fi drops, reboots and app restarts never cause a missed or duplicated reminder.

## Features

<table>
  <tr>
    <td width="50%"><img src="docs/img/stacked.png" alt="Three stacked popups: Google Meet, Zoom and Microsoft Teams"></td>
    <td width="50%"><img src="docs/img/settings-conta.png" alt="Settings window, account tab"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Stacked reminders</b>: one per event, in the corner you choose</sub></td>
    <td align="center"><sub><b>Settings window</b>: account, calendars, reminders, theme, AI, autostart</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/img/settings-avisos.png" alt="Settings window, reminders tab"></td>
    <td width="50%"><img src="docs/img/light.png" alt="Popup in the light theme"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Your timing</b>: any minutes before (default 10, 1 and at start)</sub></td>
    <td align="center"><sub><b>Two themes</b>: dark pixel <i>macglass</i> (default) and light</sub></td>
  </tr>
</table>

| | |
|---|---|
| **Persistent popup** | Frameless, always on top, visible on every workspace. Live countdown. Buttons: Join, Snooze *N* min, OK. |
| **Meeting links** | Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo, Discord and Slack huddles, taken from the API's conference data or found in the location or description (HTML included). |
| **Two calendar sources** | Google Calendar API over OAuth (read-only, real time) or a secret iCal URL (no setup). Recurring events, exceptions and time zones are handled. |
| **Robust scheduling** | A 15-second tick compares the wall clock with the reminders it still has to show, so suspend never loses one. Overdue reminders for the same event collapse into one popup. What was shown is saved, so restarts don't repeat reminders. |
| **Offline** | The last successful sync is cached on disk. A failed sync is retried after 1 minute. |
| **Sensible filtering** | Declined and cancelled events are skipped. All-day events are optional (shown at 9 am). Joining a meeting silences its remaining reminders. |
| **Tray menu** | Upcoming events (click to join), sync now, pause for 1 h / 3 h / until tomorrow, settings, quit. Optional: the app works without a tray. |
| **Starts with your session** | A systemd user service with `Restart=on-failure`, started by an XDG autostart entry. It works on GNOME, KDE, XFCE and i3/sway with `dex`. |
| **Optional AI** | OpenAI looks for a meeting link only when the rules found none. Its answer is accepted only if the URL appears verbatim in the event, and each event is asked about once (cached). |
| **Secrets kept safe** | The OAuth token and the API key go in the system keyring, or in a `0600` file if there is no keyring. |

## How it works

```mermaid
flowchart LR
    subgraph sources [Calendar source]
        A[Google Calendar API<br/>OAuth, read-only]
        B[Secret iCal URL]
    end
    A --> S[SyncService<br/>every 5 min, on wake,<br/>retry after failure]
    B --> S
    S --> L[Link finder<br/>regex per platform]
    L -. no link found .-> AI[OpenAI<br/>optional, cached]
    S <--> C[(Event cache<br/>~/.cache)]
    S --> T{{Tick every 15 s}}
    T --> R[Scheduler<br/>wall clock vs. reminders]
    R <--> ST[(Shown and snoozed<br/>~/.local/state)]
    R --> P[Popup<br/>Join · Snooze · OK]
    P -->|Join| BR[Browser / meeting app]
```

| Module | What it does |
| --- | --- |
| `sources/google.py` | Calendar API client: OAuth installed-app flow, `events.list` with `singleEvents`, conference data, attendee status |
| `sources/ical.py` | Downloads and expands `.ics` feeds (`RRULE`, `EXDATE`, `RECURRENCE-ID`, `STATUS:CANCELLED`), accepts `webcal://` |
| `links.py` | Finds and labels meeting URLs in free text and HTML |
| `scheduler.py` | Decides what to show, built for suspend and restarts; atomic JSON state |
| `sync.py` | Fetch, optional AI enrichment, on-disk cache, error reporting |
| `ui/` | Popup, tray and settings (PySide6), themes in QSS |
| `autostart.py` | systemd user unit and XDG autostart entry |

The core (everything outside `ui/`) has no Qt dependency and is covered by tests.

## Getting started

Requires **Python 3.10+** on Linux with X11.

```bash
pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
# or: uv tool install "git+https://github.com/Oseiasdfarias/agendapop.git"
# with the optional AI fallback:
#     pipx install "agendapop[ai] @ git+https://github.com/Oseiasdfarias/agendapop.git"

agendapop settings            # connect your calendar
agendapop install-autostart   # start with your session from now on
```

| Command | What it does |
| --- | --- |
| `agendapop` | Run. If already running, asks the running instance to sync |
| `agendapop settings` | Open the settings window (starts the app if needed) |
| `agendapop sync` | Sync and print the upcoming events to the terminal |
| `agendapop install-autostart` / `uninstall-autostart` | Turn autostart on or off |
| `agendapop --debug …` | Verbose log |

Files: config `~/.config/agendapop/config.toml`, state and log `~/.local/state/agendapop/`, cache `~/.cache/agendapop/`.

## Connect your calendar

### Option A: Google Calendar API (recommended)

Changes show up right away, and meeting links come from a structured field. Google requires each user to create their own OAuth client. It is free and takes about 5 minutes:

1. Create a project at <https://console.cloud.google.com/>.
2. **APIs & Services → Library**: enable the **Google Calendar API**.
3. **APIs & Services → OAuth consent screen**: choose **External**, fill in the app name and your e-mail, and add your own e-mail under **Test users**.
4. **APIs & Services → Credentials → Create credentials → OAuth client ID**: type **Desktop app**, then download the JSON.
5. In agendapop:
   - **Conta → Escolher…**: pick the JSON;
   - **Conectar conta Google**: authorize in the browser;
   - **Agendas → Carregar agendas da conta**: tick the calendars that should trigger reminders.

> [!NOTE]
> While the consent screen is in **Testing**, Google expires the token every 7 days. To avoid reconnecting, switch it to **In production**: a personal app does not need verification, Google only shows an "unverified app" warning when you authorize it.

### Option B: secret iCal URL (no setup)

Google Calendar → **Settings** → your calendar → **Integrate calendar** → copy the **Secret address in iCal format** and paste it in **Conta**, one URL per line. Changes can take a few minutes to reach the feed.

> [!WARNING]
> Anyone with the secret iCal URL can read that calendar. Treat it like a password.

## FAQ

<details>
<summary><b>I don't see a tray icon.</b></summary>

Your panel has no system tray (common on i3 with eww or a polybar without `tray`). Everything else works: open the settings with `agendapop settings`, or bind a key in i3:

```
bindsym $mod+Shift+c exec --no-startup-id agendapop settings
```
</details>

<details>
<summary><b>Why doesn't Esc close the popup?</b></summary>

On X11 the popup sits outside the window manager, like `dunst` notifications, so it shows on every workspace and never steals focus while you type. The trade-off is that it gets no keyboard input. Click the buttons instead.
</details>

<details>
<summary><b>The computer was asleep during a reminder. What happens?</b></summary>

When it wakes up, agendapop syncs again and shows **one** popup for each event that is still running, never one per missed reminder. Events that already ended are skipped.
</details>

<details>
<summary><b>Does it send my calendar anywhere?</b></summary>

No. Events are read from Google and kept on your machine. If you turn on the optional AI, only the location and description of events **without** a recognized meeting link are sent to OpenAI, once per event.
</details>

<details>
<summary><b>No reminders show up.</b></summary>

Run `agendapop sync` to see which events it can read, and check `~/.local/state/agendapop/agendapop.log`.
</details>

## Roadmap

- [x] Linux: popup, tray, settings, autostart, OAuth and iCal sources
- [x] Optional OpenAI link finder
- [ ] Windows: Task Scheduler autostart, packaged build
- [ ] macOS: LaunchAgent, menu bar app
- [ ] Wayland (layer-shell popup)
- [ ] Packaging: PyPI, AUR, Flatpak
- [ ] English UI

## Development

```bash
git clone https://github.com/Oseiasdfarias/agendapop.git && cd agendapop
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest
```

The design spec and the implementation plan live in [`docs/superpowers/`](docs/superpowers/). Issues and pull requests are welcome; please target the `develop` branch.

## License

[MIT](LICENSE)
