# agendapop

Avisos da **Google Agenda** que não passam despercebidos. Um popup fica na tela até você agir.
Se o evento for online (Meet, Zoom, Teams, Webex, Jitsi…), o popup traz o botão **Entrar**.
O programa inicia sozinho quando você liga o computador.

[English](README.en.md)

![popup](docs/img/popup-macglass.png)

| Tema claro | Configurações |
|---|---|
| ![popup claro](docs/img/popup-light.png) | ![configurações](docs/img/settings.png) |

## O que ele faz

- Avisa nos minutos que você escolher (padrão: 10 min antes, 1 min antes e no início).
- O popup fica sempre visível e aparece em qualquer área de trabalho. Ele traz:
  - **Entrar**, que abre a reunião;
  - **Adiar**, que avisa de novo em 5 minutos;
  - **OK**, que fecha o aviso.
- Reconhece links de Google Meet, Zoom, Microsoft Teams, Webex, Jitsi, Whereby, GoTo, Discord e Slack.
  Opcionalmente, usa a OpenAI para achar links que as regras não encontram.
- Lida bem com suspensão, queda de rede e reinício:
  - avisos vencidos durante a suspensão viram um só;
  - sem internet, ele usa o último cache;
  - nunca repete um aviso já mostrado.
- Ignora eventos recusados e cancelados. Eventos de dia inteiro são opcionais.
- Tem uma tela de configurações e um ícone na bandeja com os próximos eventos, se a sua barra tiver bandeja.

> Por enquanto só funciona no **Linux** (X11). Windows e macOS estão nos planos: o código usa Qt,
> que também roda nesses sistemas, mas o início automático e os testes de lá ainda faltam.

## Instalação

Requer Python 3.10 ou mais novo.

```bash
pipx install "git+https://github.com/Oseiasdfarias/agendapop.git"
# ou: uv tool install "git+https://github.com/Oseiasdfarias/agendapop.git"
# com a OpenAI opcional:  pipx install "agendapop[ai] @ git+https://github.com/Oseiasdfarias/agendapop.git"

agendapop settings           # abre as configurações
agendapop install-autostart  # inicia junto com a sessão
```

## Conectar a agenda

Há dois modos. Escolha um na aba **Conta**.

### A) Google Agenda via OAuth (recomendado)

Neste modo, as mudanças aparecem na hora e o link do Meet vem num campo próprio da API.
O Google exige que cada pessoa crie a própria credencial. É gratuito e leva uns 5 minutos:

1. Acesse <https://console.cloud.google.com/> e crie um projeto (qualquer nome).
2. Em **APIs e serviços → Biblioteca**, ative a **Google Calendar API**.
3. Em **APIs e serviços → Tela de consentimento OAuth**, escolha **Externo**,
   preencha o nome do app e o seu e-mail e, em **Usuários de teste**, adicione o seu próprio e-mail.
4. Em **APIs e serviços → Credenciais → Criar credenciais → ID do cliente OAuth**, escolha o tipo
   **App para computador** e baixe o JSON.
5. No agendapop, faça o seguinte:
   - em **Conta → Escolher…**, aponte o JSON baixado;
   - clique em **Conectar conta Google** e autorize no navegador;
   - em **Agendas → Carregar agendas da conta**, marque as agendas que devem gerar avisos.

O acesso é **somente leitura** (`calendar.readonly`). O token fica no chaveiro do sistema (keyring).

> No modo "Teste", o Google pode pedir para reconectar a cada 7 dias. Para não precisar,
> publique o app na tela de consentimento como "Em produção". Um app pessoal não precisa de verificação,
> só mostra um aviso de "app não verificado" na hora de autorizar.

### B) URL iCal secreta (mais simples)

1. Na Google Agenda, abra **Configurações** e escolha a agenda.
2. Em **Integrar agenda**, copie o **Endereço secreto no formato iCal**.
3. Cole na aba **Conta** do agendapop, uma URL por linha.

Não precisa de credencial, mas as mudanças podem levar alguns minutos para chegar.
Trate essa URL como uma senha.

## Início automático (Linux)

`agendapop install-autostart` (ou a opção na aba **Sistema**) cria dois arquivos:

- `~/.config/systemd/user/agendapop.service`, um serviço que reinicia o app se ele cair;
- `~/.config/autostart/agendapop.desktop`, que sobe o serviço no login.

O segundo arquivo funciona em GNOME, KDE, XFCE e também em i3 ou sway, desde que rodem `dex --autostart`.
Para remover: `agendapop uninstall-autostart`.

## OpenAI (opcional)

A OpenAI é usada só quando a descrição de um evento tem um link que não é de nenhuma plataforma conhecida,
como o sistema de salas da sua empresa. A resposta só é aceita se a URL aparecer literalmente no texto,
e cada evento é consultado uma única vez (o resultado fica em cache).
Ative na aba **IA** e informe a chave. O modelo padrão é o `gpt-4o-mini`.

## Comandos

```text
agendapop                      roda (padrão); se já estiver rodando, pede uma nova sincronização
agendapop settings             abre as configurações
agendapop sync                 sincroniza e lista os próximos eventos no terminal
agendapop install-autostart    inicia com a sessão
agendapop uninstall-autostart
agendapop --debug ...          log detalhado
```

Arquivos usados:

- configuração: `~/.config/agendapop/config.toml`;
- estado e log: `~/.local/state/agendapop/`;
- cache: `~/.cache/agendapop/`.

## Solução de problemas

- **Não aparece ícone na bandeja:** a sua barra não tem bandeja do sistema (comum em i3 com eww ou polybar sem tray).
  O app funciona igual; use `agendapop settings`. No i3, um atalho ajuda:
  `bindsym $mod+Shift+c exec --no-startup-id agendapop settings`.
- **"Conta não conectada" depois de alguns dias:** o token expirou (veja a nota sobre o modo "Teste") e é preciso reconectar.
- **Nenhum aviso aparece:** rode `agendapop sync` para ver o que ele enxerga e confira o log em
  `~/.local/state/agendapop/agendapop.log`.
- **Sem keyring:** os segredos vão para `~/.config/agendapop/secrets.json` com permissão `600`.

## Desenvolvimento

```bash
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest
```

O núcleo (fontes, agendador, links) não depende de Qt e tem testes. A interface fica em `src/agendapop/ui/`.

## Licença

MIT
