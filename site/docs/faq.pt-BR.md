# Perguntas e problemas

## Primeiras verificações

```bash
agendapop sync                                  # o que ele consegue ler agora
tail -n 30 ~/.local/state/agendapop/agendapop.log
systemctl --user status agendapop               # o serviço está rodando?
```

## Avisos

??? question "Nenhum aviso aparece."
    1. Rode `agendapop sync`. Se o seu evento não estiver na lista, confira se a agenda dele está marcada em **Agendas**.
    2. Confira os horários em **Avisos**: eles precisam incluir o momento em que você esperava o aviso.
    3. Os avisos podem estar pausados pela bandeja (**Pausar avisos**).
    4. Eventos recusados e cancelados são ignorados, e os de dia inteiro também, por padrão.

??? question "O evento está na agenda, mas não aparece em *Próximos*."
    A aba *Próximos* mostra os próximos **7 dias**. Eventos mais distantes aparecem conforme se aproximam. Confira também se a agenda do evento está marcada.

??? question "O popup mostra *Abrir evento* em vez de *Entrar*."
    O evento não tem um link que o agendapop reconheça. Cole o link da reunião ou do webinar na descrição do evento. Se a plataforma for incomum, ligue a IA opcional na aba **IA**.

??? question "O computador estava suspenso na hora do aviso."
    Ao acordar, o agendapop sincroniza de novo e mostra **um** popup para cada evento que ainda está acontecendo, e não um para cada aviso perdido. Eventos que já terminaram são ignorados.

??? question "Por que o Esc não fecha o popup?"
    No X11, o popup fica fora do gerenciador de janelas para aparecer em todas as áreas de trabalho sem roubar o teclado. Por outro lado, ele não recebe teclas. Use os botões.

## Conexão

??? question "Erro 403: access_denied ao conectar."
    O app no Google Cloud está em **Teste** e o seu e-mail não está entre os testadores. [Publique o app](connect-google.md#4-publique-o-app-importante) ou adicione-se como testador e clique em **Conectar** de novo.

??? question "*Conta não conectada* depois de alguns dias."
    No modo Teste, o Google expira o token a cada 7 dias. Publique o app e conecte de novo.

??? question "Cliquei em *Salvar* e nada aconteceu."
    Ao salvar, aparece uma confirmação no canto da tela: verde quando a sincronização funcionou, vermelha com o motivo quando falhou. Se a conta Google ainda não estiver conectada, a janela fica aberta e pede para conectar primeiro.

## Desktop

??? question "Não aparece ícone na bandeja."
    A sua barra não tem bandeja do sistema, o que é comum em i3 com eww ou com polybar sem o módulo `tray`. O resto funciona igual. Abra as configurações com `agendapop settings` ou crie um atalho no i3:

    ```
    bindsym $mod+Shift+c exec --no-startup-id agendapop settings
    ```

??? question "Funciona no Wayland?"
    Ainda não: o popup depende do X11 para ficar acima de todas as janelas. O suporte a Wayland (layer-shell) está nos planos. No GNOME ou no KDE com Wayland, dá para tentar rodar pelo XWayland com `QT_QPA_PLATFORM=xcb agendapop` (não testado).

??? question "Windows ou macOS?"
    Estão nos próximos passos. A interface é Qt, então já roda nesses sistemas, mas falta o início automático e os testes neles.

## Privacidade

??? question "Minha agenda é enviada para algum lugar?"
    Não. Os eventos são lidos do Google com permissão só de leitura e ficam no seu computador. Se você ligar a IA opcional, só o local e a descrição de eventos **sem** link reconhecido vão para a OpenAI, uma única vez por evento.

??? question "Como removo tudo?"
    ```bash
    agendapop uninstall-autostart
    pipx uninstall agendapop        # ou: uv tool uninstall agendapop
    rm -rf ~/.config/agendapop ~/.local/state/agendapop ~/.cache/agendapop
    ```
    Depois, revogue o acesso em <https://myaccount.google.com/permissions>.
