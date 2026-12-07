# Using agendapop

<p class="kicker">The interface is in Brazilian Portuguese · labels are translated below</p>

## The popup

![Stacked popups](assets/img/stacked.png){ width="430" align=right }

At the times you choose (by default 10 minutes before, 1 minute before and at the start), a popup appears in a corner of the main screen:

- **Countdown** at the top, updated every second. The bar turns **yellow** from 1 minute before the start.
- **Title**, time, platform and calendar.
- **Entrar** (join) opens the meeting or webinar link and silences the event's remaining reminders.
- **Abrir evento** (open event) replaces *Entrar* when the event has no link: it opens the event in Google Calendar.
- **Adiar 5 min** (snooze) shows the reminder again 5 minutes later. The duration is configurable.
- **OK** or **×** closes the popup. The next reminder for the event still comes.

The popup is visible on **every workspace** and never takes the keyboard focus, so it won't interrupt what you're typing. Several events stack, one per event, and the popup of an event that already ended closes by itself.

## Supported links

agendapop finds the link in the API's conference data, or in the event's location and description (HTML included).

| Meetings | Webinars and online events |
|---|---|
| Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo Meeting, Discord, Slack huddles | ON24, Gather, YouTube Live, LinkedIn Live, StreamYard, Livestorm, Zoom Events, GoTo Webinar, Twitch, Vimeo, BigMarker, Airmeet, Crowdcast, Hopin |

!!! tip "Event without a link?"
    Webinar invitations often bring the link only in the registration e-mail. Paste it into the event's description, and agendapop shows **Entrar** at the next sync. Unknown platforms can be found by the [optional AI](#settings).

## Settings

Open them with `agendapop settings`, or with **Configurações…** in the tray menu.

=== "Próximos (upcoming)"

    ![Upcoming tab](assets/img/app/tab-proximos.png)

    The next 7 days from the selected calendars, each with the link that was found. Double-click a row to open its link. **Sincronizar agora** fetches the calendar again.

=== "Conta (account)"

    ![Account tab](assets/img/app/tab-conta.png)

    Choose the source (Google OAuth or iCal URL), connect or disconnect the account. See [Connect Google Calendar](connect-google.md).

=== "Agendas (calendars)"

    ![Calendars tab](assets/img/app/tab-agendas.png)

    Tick which calendars trigger reminders (OAuth mode).

=== "Avisos (reminders)"

    ![Reminders tab](assets/img/app/tab-avisos.png)

    | Field | Meaning | Default |
    |---|---|---|
    | Avisar (minutos antes) | Minutes before the start, comma-separated; `0` = at the start | `10, 1, 0` |
    | Adiar por | Snooze length | 5 min |
    | Sincronizar a cada | How often to fetch the calendar | 5 min |
    | Posição | Screen corner | top right |
    | Tocar som | Sound with each popup | on |
    | Avisar eventos de dia inteiro | All-day events, at 9 am | off |

=== "Aparência (appearance)"

    ![Appearance tab](assets/img/app/tab-aparencia.png)

    Theme: **MacGlass** (dark, pixel font) or **Claro** (light). **Mostrar aviso de teste** shows a sample popup right away.

=== "IA (AI)"

    ![AI tab](assets/img/app/tab-ia.png)

    Optional. OpenAI is asked about an event only when:

    - the rules found no meeting link;
    - the event text contains a URL.

    Its answer is accepted only if that exact URL appears in the event, and each event is asked about once (cached). Requires the `ai` extra and your API key, which is stored in the keyring. With `gpt-4o-mini`, the cost is a few cents a month.

=== "Sistema (system)"

    **Iniciar com o sistema**: turn autostart on or off. It also shows where the configuration, state and log files are.

## Pausing reminders

In the tray menu, **Pausar avisos** pauses for 1 hour, 3 hours or until tomorrow, and **Retomar agora** resumes. Reminders missed during a pause are not shown afterwards.

## Command line

| Command | What it does |
|---|---|
| `agendapop` | Run. If it is already running, asks the running instance to sync |
| `agendapop settings` | Open the settings (starts the app if needed) |
| `agendapop sync` | Sync and print the upcoming events |
| `agendapop install-autostart` | Start with every session |
| `agendapop uninstall-autostart` | Stop starting with the session |
| `agendapop --debug …` | Verbose log |

## Files

| Path | Contents |
|---|---|
| `~/.config/agendapop/config.toml` | Settings |
| `~/.config/agendapop/client_secret.json` | Your OAuth credential (suggested location) |
| `~/.local/state/agendapop/state.json` | Reminders already shown and snoozed |
| `~/.local/state/agendapop/agendapop.log` | Log |
| `~/.cache/agendapop/events.json` | Last successful sync (used offline) |
