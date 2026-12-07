# Conectar a Google Agenda

<p class="kicker">OAuth · somente leitura · uns 5 minutos, uma vez só</p>

O Google exige que cada pessoa que usa um app de desktop como o agendapop crie a própria credencial OAuth. É gratuito e só precisa ser feito uma vez. O acesso é **somente leitura** (`calendar.readonly`), e o token fica no chaveiro do sistema.

## 1. Crie um projeto no Google Cloud

1. Acesse <https://console.cloud.google.com/> com a mesma conta da sua agenda.
2. No seletor de projeto, no topo, clique em **Novo projeto**, dê o nome `agendapop` e clique em **Criar**.
3. Confira se o projeto novo ficou selecionado no topo da página.

## 2. Ative a API

**☰ → APIs e serviços → Biblioteca**, procure **Google Calendar API** e clique em **Ativar**.

## 3. Configure a tela de consentimento

1. Vá em **APIs e serviços → Tela de consentimento OAuth** (nos consoles mais novos o nome é **Google Auth Platform**) e clique em **Começar**.
2. Preencha:
    - nome do app: `agendapop`;
    - e-mail de suporte: o seu;
    - público: **Externo**;
    - e-mail de contato: o seu.
3. Aceite os termos e clique em **Criar**.

## 4. Publique o app (importante)

Na página **Público**, clique em **Publicar app** e confirme. O status muda para **Em produção**.

!!! danger "Se você pular este passo"
    Enquanto o app estiver em **Teste**, duas coisas dão errado:

    - o Google bloqueia quem não estiver na lista de **Usuários de teste**, com o *Erro 403: access_denied*;
    - o token expira a cada **7 dias**, e você precisa reconectar toda semana.

    Um app pessoal não precisa da verificação do Google. Publicar só faz aparecer um aviso de "app não verificado" na hora de autorizar.

Se preferir manter o modo Teste, pelo menos adicione o seu próprio e-mail em **Público → Usuários de teste**.

## 5. Crie a credencial

1. Vá em **APIs e serviços → Credenciais → Criar credenciais → ID do cliente OAuth**.
2. Em tipo de aplicativo, escolha **App para computador** e clique em **Criar**.
3. Clique em **Baixar JSON**.

Guarde o arquivo num lugar fixo, e não em Downloads, onde ele pode ser apagado sem querer:

```bash
mkdir -p ~/.config/agendapop
mv ~/Downloads/client_secret_*.json ~/.config/agendapop/client_secret.json
chmod 600 ~/.config/agendapop/client_secret.json
```

Com o arquivo em `~/.config/agendapop/client_secret.json`, o agendapop **preenche o caminho sozinho**.

## 6. Conecte no agendapop

![Aba Conta](assets/img/app/tab-conta.png){ width="560" }

1. Rode `agendapop settings`. Na aba **Conta**, escolha **Google Agenda (OAuth)** e confira o caminho do arquivo.
2. Clique em **Conectar conta Google**. O navegador abre.
3. Escolha a sua conta. Em *"O Google não verificou este app"*, clique em **Avançado → Acessar agendapop (não seguro)**. O app é seu, então isso é esperado.
4. Permita **ver as suas agendas** e continue. De volta ao agendapop, a aba mostra **✓ Conta conectada**.
5. Na aba **Agendas**, clique em **Carregar agendas da conta** e marque as que devem gerar avisos.
6. Clique em **Salvar**. Uma confirmação verde, **✓ Agenda conectada**, aparece no canto da tela.

![Aba Agendas](assets/img/app/tab-agendas.png){ width="560" }

## Erros comuns

| O que aparece | Por quê | Como resolver |
|---|---|---|
| *Erro 403: access_denied*, "app em fase de testes" | Tela de consentimento em **Teste** e o seu e-mail não está entre os testadores | [Publique o app](#4-publique-o-app-importante) ou adicione-se como testador e clique em **Conectar** de novo |
| "O Google não verificou este app" | Normal para um app pessoal | **Avançado → Acessar agendapop (não seguro)** |
| Ao salvar, aparece *"Conecte a conta Google antes de salvar"* | Você salvou antes de conectar | Clique primeiro em **Conectar conta Google** |
| Funcionou e, uma semana depois, aparece *"Conta não conectada"* | O app continua em **Teste**, então o token expirou | Publique o app e conecte de novo |
| "Acesso bloqueado: solicitação inválida" | Tipo de credencial errado | Crie uma credencial do tipo **App para computador** |

Para desconectar, clique em **Desconectar** na aba **Conta**. Também dá para revogar o acesso em <https://myaccount.google.com/permissions>.
