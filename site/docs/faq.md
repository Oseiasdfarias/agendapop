# FAQ and troubleshooting

## First checks

```bash
agendapop sync                                  # what it can read right now
tail -n 30 ~/.local/state/agendapop/agendapop.log
systemctl --user status agendapop               # is the service running?
```

## Reminders

??? question "No reminder shows up."
    1. Run `agendapop sync`. If your event is not in the list, check that its calendar is ticked in **Agendas** (calendars).
    2. Check **Avisos** (reminders): the reminder times must include the moment you expected.
    3. Reminders may be paused from the tray (**Pausar avisos**).
    4. Declined and cancelled events are skipped, and all-day events are skipped by default.

??? question "My event is in the calendar but not in *Próximos* (upcoming)."
    *Próximos* covers the next **7 days**. Events further ahead show up as they get closer. Also check that the event's calendar is ticked.

??? question "The popup has *Abrir evento* (open event) instead of *Entrar* (join)."
    The event has no link that agendapop recognizes. Paste the meeting or webinar link into the event's description. If the platform is unusual, turn on the optional AI in the **IA** tab.

??? question "The computer was asleep at reminder time."
    When it wakes up, agendapop syncs again and shows **one** popup per event that is still running, not one per missed reminder. Events that already ended are skipped.

??? question "Why doesn't Esc close the popup?"
    On X11, the popup sits outside the window manager so it can appear on every workspace without stealing your keyboard. The trade-off is that it gets no key presses. Use the buttons.

## Connection

??? question "Error 403: access_denied when connecting."
    The Google Cloud app is in **Testing** and your e-mail is not a test user. [Publish the app](connect-google.md#4-publish-the-app-important) or add yourself as a test user, then click **Conectar** again.

??? question "*Conta não conectada* (account not connected) after a few days."
    While the app is in Testing, Google expires the token every 7 days. Publish it and connect again.

??? question "I clicked *Salvar* (save) and nothing happened."
    Saving shows a confirmation in the corner of the screen: green when the sync worked, red with the reason when it didn't. If the Google account isn't connected yet, the window stays open and asks you to connect first.

## Desktop

??? question "I don't see a tray icon."
    Your panel has no system tray, which is common with i3 and eww, or with a polybar that has no `tray` module. Everything else works. Open the settings with `agendapop settings`, or bind a key in i3:

    ```
    bindsym $mod+Shift+c exec --no-startup-id agendapop settings
    ```

??? question "Does it work on Wayland?"
    Not yet: the popup relies on X11 to appear above every window. Wayland support (layer-shell) is on the roadmap. On GNOME or KDE with Wayland you can try running it under XWayland with `QT_QPA_PLATFORM=xcb agendapop` (untested).

??? question "Windows or macOS?"
    Coming next. The interface is Qt, so it already runs there, but autostart and testing on those systems are still to do.

## Privacy

??? question "Does it send my calendar anywhere?"
    No. Events are read from Google with a read-only scope and kept on your computer. If you turn on the optional AI, only the location and description of events **without** a recognized link are sent to OpenAI, once per event.

??? question "How do I remove everything?"
    ```bash
    agendapop uninstall-autostart
    pipx uninstall agendapop        # or: uv tool uninstall agendapop
    rm -rf ~/.config/agendapop ~/.local/state/agendapop ~/.cache/agendapop
    ```
    Then revoke access at <https://myaccount.google.com/permissions>.
