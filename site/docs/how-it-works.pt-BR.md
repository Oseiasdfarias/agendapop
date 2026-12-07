# Como funciona

<p class="kicker">Arquitetura e as decisões que deixam os avisos confiáveis</p>

```mermaid
flowchart LR
    subgraph fontes [Fonte da agenda]
        A[API Google Agenda<br/>OAuth, somente leitura]
        B[URL iCal secreta]
    end
    A --> S[SyncService<br/>a cada 5 min, ao acordar,<br/>nova tentativa em 1 min após falha]
    B --> S
    S --> L[Detector de links<br/>23 plataformas]
    L -. nenhum link .-> AI[OpenAI<br/>opcional, com cache]
    S <--> C[(Cache de eventos<br/>~/.cache)]
    S --> T{{Tick a cada 15 s}}
    T --> R[Agendador<br/>relógio vs. avisos]
    R <--> ST[(Mostrados e adiados<br/>~/.local/state)]
    R --> P[Popup<br/>Entrar · Adiar · OK]
    P -->|Entrar| BR[Navegador / app da reunião]
```

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `sources/google.py` | API da agenda: login OAuth de app de desktop, `events.list` com `singleEvents`, dados de conferência, a sua resposta ao convite |
| `sources/ical.py` | Baixa e expande `.ics`: `RRULE`, `EXDATE`, `RECURRENCE-ID`, `STATUS:CANCELLED`, `webcal://` |
| `links.py` | Acha e identifica links de reunião e webinar em texto e HTML |
| `scheduler.py` | Decide qual aviso mostrar, e quando |
| `sync.py` | Busca, enriquecimento opcional por IA, cache em disco, registro de erros |
| `ai.py` | Busca opcional de links pela OpenAI, com validação e cache |
| `ui/` | Popup, aviso de confirmação, bandeja e configurações (PySide6), temas em QSS |
| `autostart.py` | Serviço systemd de usuário e entrada de autostart XDG |

O núcleo (tudo fora de `ui/`) não depende de Qt e é coberto por testes.

## Decisões

### Um tick, não timers longos

Timers marcados para "daqui a 10 minutos" atrasam ou se perdem quando o computador suspende. Em vez disso, a cada 15 segundos o app compara o **relógio** com os avisos que ainda faltam mostrar. Uma suspensão só atrasa o próximo tick. Se um tick chega mais de 60 segundos depois do anterior, o app sabe que acabou de acordar e sincroniza de novo.

### Um popup por evento, sem repetir

Um aviso é um par *(evento, minutos antes)*. Quando vários avisos do mesmo evento vencem com o computador dormindo, só o mais próximo aparece. Tudo o que foi mostrado ou adiado fica salvo em `state.json`, com escrita atômica, então reiniciar o app não repete nada. A chave inclui o horário de início, então um evento remarcado volta a ter avisos no novo horário. Eventos que terminaram há mais de um dia são apagados do estado.

### Eventos em andamento e eventos sem duração

Se você liga o computador com um evento ainda acontecendo, recebe um popup dele, porque talvez ainda valha entrar. Eventos sem duração são tratados como se durassem 5 minutos, para que o aviso de "começando agora" ainda apareça.

### Entrar silencia o evento

Clicar em **Entrar** marca o evento como resolvido, e nenhum aviso aparece depois que você já entrou.

### Funciona offline

Cada sincronização bem-sucedida fica em cache no disco, e os avisos sempre saem desse cache. Se a rede falha, o app mantém a última lista e tenta de novo em 1 minuto. Toda chamada de rede tem limite de 30 segundos, então uma conexão travada não congela a sincronização.

### Links: regras primeiro, IA só como reserva

1. Campo estruturado: `hangoutLink` e os pontos de entrada de vídeo do `conferenceData` na API, e `X-GOOGLE-CONFERENCE` e `URL` no iCal.
2. Regras para 23 plataformas, aplicadas ao local e à descrição, com o HTML decodificado e a pontuação final removida.
3. OpenAI opcional, só para eventos que têm uma URL mas nenhuma plataforma conhecida. A resposta é **descartada se a URL não estiver escrita no próprio evento**, então o modelo não consegue inventar um link. O resultado fica em cache por evento e por texto.

### Popup fora do gerenciador de janelas

No X11, o popup é uma janela *override-redirect*, como as notificações do `dunst`. Ele aparece em todas as áreas de trabalho, inclusive em gerenciadores de janela em mosaico como o i3, e nunca pega o foco do teclado. A desvantagem é que ele não recebe teclado, então se fecha com cliques.

### Iniciar com a sessão

Nem toda sessão ativa o `graphical-session.target` (o i3 é um exemplo), então um serviço systemd simples nunca iniciaria. Por isso são duas peças:

- uma entrada de autostart XDG, que funciona em todo lugar, importa o `DISPLAY` para o systemd do usuário e inicia o serviço;
- o serviço, que reinicia o app se ele cair (`Restart=on-failure`).

Um socket local garante uma única instância. Abrir o app de novo só pede à instância que já está rodando para sincronizar ou abrir as configurações.

### Segredos

O token OAuth e a chave da OpenAI vão para o chaveiro do sistema. Se não houver chaveiro, vão para um arquivo com permissão `0600`. O acesso à agenda usa só o escopo de leitura `calendar.readonly`.

## Próximos passos

- [x] Linux: popup, bandeja, configurações, início automático, OAuth e iCal
- [x] Plataformas de webinar, aba *Próximos*, confirmação ao salvar
- [ ] Windows: início pelo Agendador de Tarefas, instalador
- [ ] macOS: LaunchAgent, barra de menus
- [ ] Wayland (popup via layer-shell)
- [ ] Pacotes PyPI, AUR e Flatpak
- [ ] Interface em inglês
