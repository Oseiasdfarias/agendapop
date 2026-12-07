# agendapop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** App de bandeja em Python/Qt que lê a Google Agenda (OAuth ou iCal) e mostra popups persistentes com botão para entrar na reunião, iniciando sozinho no login.

**Architecture:** Núcleo puro e testável (modelos, extração de link, fontes, agendador, config) sem Qt; camada `ui/` em PySide6 só consome o núcleo. Um tick de 15 s decide quais lembretes disparar a partir do relógio de parede e de um estado persistido; a sincronização roda em thread e mantém cache.

**Tech Stack:** Python ≥3.10, PySide6, google-api-python-client, google-auth-oauthlib, icalendar, recurring-ical-events, requests, keyring, tomli-w, openai (extra opcional), pytest.

**Spec:** `docs/superpowers/specs/2026-12-07-agendapop-design.md`

## Global Constraints

- Python ≥3.10; pacote `src/agendapop`, comando `agendapop`.
- Escopo OAuth: `https://www.googleapis.com/auth/calendar.readonly`.
- Config: `~/.config/agendapop/config.toml`; estado: `~/.local/state/agendapop/`; cache: `~/.cache/agendapop/` (respeitar `XDG_*`).
- Padrões: antecedências `[10, 1, 0]` min, adiar 5 min, sync a cada 5 min, tick 15 s, janela de busca −1 h a +36 h, modelo OpenAI `gpt-4o-mini`, tema `macglass`, canto `top-right`.
- Segredos (token OAuth, chave OpenAI) via `keyring`, serviço `agendapop`; fallback arquivo `0600` em `~/.config/agendapop/secrets.json`.
- OpenAI nunca é necessária; qualquer erro dela é ignorado.
- Textos da interface em português.
- Licença MIT.

## Review Focus

1. Eventos em outro fuso / horário de verão e eventos de dia inteiro (`date` sem hora): horários comparados sempre em UTC aware; dia inteiro ignorado por padrão. → testes na Task 3 e Task 5.
2. Volta da suspensão com vários lembretes vencidos do mesmo evento: um único popup; evento já terminado: nenhum. → Task 5.
3. Evento remarcado ou cancelado (`STATUS:CANCELLED`, `EXDATE`, `status=cancelled` na API): lembrete antigo não dispara, novo horário dispara. → Task 3, 4, 5.
4. Falha de rede na sincronização: mantém último cache em disco, app não quebra. → Task 8 (`SyncService`) com teste.
5. Reinício do app no meio do período: lembrete já mostrado não reaparece. → Task 5.

---

### Task 1: Esqueleto, modelo e extração de link

**Files:**
- Create: `pyproject.toml`, `.gitignore`, `src/agendapop/__init__.py`, `src/agendapop/models.py`, `src/agendapop/links.py`
- Test: `tests/test_links.py`

**Interfaces:**
- Produces: `Event` (dataclass frozen): `uid: str, calendar: str, title: str, start: datetime, end: datetime, all_day: bool, meeting_url: str | None = None, location: str = "", description: str = "", html_link: str | None = None, declined: bool = False`; propriedade `key -> str` = `f"{uid}@{start.isoformat()}"`.
- Produces: `find_meeting_url(*texts: str | None) -> tuple[str, str] | None` retorna `(url, plataforma)`; plataformas: `Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo, Discord, Slack`.

- [ ] Step 1: testes: Meet `https://meet.google.com/abc-defg-hij` → `("https://meet.google.com/abc-defg-hij","Google Meet")`; Zoom `https://us02web.zoom.us/j/123?pwd=x`; Teams `https://teams.microsoft.com/l/meetup-join/...` dentro de HTML com `&amp;` (deve des-escapar); URL seguida de `)`/`.`/`>` não inclui o caractere; texto sem link → `None`; primeiro texto com match vence.
- [ ] Step 2: `pytest tests/test_links.py` → FAIL.
- [ ] Step 3: implementar com `html.unescape` + regex por plataforma, cortando pontuação final.
- [ ] Step 4: `pip install -e .[dev]` em `.venv` (uv), `pytest` → PASS.
- [ ] Step 5: commit `feat: modelo de evento e extração de link de reunião`.

### Task 2: Configuração e segredos

**Files:** Create `src/agendapop/paths.py`, `src/agendapop/config.py`, `src/agendapop/secrets.py`; Test `tests/test_config.py`

**Interfaces:**
- Produces: `paths.config_dir() / state_dir() / cache_dir() -> Path` (XDG, criam a pasta).
- Produces: `Config` dataclass: `source: Literal["google","ical"]="google"`, `client_secret_path: str=""`, `calendars: list[str]=["primary"]`, `ical_urls: list[str]=[]`, `offsets_min: list[int]=[10,1,0]`, `snooze_min: int=5`, `sync_min: int=5`, `notify_all_day: bool=False`, `sound: bool=True`, `corner: str="top-right"`, `theme: str="macglass"`, `ai_enabled: bool=False`, `ai_model: str="gpt-4o-mini"`, `autostart: bool=False`. `Config.load(path: Path|None=None) -> Config`, `Config.save(path: Path|None=None) -> None`.
- Produces: `get_secret(name: str) -> str|None`, `set_secret(name: str, value: str|None) -> None` (None apaga). Nomes: `"google_token"`, `"openai_key"`.

- [ ] Step 1: testes: carregar arquivo inexistente devolve padrões; salvar/carregar ida-e-volta; chave desconhecida no TOML é ignorada; `offsets_min` normaliza para únicos e ordem decrescente; secrets com keyring falho (monkeypatch levantando `keyring.errors.KeyringError`) usam arquivo com modo `0o600`.
- [ ] Step 2: FAIL. Step 3: implementar (tomllib/tomli_w). Step 4: PASS. Step 5: commit `feat: configuração e armazenamento de segredos`.

### Task 3: Fonte iCal

**Files:** Create `src/agendapop/sources/__init__.py`, `src/agendapop/sources/ical.py`; Test `tests/test_ical.py`, `tests/data/*.ics`

**Interfaces:**
- Produces: `parse_ical(data: bytes, start: datetime, end: datetime, calendar: str) -> list[Event]`; `fetch_ical(url: str, start, end, timeout=20) -> list[Event]` (requests, levanta em erro HTTP).
- Link: `X-GOOGLE-CONFERENCE` → `URL` → `find_meeting_url(location, description)`.

- [ ] Step 1: testes com `.ics` fixos: evento simples com `TZID=America/Sao_Paulo` vira UTC aware correto; RRULE semanal com EXDATE expande e pula a data excluída; `STATUS:CANCELLED` some; dia inteiro tem `all_day=True` e start à meia-noite local; `X-GOOGLE-CONFERENCE` vira `meeting_url`; evento fora da janela não aparece; instância remarcada (`RECURRENCE-ID`) aparece no novo horário.
- [ ] Step 2: FAIL. Step 3: implementar com `recurring_ical_events.of(cal).between(start, end)`. Step 4: PASS. Step 5: commit `feat: fonte iCal`.

### Task 4: Fonte Google Calendar API

**Files:** Create `src/agendapop/sources/google.py`; Test `tests/test_google.py`

**Interfaces:**
- Produces: `class GoogleSource(client_secret_path: str)`: `authorize() -> None` (InstalledAppFlow `run_local_server(port=0)`, salva token com `set_secret("google_token", creds.to_json())`); `is_authorized() -> bool`; `list_calendars() -> list[tuple[str, str]]` (id, nome); `fetch(calendar_ids: list[str], start, end) -> list[Event]`. Token expirado é renovado e regravado; `RefreshError` → `is_authorized()` False.
- Produces: `event_from_api(item: dict, calendar: str) -> Event | None` (função pura, testável).

- [ ] Step 1: testes em `event_from_api`: `hangoutLink` vira meeting_url "Google Meet"; `conferenceData.entryPoints` com `entryPointType=video` de Zoom usado quando não há hangoutLink; `status=cancelled` → None; attendee `self=True, responseStatus=declined` → `declined=True`; `start.date` → all_day; `start.dateTime` com offset vira UTC aware; sem link estruturado cai no `find_meeting_url(location, description)`. `fetch` com service mockado pagina `nextPageToken`.
- [ ] Step 2: FAIL. Step 3: implementar (`events().list(singleEvents=True, orderBy="startTime", timeMin, timeMax, conferenceDataVersion` não necessário para leitura). Step 4: PASS. Step 5: commit `feat: fonte Google Calendar API`.

### Task 5: Agendador de lembretes e estado

**Files:** Create `src/agendapop/scheduler.py`; Test `tests/test_scheduler.py`

**Interfaces:**
- Produces: `Reminder` dataclass: `event: Event, offset_min: int` (0 = "começando agora").
- Produces: `class Scheduler(state_path: Path, offsets_min: list[int], notify_all_day: bool=False)`:
  `due(events: list[Event], now: datetime) -> list[Reminder]` (no máx. um por evento: o de menor offset vencido; não devolve se `now >= event.end`, se declined, se já mostrado aquele (key, offset) ou um menor, ou se adiado até depois de `now`);
  `mark_shown(r: Reminder) -> None` (persiste);
  `snooze(event: Event, minutes: int, now: datetime) -> None` (persiste);
  `prune(now) -> None` remove entradas de eventos terminados há >1 dia.
  Dia inteiro com `notify_all_day`: um lembrete às 09:00 local do dia.

- [ ] Step 1: testes: com offsets [10,1,0] e now=start−10min → offset 10; logo depois `mark_shown`, mesmo now → nada; now=start−1min → offset 1; salto de start−30 para start+2 (suspensão) → um único lembrete offset 0; now ≥ end → nada; evento declined → nada; novo `Scheduler` no mesmo arquivo não repete; evento remarcado (start diferente, mesmo uid) dispara de novo; snooze 5 min suprime até now+5 e então dispara mesmo já mostrado; dia inteiro ignorado por padrão.
- [ ] Step 2: FAIL. Step 3: implementar (estado JSON `{"shown": {key: menor_offset}, "snoozed": {key: iso}}`, escrita atômica via arquivo temporário + `os.replace`). Step 4: PASS. Step 5: commit `feat: agendador de lembretes resistente a suspensão`.

### Task 6: Fallback OpenAI

**Files:** Create `src/agendapop/ai.py`; Test `tests/test_ai.py`

**Interfaces:**
- Produces: `class LinkAI(api_key: str, model: str, cache_path: Path, client=None)`: `enrich(events: list[Event]) -> list[Event]` — para eventos sem `meeting_url` cujo location/description contém `http`, pergunta ao modelo (JSON `{"url": str|null}`), valida que a URL devolvida aparece literalmente no texto, guarda em cache por `uid+sha1(texto)`, timeout 10 s, qualquer exceção → evento inalterado.

- [ ] Step 1: testes com client falso: devolve URL presente no texto → aplicada; URL que não está no texto → ignorada; exceção → evento inalterado; segunda chamada usa cache (client não chamado); evento sem `http` nunca chama.
- [ ] Step 2: FAIL. Step 3: implementar (`openai` como extra `[ai]`, import tardio). Step 4: PASS. Step 5: commit `feat: extração de link via OpenAI opcional`.

### Task 7: Início automático (Linux)

**Files:** Create `src/agendapop/autostart.py`; Test `tests/test_autostart.py`

**Interfaces:**
- Produces: `install(exec_path: str, home: Path|None=None) -> None`, `uninstall(home=None) -> None`, `is_installed(home=None) -> bool`. Escreve `~/.config/systemd/user/agendapop.service` (`ExecStart={exec_path} run`, `Restart=on-failure`, `RestartSec=10`) e `~/.config/autostart/agendapop.desktop` com `Exec=sh -c "systemctl --user import-environment DISPLAY XAUTHORITY DBUS_SESSION_BUS_ADDRESS; systemctl --user restart agendapop.service"`; chama `systemctl --user daemon-reload` (ignora falha). Em plataforma ≠ linux levanta `NotImplementedError`.

- [ ] Step 1: testes com `home=tmp_path` e `subprocess.run` mockado: arquivos criados com conteúdo esperado; uninstall remove; is_installed reflete.
- [ ] Step 2–4: FAIL/implementar/PASS. Step 5: commit `feat: autostart via systemd de usuário e XDG autostart`.

### Task 8: Serviço de sincronização, UI e CLI

**Files:** Create `src/agendapop/sync.py`, `src/agendapop/ui/__init__.py`, `ui/popup.py`, `ui/tray.py`, `ui/settings.py`, `ui/themes/macglass.qss`, `ui/themes/light.qss`, `src/agendapop/app.py`, `src/agendapop/cli.py`; Test `tests/test_sync.py`

**Interfaces:**
- Produces: `class SyncService(config: Config, cache_path: Path, fetchers: dict|None=None)`: `sync(now) -> list[Event]` — busca na fonte configurada (janela now−1h..now+36h), aplica `LinkAI` se ligado, grava cache JSON; em exceção, loga e devolve o cache anterior; `cached() -> list[Event]`; `last_error: str|None`.
- `ui.popup.Popup(reminder: Reminder, theme: str, corner: str)` sinais `joined`, `snoozed`, `dismissed`; contagem regressiva atualizada a cada 1 s; empilhamento via `PopupManager.show(reminder)` (evita duplicar a mesma key).
- `ui.tray.Tray(app)`; `ui.settings.SettingsDialog(config)` abas Conta, Agendas, Avisos, Aparência, IA, Sistema; salvar grava config/segredos e aplica autostart.
- `app.run() -> int`: QApplication com `setQuitOnLastWindowClosed(False)`, instância única (`QLocalServer` nome `agendapop-<uid>`; segunda instância envia "settings" e sai), sync em `QThreadPool` a cada `sync_min` e quando o tick detectar salto >60 s (volta da suspensão), tick 15 s chamando `Scheduler.due`. Sem bandeja disponível: continua rodando.
- `cli.main()`: subcomandos `run` (padrão), `settings`, `sync` (imprime próximos eventos), `install-autostart`, `uninstall-autostart`.

- [ ] Step 1: testes `SyncService`: fetcher que levanta → devolve cache anterior e `last_error` preenchido; sucesso grava cache e recarrega em nova instância com datas aware.
- [ ] Step 2–4: FAIL/implementar/PASS.
- [ ] Step 5: smoke manual: `agendapop sync` lista eventos; evento de teste a +2 min mostra popup; "Entrar" abre navegador; "Adiar" volta em 5 min; config salva e reabre.
- [ ] Step 6: commit `feat: interface (popup, bandeja, configurações) e CLI`.

### Task 9: Documentação e publicação

**Files:** Create `README.md`, `README.en.md`, `LICENSE`, `.github/workflows/tests.yml`

- [ ] Step 1: README: o que é, captura, instalação (`uv tool install git+...` / `pipx`), criar credencial OAuth (Cloud Console → ativar Calendar API → tela de consentimento externa em modo teste, adicionar o próprio e-mail como testador → credencial "App para computador" → baixar JSON), alternativa URL iCal secreta, autostart, OpenAI opcional, solução de problemas (i3 sem bandeja, keyring).
- [ ] Step 2: CI rodando pytest em ubuntu (Python 3.10 e 3.12) com `QT_QPA_PLATFORM=offscreen`.
- [ ] Step 3: `pytest` local PASS; commit `docs: README, licença e CI`.
- [ ] Step 4: `gh repo create agendapop --public --source . --push` (branch `develop`; `main` criada a partir do primeiro commit só pelo usuário).
