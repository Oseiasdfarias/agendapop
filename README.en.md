# agendapop

**Google Calendar** reminders you won't miss. A popup stays on screen until you act on it.
For online events (Meet, Zoom, Teams, Webex, Jitsi…) it shows a **Join** button.
It starts automatically when you log in.

[Português](README.md)

![popup](docs/img/popup-macglass.png)

## Features

- Reminders at the times you choose (default: 10 min before, 1 min before and at start).
- The popup stays on top and shows on every workspace. It has three buttons:
  - **Entrar** joins the meeting;
  - **Adiar** reminds you again in 5 minutes;
  - **OK** closes the reminder.
- It detects Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo, Discord and Slack links.
  It can optionally use OpenAI to find links that the rules miss.
- It handles suspend, network loss and restarts:
  - reminders missed during suspend become a single popup;
  - without internet, it uses the last cache;
  - a reminder it has already shown never shows again.
- Declined and cancelled events are ignored. All-day events are optional.
- It has a settings window and a tray menu with upcoming events, if your panel has a tray.

> Linux (X11) only for now. Windows and macOS are planned: the code uses Qt, which runs there too,
> but autostart and testing on those systems are still missing.

## Install

Requires Python 3.10 or newer.

```bash
pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
agendapop settings
agendapop install-autostart
```

## Connecting your calendar

There are two modes. Pick one in the **Conta** tab.

### A) OAuth (recommended)

Changes appear right away, and the Meet link comes from its own API field.
Google requires each user to create their own OAuth client:

1. Create a project at <https://console.cloud.google.com/>.
2. Enable the **Google Calendar API**.
3. Set up the OAuth consent screen: choose **External** and add your own e-mail under **Test users**.
4. Create an OAuth client ID of type **Desktop app** and download the JSON.
5. In agendapop:
   - in **Conta → Escolher…**, select the JSON;
   - click **Conectar conta Google** and authorize in the browser;
   - load your calendars and tick the ones that should trigger reminders.

Access is read-only (`calendar.readonly`). The token is stored in the system keyring.
While the app is in "Testing" mode, Google expires the token every 7 days.
To avoid reconnecting, publish the app as "In production"; a personal app does not need verification.

### B) Secret iCal URL (simpler)

1. In Google Calendar, open **Settings** and pick the calendar.
2. Copy the **Secret address in iCal format**.
3. Paste it into agendapop, one URL per line.

No credentials are needed, but changes may take a few minutes to show up. Treat this URL like a password.

## Autostart (Linux)

`agendapop install-autostart` creates two files:

- a systemd user service, which restarts the app if it crashes;
- an XDG autostart entry, which starts the service at login.

This works on GNOME, KDE, XFCE, and on i3 or sway sessions that run `dex --autostart`.

## OpenAI (optional)

OpenAI is used only when an event has a link that does not match any known platform.
An answer is accepted only if the URL appears verbatim in the event text, and each result is cached.

## License

MIT
