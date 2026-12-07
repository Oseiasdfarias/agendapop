# Get started

<p class="kicker">About 5 minutes · Linux with X11 · Python 3.10+</p>

## 1. Install

=== "pipx"

    ```bash
    pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

=== "uv"

    ```bash
    uv tool install "git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

=== "with the optional AI"

    ```bash
    pipx install "agendapop[ai] @ git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

Check that it works:

```bash
agendapop --help
```

## 2. Connect your calendar

Open the settings window:

```bash
agendapop settings
```

In the **Conta** (account) tab, choose one of two sources:

| | Google Calendar API (OAuth) | Secret iCal URL |
|---|---|---|
| Setup | ~5 min, once: create a free OAuth client | ~1 min: copy and paste a URL |
| Changes show up | right away | after a few minutes |
| Meeting link | from a structured field (most reliable) | found in the event text |
| Pick calendars | from a list | one URL per calendar |
| Recommended for | daily use | trying it out |

- **OAuth:** follow [Connect Google Calendar](connect-google.md).
- **iCal:** in Google Calendar, go to **Settings → your calendar → Integrate calendar** and copy the **Secret address in iCal format**. Paste it in the **Conta** tab, one URL per line, and click **Salvar**.

!!! warning "Treat the iCal URL like a password"
    Anyone with it can read that calendar.

## 3. Check that it worked

After **Salvar** (save), agendapop syncs right away and shows a confirmation in the corner of the screen:

<div class="grid" markdown>
![Connected](assets/img/app/toast-ok.png)
![Failed](assets/img/app/toast-err.png)
</div>

Then open the **Próximos** (upcoming) tab: it lists the next 7 days and the link found for each event. You can also use the terminal:

```bash
agendapop sync
```

To see a popup right away, click **Mostrar aviso de teste** (show test reminder) in the **Aparência** (appearance) tab.

## 4. Start with every session

```bash
agendapop install-autostart
```

This also exists as **Iniciar com o sistema** (start with the system) in the **Sistema** tab. It installs:

- a systemd user service that restarts the app if it crashes;
- an XDG autostart entry that starts the service at login.

It works on GNOME, KDE, XFCE, and on i3 or sway sessions that run `dex --autostart`. To undo it: `agendapop uninstall-autostart`.
