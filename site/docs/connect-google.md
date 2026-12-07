# Connect Google Calendar

<p class="kicker">OAuth · read-only · about 5 minutes, once</p>

Google requires each user of a desktop app like agendapop to create their own OAuth client. It is free, and you only do it once. Access is **read-only** (`calendar.readonly`), and the token is stored in your system keyring.

## 1. Create a Google Cloud project

1. Go to <https://console.cloud.google.com/> with the same Google account as your calendar.
2. In the project picker at the top, click **New project**, name it `agendapop` and click **Create**.
3. Check that the new project is selected at the top of the page.

## 2. Enable the Calendar API

**☰ → APIs & Services → Library**, search for **Google Calendar API** and click **Enable**.

## 3. Configure the consent screen

1. Go to **APIs & Services → OAuth consent screen** (in newer consoles it is called **Google Auth Platform**) and click **Get started**.
2. Fill in:
    - App name: `agendapop`;
    - support e-mail: yours;
    - Audience: **External**;
    - contact e-mail: yours.
3. Accept the terms and click **Create**.

## 4. Publish the app (important)

On the **Audience** page, click **Publish app** and confirm. The status changes to **In production**.

!!! danger "If you skip this step"
    While the app is in **Testing**, two things go wrong:

    - Google blocks anyone who is not on the **Test users** list, with *Error 403: access_denied*;
    - it expires the token every **7 days**, so you would have to reconnect every week.

    A personal app does not need Google's verification. Publishing it only means you will see an "unverified app" warning when you authorize it.

If you prefer to stay in Testing, at least add your own e-mail under **Audience → Test users**.

## 5. Create the credential

1. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**.
2. For the application type, choose **Desktop app**, then click **Create**.
3. Click **Download JSON**.

Keep the file in a stable place, not in Downloads, where it can be deleted by accident:

```bash
mkdir -p ~/.config/agendapop
mv ~/Downloads/client_secret_*.json ~/.config/agendapop/client_secret.json
chmod 600 ~/.config/agendapop/client_secret.json
```

When the file is at `~/.config/agendapop/client_secret.json`, agendapop **fills in the path by itself**.

## 6. Connect in agendapop

![Account tab](assets/img/app/tab-conta.png){ width="560" }

1. Run `agendapop settings`. In the **Conta** tab, choose **Google Agenda (OAuth)** and check the file path.
2. Click **Conectar conta Google** (connect Google account). Your browser opens.
3. Choose your account. On *"Google hasn't verified this app"*, click **Advanced → Go to agendapop (unsafe)**. The app is yours, so this is expected.
4. Allow it to **see your calendars** and continue. Back in agendapop, the tab shows **✓ Conta conectada** (account connected).
5. In the **Agendas** (calendars) tab, click **Carregar agendas da conta** (load calendars) and tick the ones that should trigger reminders.
6. Click **Salvar** (save). A green **✓ Agenda conectada** confirmation appears in the corner of the screen.

![Calendars tab](assets/img/app/tab-agendas.png){ width="560" }

## Common errors

| What you see | Why | Fix |
|---|---|---|
| *Error 403: access_denied*, "app is being tested" | Consent screen in **Testing** and your e-mail is not a test user | [Publish the app](#4-publish-the-app-important) or add yourself as a test user, then click **Conectar** again |
| "Google hasn't verified this app" | Normal for a personal app | **Advanced → Go to agendapop (unsafe)** |
| Saving shows *"Conecte a conta Google antes de salvar"* | You saved before connecting | Click **Conectar conta Google** first |
| It worked, then *"Conta não conectada"* a week later | The app is still in **Testing**, so the token expired | Publish the app and connect again |
| "Access blocked: invalid request" | Wrong credential type | Create a credential of type **Desktop app** |

To disconnect, click **Desconectar** (disconnect) in the **Conta** tab. You can also revoke access at <https://myaccount.google.com/permissions>.
