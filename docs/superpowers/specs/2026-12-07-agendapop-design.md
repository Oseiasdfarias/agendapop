# agendapop — design

## Intenção

Avisar dos compromissos da Google Agenda com um popup que não passa despercebido e,
quando o evento é online, oferecer um botão que abre a reunião na hora. Deve rodar
sozinho desde o boot, sem intervenção. Primeiro alvo: Linux (i3/X11 do autor). Depois,
Windows e macOS. Repositório público para quem quiser usar.

## Metas

- Popup sempre no topo, persistente até o usuário agir (Entrar / Adiar / Dispensar).
- Botão "Entrar" quando houver link de Meet, Zoom, Teams, Webex, Jitsi ou similar.
- Avisos em antecedências configuráveis (padrão: 10 min, 1 min, no início).
- Ícone na bandeja com os próximos eventos, sincronizar, pausar avisos, configurações, sair.
- Tela de configurações: conta/fonte, agendas vigiadas, antecedências, tema, som, OpenAI, autostart.
- Início automático no login e reinício se cair.
- Sobrevive a suspensão, troca de rede e ficar offline (usa o último cache).

## Não metas (agora)

- Instaladores para Windows e macOS (a arquitetura não pode impedir, mas não entregamos).
- Criar ou editar eventos.
- Responder convites (aceitar/recusar).

## Anti-metas

- Perder um aviso porque o PC suspendeu ou o timer atrasou.
- Avisar duas vezes o mesmo lembrete (inclusive após reiniciar o app).
- Guardar token ou chave da OpenAI em texto claro quando houver keyring.
- Depender da OpenAI para o funcionamento básico.

## Restrições

- Python 3.10+, PySide6 (Qt 6). Linux X11 com i3; não depender de GNOME/KDE.
- i3 roda `dex --autostart`; `graphical-session.target` não fica ativo nesta sessão.
- Credencial OAuth do Google é por usuário (cada um cria a sua no Google Cloud Console).

## Abordagens consideradas

| Abordagem | Troca | Escolha |
|---|---|---|
| Python + PySide6 | Popup, bandeja e config num só toolkit, portável; pacote pesado | **Escolhida** (decisão do assistente, aprovada pelo usuário) |
| Python + GTK4 | Nativo no Linux; ruim no Windows/macOS | Descartada |
| Tauri/Electron | Visual livre; complexo e pesado para app de bandeja | Descartada |

Notificação comum (`notify-send`) foi descartada como canal principal: some sozinha e
botões dependem do daemon. Fica só como opção extra.

## Como funciona

### Fontes de agenda (duas, escolhidas nas configurações)

1. **Google Calendar API (OAuth, recomendado).** `google-auth-oauthlib` com fluxo
   *installed app* (navegador local). Escopo `calendar.readonly`. O usuário aponta o
   `client_secret.json` na tela de configurações. Token salvo no keyring.
   Usa `events.list` com `singleEvents=true` numa janela de agora −1 h até +36 h,
   para cada agenda marcada. Link de reunião vem de `hangoutLink` e
   `conferenceData.entryPoints[type=video]`.
2. **URL iCal secreta.** Baixa o `.ics` e expande recorrências (`icalendar` +
   `recurring-ical-events`). Link vem de `X-GOOGLE-CONFERENCE`, `URL`, `LOCATION`,
   `DESCRIPTION`. Uma ou mais URLs.

Ambas produzem o mesmo modelo `Event(uid, calendar, title, start, end, all_day,
meeting_url, location, description, html_link)`.

### Extração de link

Ordem: campo estruturado da fonte → regex sobre location/description/URL para
Meet, Zoom, Teams, Webex, Jitsi, Whereby, GoTo, Discord, Slack huddle → (opcional) OpenAI.
OpenAI só é chamada se ligada, se nenhuma regex achou e se o texto contém algum `http`;
resultado guardado em cache por `uid+hash(texto)` para não chamar de novo.
Modelo configurável (padrão `gpt-4o-mini`), timeout curto, erros ignorados.

### Agendamento de avisos (robusto a suspensão)

- Sincronização a cada N minutos (padrão 5), no início, ao voltar da suspensão
  e ao recuperar a rede (falha → mantém cache e tenta de novo com backoff).
- Um *tick* de 15 s compara o relógio de parede com os lembretes pendentes
  (não usamos timers longos, que atrasam ou se perdem na suspensão).
- Lembrete = (uid, start, offset). Dispara se `agora >= start - offset` e o evento
  ainda não terminou. Ao acordar de uma suspensão, lembretes vencidos do mesmo evento
  colapsam num único popup.
- Lembretes já mostrados ficam num estado persistido (JSON em `~/.local/state/agendapop/`)
  com limpeza de entradas antigas; reiniciar o app não repete aviso.
- Eventos de dia inteiro: ignorados por padrão (opção para avisar às 9h).
- Eventos recusados pelo usuário (`responseStatus=declined`): ignorados.
- Se o horário do evento mudar, o lembrete é recriado (chave inclui o `start`).

### Popup

Janela Qt sem borda, `WindowStaysOnTopHint`, no canto configurável do monitor
principal. Empilha se houver vários. Mostra título, horário, contagem regressiva ao vivo,
agenda, plataforma da reunião. Botões: **Entrar** (abre no navegador padrão e fecha),
**Adiar** (5 min, configurável), **×** (dispensa). Esc dispensa. Som opcional (QSoundEffect
ou `paplay`). Tema padrão "macglass": fundo preto, cantos retos, compacto, fonte mono;
tema "claro" alternativo. Tema por QSS em arquivo, fácil de trocar.

### Bandeja

`QSystemTrayIcon`: lista dos próximos eventos de hoje (clique abre a reunião ou o
evento no Google Agenda), "Sincronizar agora", "Pausar avisos 1 h / até amanhã",
"Configurações", "Sair". Se não houver bandeja (i3 sem tray), o app funciona igual e a
config abre com `agendapop --settings`.

### Configurações

Janela com abas: **Conta** (fonte OAuth/iCal, botão conectar, status), **Agendas**
(checkboxes das agendas da conta), **Avisos** (antecedências, adiar, dia inteiro, som,
canto da tela), **Aparência** (tema), **IA** (OpenAI on/off, chave, modelo),
**Sistema** (iniciar com o sistema). Config em `~/.config/agendapop/config.toml`.
Segredos (token OAuth, chave OpenAI) no keyring (`keyring`), com fallback para
arquivo `0600` se não houver keyring.

### Início automático (Linux)

- `~/.config/systemd/user/agendapop.service` (`Restart=on-failure`).
- `~/.config/autostart/agendapop.desktop` que importa `DISPLAY`, `XAUTHORITY`,
  `DBUS_SESSION_BUS_ADDRESS` para o systemd de usuário e dá `start` no serviço
  (necessário porque `graphical-session.target` não ativa no i3).
- Instância única (QLocalServer): segunda execução só abre as configurações.
- `agendapop install-autostart` / `uninstall-autostart`, também pelo checkbox na config.

### Distribuição

Pacote Python (`pyproject.toml`), instalável com `pipx install .` ou `uv tool install`.
Comando `agendapop`. README em português e inglês com passo a passo da credencial OAuth
e da URL iCal. Licença MIT. Repositório público no GitHub.

### Testes

pytest para: extração de links, parser iCal (recorrência, fuso), agendador
(disparo, suspensão, sem duplicar, mudança de horário), persistência do estado,
config. UI testada à mão (pytest-qt só para smoke opcional).

## Deixado ao implementador

Nomes internos de módulos, layout exato das abas, ícone do app, ordem dos commits.
