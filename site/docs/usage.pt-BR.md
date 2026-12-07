# Como usar

## O popup

![Popups empilhados](assets/img/stacked.png){ width="430" align=right }

Nos horários que você escolher (por padrão, 10 minutos antes, 1 minuto antes e no início), um popup aparece num canto da tela principal:

- **Contagem regressiva** no topo, atualizada a cada segundo. A barra fica **amarela** a partir de 1 minuto antes do início.
- **Título**, horário, plataforma e agenda.
- **Entrar** abre o link da reunião ou do webinar e silencia os avisos restantes do evento.
- **Abrir evento** substitui o *Entrar* quando o evento não tem link: abre o evento na Google Agenda.
- **Adiar 5 min** mostra o aviso de novo 5 minutos depois. A duração pode ser configurada.
- **OK** ou **×** fecha o popup. O próximo aviso do evento ainda vem.

O popup aparece em **todas as áreas de trabalho** e nunca pega o foco do teclado, então não atrapalha o que você está digitando. Vários eventos se empilham, um popup por evento, e o popup de um evento que já terminou fecha sozinho.

## Links reconhecidos

O agendapop acha o link nos dados de conferência da API ou no local e na descrição do evento, mesmo em HTML.

| Reuniões | Webinars e eventos online |
|---|---|
| Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo Meeting, Discord, Slack | ON24, Gather, YouTube Live, LinkedIn Live, StreamYard, Livestorm, Zoom Events, GoTo Webinar, Twitch, Vimeo, BigMarker, Airmeet, Crowdcast, Hopin |

!!! tip "Evento sem link?"
    Convites de webinar costumam trazer o link só no e-mail de inscrição. Cole o link na descrição do evento, e o agendapop mostra **Entrar** na próxima sincronização. Plataformas desconhecidas podem ser achadas pela [IA opcional](#configuracoes).

## Configurações

Abra com `agendapop settings` ou com **Configurações…** no menu da bandeja.

=== "Próximos"

    ![Aba Próximos](assets/img/app/tab-proximos.png)

    Os próximos 7 dias das agendas marcadas, cada um com o link encontrado. Um duplo clique abre o link da linha. **Sincronizar agora** busca a agenda de novo.

=== "Conta"

    ![Aba Conta](assets/img/app/tab-conta.png)

    Escolha a fonte (Google OAuth ou URL iCal) e conecte ou desconecte a conta. Veja [Conectar a Google Agenda](connect-google.md).

=== "Agendas"

    ![Aba Agendas](assets/img/app/tab-agendas.png)

    Marque quais agendas geram avisos (modo OAuth).

=== "Avisos"

    ![Aba Avisos](assets/img/app/tab-avisos.png)

    | Campo | Significado | Padrão |
    |---|---|---|
    | Avisar (minutos antes) | Minutos antes do início, separados por vírgula; `0` = no início | `10, 1, 0` |
    | Adiar por | Duração do adiamento | 5 min |
    | Sincronizar a cada | De quanto em quanto tempo buscar a agenda | 5 min |
    | Posição | Canto da tela | superior direito |
    | Tocar som | Som a cada popup | ligado |
    | Avisar eventos de dia inteiro | Eventos de dia inteiro, às 9h | desligado |

=== "Aparência"

    ![Aba Aparência](assets/img/app/tab-aparencia.png)

    Tema **MacGlass** (escuro, fonte pixel) ou **Claro**. **Mostrar aviso de teste** exibe um popup de exemplo na hora.

=== "IA"

    ![Aba IA](assets/img/app/tab-ia.png)

    Opcional. A OpenAI só é consultada sobre um evento quando:

    - as regras não acharam nenhum link de reunião;
    - o texto do evento tem alguma URL.

    A resposta só é aceita se aquela URL estiver escrita no evento, e cada evento é consultado uma única vez (o resultado fica em cache). Requer o extra `ai` e a sua chave, que fica no chaveiro. Com o `gpt-4o-mini`, o custo é de centavos por mês.

=== "Sistema"

    **Iniciar com o sistema**: liga ou desliga o início automático. A aba também mostra onde ficam a configuração, o estado e o log.

## Pausar avisos

No menu da bandeja, **Pausar avisos** pausa por 1 hora, por 3 horas ou até amanhã, e **Retomar agora** volta a avisar. Avisos que vencem durante a pausa não são mostrados depois.

## Linha de comando

| Comando | O que faz |
|---|---|
| `agendapop` | Roda o app. Se já estiver rodando, pede uma nova sincronização |
| `agendapop settings` | Abre as configurações (inicia o app se precisar) |
| `agendapop sync` | Sincroniza e lista os próximos eventos |
| `agendapop install-autostart` | Inicia junto com cada sessão |
| `agendapop uninstall-autostart` | Deixa de iniciar com a sessão |
| `agendapop --debug …` | Log detalhado |

## Arquivos

| Caminho | Conteúdo |
|---|---|
| `~/.config/agendapop/config.toml` | Configurações |
| `~/.config/agendapop/client_secret.json` | A sua credencial OAuth (local sugerido) |
| `~/.local/state/agendapop/state.json` | Avisos já mostrados e adiados |
| `~/.local/state/agendapop/agendapop.log` | Log |
| `~/.cache/agendapop/events.json` | Última sincronização bem-sucedida (usada offline) |
