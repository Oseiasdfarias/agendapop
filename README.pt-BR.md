<p align="center">
<img src="https://img.shields.io/badge/python-3776AB.svg?style=for-the-badge&logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Qt_6_·_PySide6-41CD52.svg?style=for-the-badge&logo=qt&logoColor=white">
<img src="https://img.shields.io/badge/Google_Calendar_API-4285F4.svg?style=for-the-badge&logo=googlecalendar&logoColor=white">
<img src="https://img.shields.io/badge/iCalendar-5A6B7C.svg?style=for-the-badge">
<img src="https://img.shields.io/badge/Linux-FCC624.svg?style=for-the-badge&logo=linux&logoColor=black">
<img src="https://img.shields.io/badge/systemd-30D475.svg?style=for-the-badge">
<img src="https://img.shields.io/badge/OpenAI_(opcional)-412991.svg?style=for-the-badge">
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
  <b>Avisos da Google Agenda que não passam despercebidos: um popup que fica na tela até você agir, com botão <i>Entrar</i> para reuniões online.</b>
</p>

<p align="center">
<a href="https://github.com/Oseiasdfarias/agendapop/actions/workflows/tests.yml"><img src="https://github.com/Oseiasdfarias/agendapop/actions/workflows/tests.yml/badge.svg?branch=develop"></a>
<img src="https://img.shields.io/badge/python-3.10_|_3.11_|_3.12-3776AB.svg?style=flat-square">
<img src="https://img.shields.io/badge/plataforma-Linux_(X11)-FCC624.svg?style=flat-square">
<img src="https://img.shields.io/badge/status-alfa-E3A008.svg?style=flat-square">
<img src="https://img.shields.io/badge/acesso_à_agenda-somente_leitura-2EA44F.svg?style=flat-square">
<a href="LICENSE"><img src="https://img.shields.io/badge/licença-MIT-8ec07c.svg?style=flat-square"></a>
</p>

<p align="center">
  <a href="#por-quê">Por quê</a>
  • <a href="#recursos">Recursos</a>
  • <a href="#como-funciona">Como funciona</a>
  • <a href="#instalação">Instalação</a>
  • <a href="#conectar-a-agenda">Conectar a agenda</a>
  • <a href="#perguntas-frequentes">Perguntas</a>
  • <a href="#próximos-passos">Próximos passos</a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Português</b> · 📖 <a href="https://oseiasdfarias.github.io/agendapop/pt-BR/"><b>Documentação</b></a></p>

> **Status:** alfa, em uso diário pelo autor no Linux (i3/X11). Windows e macOS estão nos planos: a interface é Qt, então o código já roda lá, mas falta o início automático e os testes nesses sistemas.

<p align="center">
  <img src="docs/img/demo.gif" alt="Popup em contagem regressiva para a reunião: 10 min, 5 min, 1 min, e fica amarelo quando começa" width="430">
</p>
<p align="center"><sub>A contagem regressiva é ao vivo e o popup fica amarelo quando a reunião começa. Ele só sai quando você clica em <b>Entrar</b>, <b>Adiar</b> ou <b>OK</b>.</sub></p>

## Por quê

As notificações da própria Google Agenda passam fácil:

- somem em poucos segundos;
- dependem de uma aba do navegador que pode estar fechada;
- deixam o link da reunião a dois cliques de distância.

O **agendapop** é um app pequeno de desktop que resolve isso:

- **não deixa reunião passar**: o popup fica sempre visível, em qualquer área de trabalho, até você agir;
- **entra com um clique**: Meet, Zoom, Teams, Webex, Jitsi e outros são reconhecidos e abertos direto;
- **aguenta a vida real**: suspensão, queda do Wi-Fi, reinício do PC ou do app nunca fazem perder nem repetir um aviso.

## Recursos

<table>
  <tr>
    <td width="50%"><img src="docs/img/stacked.png" alt="Três popups empilhados: Google Meet, Zoom e Microsoft Teams"></td>
    <td width="50%"><img src="docs/img/settings-conta.png" alt="Configurações, aba Conta"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Avisos empilhados</b>: um por evento, no canto que você escolher</sub></td>
    <td align="center"><sub><b>Tela de configurações</b>: conta, agendas, avisos, tema, IA, início automático</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/img/settings-avisos.png" alt="Configurações, aba Avisos"></td>
    <td width="50%"><img src="docs/img/light.png" alt="Popup no tema claro"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>No seu tempo</b>: quantos minutos antes quiser (padrão 10, 1 e no início)</sub></td>
    <td align="center"><sub><b>Dois temas</b>: <i>macglass</i> escuro em pixel (padrão) e claro</sub></td>
  </tr>
</table>

| | |
|---|---|
| **Popup persistente** | Sem borda, sempre no topo, visível em todas as áreas de trabalho. Contagem ao vivo. Botões Entrar, Adiar *N* min e OK. |
| **Links de reunião e webinar** | Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo, Discord, Slack e as plataformas de eventos online: ON24, Gather, YouTube Live, LinkedIn Live, StreamYard, Livestorm, Zoom Events, GoTo Webinar, Twitch, Vimeo, BigMarker, Airmeet, Crowdcast e Hopin. O link vem dos dados de conferência da API ou é achado no local ou na descrição do evento, mesmo em HTML. |
| **Duas fontes de agenda** | API da Google Agenda via OAuth (somente leitura, em tempo real) ou URL iCal secreta (sem configuração). Trata recorrências, exceções e fusos horários. |
| **Agendamento robusto** | A cada 15 s, o app compara o relógio com os avisos que ainda faltam mostrar, então a suspensão nunca faz perder um aviso. Avisos vencidos do mesmo evento viram um só. O que já foi mostrado fica salvo e não se repete depois de reiniciar. |
| **Offline** | A última sincronização fica em cache no disco. Se uma sincronização falha, o app tenta de novo em 1 minuto. |
| **Filtros sensatos** | Eventos recusados e cancelados são ignorados. Os de dia inteiro são opcionais e, se ativados, avisam às 9h. Depois que você entra na reunião, os avisos restantes dela não aparecem. |
| **Menu na bandeja** | Próximos eventos (clique para entrar), sincronizar agora, pausar por 1 h, 3 h ou até amanhã, configurações e sair. A bandeja é opcional: o app funciona sem ela. |
| **Inicia com a sessão** | Um serviço systemd de usuário com `Restart=on-failure`, iniciado por uma entrada de autostart XDG. Funciona em GNOME, KDE, XFCE e em i3 ou sway que rodem `dex`. |
| **IA opcional** | A OpenAI procura o link só quando as regras não acharam nenhum. A resposta só é aceita se a URL estiver escrita no próprio evento, e cada evento é consultado uma única vez (o resultado fica em cache). |
| **Segredos protegidos** | O token OAuth e a chave da API ficam no chaveiro do sistema, ou num arquivo com permissão `0600` se não houver chaveiro. |

## Como funciona

```mermaid
flowchart LR
    subgraph fontes [Fonte da agenda]
        A[API Google Agenda<br/>OAuth, somente leitura]
        B[URL iCal secreta]
    end
    A --> S[SyncService<br/>a cada 5 min, ao acordar,<br/>nova tentativa após falha]
    B --> S
    S --> L[Detector de links<br/>regex por plataforma]
    L -. nenhum link .-> AI[OpenAI<br/>opcional, com cache]
    S <--> C[(Cache de eventos<br/>~/.cache)]
    S --> T{{Tick a cada 15 s}}
    T --> R[Agendador<br/>relógio vs. avisos]
    R <--> ST[(Mostrados e adiados<br/>~/.local/state)]
    R --> P[Popup<br/>Entrar · Adiar · OK]
    P -->|Entrar| BR[Navegador / app da reunião]
```

| Módulo | O que faz |
| --- | --- |
| `sources/google.py` | Cliente da API: login OAuth de app de desktop, `events.list` com `singleEvents`, dados de conferência, resposta ao convite |
| `sources/ical.py` | Baixa e expande `.ics` (`RRULE`, `EXDATE`, `RECURRENCE-ID`, `STATUS:CANCELLED`) e aceita `webcal://` |
| `links.py` | Acha e identifica links de reunião em texto e HTML |
| `scheduler.py` | Decide o que mostrar, sem se perder com suspensão ou reinício; estado em JSON com escrita atômica |
| `sync.py` | Busca, enriquecimento opcional por IA, cache em disco, registro de erros |
| `ui/` | Popup, bandeja e configurações (PySide6), temas em QSS |
| `autostart.py` | Serviço systemd de usuário e entrada de autostart XDG |

O núcleo (tudo fora de `ui/`) não depende de Qt e é coberto por testes.

## Instalação

Requer **Python 3.10+** no Linux com X11.

```bash
pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
# ou: uv tool install "git+https://github.com/Oseiasdfarias/agendapop.git"
# com a IA opcional:
#     pipx install "agendapop[ai] @ git+https://github.com/Oseiasdfarias/agendapop.git"

agendapop settings            # conecte a agenda
agendapop install-autostart   # inicia junto com a sessão daqui em diante
```

| Comando | O que faz |
| --- | --- |
| `agendapop` | Roda o app. Se já estiver rodando, pede uma nova sincronização |
| `agendapop settings` | Abre as configurações (inicia o app se precisar) |
| `agendapop sync` | Sincroniza e lista os próximos eventos no terminal |
| `agendapop install-autostart` / `uninstall-autostart` | Liga ou desliga o início automático |
| `agendapop --debug …` | Log detalhado |

Arquivos:

- configuração: `~/.config/agendapop/config.toml`;
- estado e log: `~/.local/state/agendapop/`;
- cache: `~/.cache/agendapop/`.

## Conectar a agenda

### Opção A: API da Google Agenda (recomendado)

As mudanças aparecem na hora e o link da reunião vem num campo próprio. O Google exige que cada pessoa crie a própria credencial OAuth. É gratuito e leva uns 5 minutos:

1. Crie um projeto em <https://console.cloud.google.com/>.
2. **APIs e serviços → Biblioteca**: ative a **Google Calendar API**.
3. **APIs e serviços → Tela de consentimento OAuth**: escolha **Externo**, preencha o nome do app e o seu e-mail e adicione o seu próprio e-mail em **Usuários de teste**.
4. **APIs e serviços → Credenciais → Criar credenciais → ID do cliente OAuth**: tipo **App para computador**. Baixe o JSON.
5. No agendapop:
   - **Conta → Escolher…**: aponte o JSON;
   - **Conectar conta Google**: autorize no navegador;
   - **Agendas → Carregar agendas da conta**: marque as agendas que devem gerar avisos.

> [!NOTE]
> Enquanto a tela de consentimento estiver em **Teste**, o Google expira o token a cada 7 dias. Para não precisar reconectar, mude para **Em produção**. Um app pessoal não precisa de verificação; o Google só mostra um aviso de "app não verificado" na hora de autorizar.

### Opção B: URL iCal secreta (sem configuração)

1. Na Google Agenda, abra **Configurações** e escolha a sua agenda.
2. Em **Integrar agenda**, copie o **Endereço secreto no formato iCal**.
3. Cole na aba **Conta** do agendapop, uma URL por linha.

As mudanças podem levar alguns minutos para chegar.

> [!WARNING]
> Quem tiver a URL iCal secreta consegue ler a agenda. Trate essa URL como uma senha.

## Perguntas frequentes

<details>
<summary><b>Não aparece ícone na bandeja.</b></summary>

A sua barra não tem bandeja do sistema, o que é comum em i3 com eww ou com polybar sem `tray`. O resto funciona igual. Abra as configurações com `agendapop settings` ou crie um atalho no i3:

```
bindsym $mod+Shift+c exec --no-startup-id agendapop settings
```
</details>

<details>
<summary><b>Por que o Esc não fecha o popup?</b></summary>

No X11, o popup fica fora do gerenciador de janelas, como as notificações do `dunst`. Assim ele aparece em qualquer área de trabalho e nunca rouba o foco enquanto você digita. Por outro lado, ele não recebe teclado. Use os botões.
</details>

<details>
<summary><b>O PC estava suspenso na hora do aviso. E aí?</b></summary>

Ao acordar, o agendapop sincroniza de novo e mostra **um** popup para cada evento que ainda está acontecendo, e não um para cada aviso perdido. Eventos que já terminaram são ignorados.
</details>

<details>
<summary><b>Minha agenda é enviada para algum lugar?</b></summary>

Não. Os eventos são lidos do Google e ficam no seu computador. Se você ligar a IA opcional, só o local e a descrição de eventos **sem** link reconhecido vão para a OpenAI, uma única vez por evento.
</details>

<details>
<summary><b>Nenhum aviso aparece.</b></summary>

Rode `agendapop sync` para ver quais eventos ele consegue ler e confira o log em `~/.local/state/agendapop/agendapop.log`.
</details>

## Próximos passos

- [x] Linux: popup, bandeja, configurações, início automático, fontes OAuth e iCal
- [x] Busca de links opcional com OpenAI
- [ ] Windows: início pelo Agendador de Tarefas, instalador
- [ ] macOS: LaunchAgent, app na barra de menus
- [ ] Wayland (popup via layer-shell)
- [ ] Pacotes: PyPI, AUR, Flatpak
- [ ] Interface em inglês

## Desenvolvimento

```bash
git clone https://github.com/Oseiasdfarias/agendapop.git && cd agendapop
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest
```

A especificação do design e o plano de implementação estão em [`docs/superpowers/`](docs/superpowers/). Issues e pull requests são bem-vindos; use a branch `develop` como base.

## Licença

[MIT](LICENSE)
