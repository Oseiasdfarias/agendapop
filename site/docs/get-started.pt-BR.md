# Primeiros passos

<p class="kicker">Uns 5 minutos · Linux com X11 · Python 3.10+</p>

## 1. Instale

=== "pipx"

    ```bash
    pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

=== "uv"

    ```bash
    uv tool install "git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

=== "com a IA opcional"

    ```bash
    pipx install "agendapop[ai] @ git+https://github.com/Oseiasdfarias/agendapop.git"
    ```

Confira se funcionou:

```bash
agendapop --help
```

## 2. Conecte a agenda

Abra as configurações:

```bash
agendapop settings
```

Na aba **Conta**, escolha uma das duas fontes:

| | API da Google Agenda (OAuth) | URL iCal secreta |
|---|---|---|
| Configuração | ~5 min, uma vez: criar uma credencial OAuth gratuita | ~1 min: copiar e colar uma URL |
| Mudanças aparecem | na hora | depois de alguns minutos |
| Link da reunião | vem de um campo próprio (mais confiável) | achado no texto do evento |
| Escolher agendas | numa lista | uma URL por agenda |
| Indicado para | uso diário | experimentar |

- **OAuth:** siga [Conectar a Google Agenda](connect-google.md).
- **iCal:** na Google Agenda, vá em **Configurações → sua agenda → Integrar agenda** e copie o **Endereço secreto no formato iCal**. Cole na aba **Conta**, uma URL por linha, e clique em **Salvar**.

!!! warning "Trate a URL iCal como uma senha"
    Quem tiver essa URL consegue ler a agenda.

## 3. Confira se funcionou

Depois de clicar em **Salvar**, o agendapop sincroniza na hora e mostra uma confirmação no canto da tela:

<div class="grid" markdown>
![Conectado](assets/img/app/toast-ok.png)
![Falhou](assets/img/app/toast-err.png)
</div>

Em seguida, abra a aba **Próximos**: ela lista os próximos 7 dias e o link encontrado em cada evento. Também dá para conferir pelo terminal:

```bash
agendapop sync
```

Para ver um popup na hora, clique em **Mostrar aviso de teste** na aba **Aparência**.

## 4. Inicie junto com a sessão

```bash
agendapop install-autostart
```

Isso também existe como **Iniciar com o sistema**, na aba **Sistema**. O comando instala:

- um serviço systemd de usuário, que reinicia o app se ele cair;
- uma entrada de autostart XDG, que sobe o serviço no login.

Funciona em GNOME, KDE, XFCE e em sessões i3 ou sway que rodem `dex --autostart`. Para desfazer: `agendapop uninstall-autostart`.
