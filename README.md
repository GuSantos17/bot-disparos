# Bot de Disparos — Telegram

Painel web para **programar o envio de mensagens** (texto, foto ou vídeo) em
**grupos e canais** do Telegram, com agendamento único, diário, semanal ou nos
dias da semana que você escolher.

## O que faz

- Painel web local para criar, listar e cancelar disparos
- Envia **texto**, **foto** (com legenda) e **vídeo** (com legenda)
- **Vários grupos de uma vez**: escolha quantos quiser e cada um vira um
  disparo próprio (se falhar em um, os outros continuam valendo)
- Agendamento **único**, **diário**, **semanal** ou nos **dias da semana
  escolhidos** (ex.: seg a sex)
- **Filtros na lista**: por status (agendado / enviado / cancelado / com erro)
  e por dia da semana
- Persistência: os agendamentos sobrevivem a reinícios do programa
- Botão para **descobrir os IDs** dos grupos/canais onde o bot está

## Jeito fácil de ligar (sem IDE)

Depois de instalado, é só **dar dois cliques em `Iniciar-Bot.bat`**. Ele:

1. Prepara tudo sozinho na primeira vez (cria o ambiente e baixa o necessário);
2. Cria um atalho **"Bot de Disparos"** na sua **Área de Trabalho** — use ele nas próximas vezes;
3. **Abre o painel no navegador** automaticamente.

Para **desligar o bot**, basta **fechar a janela preta** que abriu.

> Na primeiríssima vez pode demorar alguns minutos (só uma vez). É preciso ter o
> **Python** instalado — se não tiver, baixe em https://www.python.org/downloads/
> e marque **"Add Python to PATH"** na instalação.

## Como configurar (passo a passo)

### 1. Criar o bot no Telegram
1. No Telegram, fale com o **@BotFather**.
2. Envie `/newbot`, escolha um nome e um usuário para o bot.
3. Copie o **token** que ele te dá (algo como `123456:ABC-...`).

### 2. Adicionar o bot ao grupo/canal
- **Grupo:** adicione o bot ao grupo.
- **Canal:** adicione o bot como **administrador** do canal (com permissão de publicar).

### 3. Instalar o projeto
```powershell
cd "C:\Users\Tiago Marques\Desktop\bot-disparos"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Abra o arquivo `.env` e cole o seu token em `TELEGRAM_BOT_TOKEN`.

### 4. Rodar
```powershell
python app.py
```
Abra no navegador: http://127.0.0.1:5000

## Como usar

1. No painel, clique em **🔍 Descobrir grupos/canais** e **clique nos grupos**
   que devem receber a mensagem — dá para marcar vários; clicar de novo
   desmarca. (Mande uma mensagem no grupo antes, ou publique algo no canal,
   para ele aparecer na lista.) Se preferir, digite o ID na mão e clique
   em **+ Adicionar**.
2. Escolha o tipo (texto / foto / vídeo), escreva o conteúdo ou faça upload.
3. Defina **data**, **hora** e a **repetição**. Escolhendo
   **"Dias da semana"**, marque os dias (tem o atalho **seg a sex**) — a
   mensagem passa a sair toda semana nesses dias, no mesmo horário.
4. Clique em **Agendar disparo**. Com vários grupos selecionados, é criado um
   disparo para cada um, cancelável separadamente.

Na lista de baixo, os **cartões do topo filtram por status** (clique em
"Enviados", "Cancelados"…) e os botões **Seg…Dom** filtram por dia da semana.
Os dois se combinam, e o link da página guarda o filtro (dá para favoritar).

> **Importante:** o programa (`python app.py`) precisa estar **rodando** na hora
> agendada para o envio acontecer. Se o PC estiver desligado no horário exato,
> há uma tolerância de 1h; para envios 24/7 use um servidor sempre ligado.

## Estrutura

| Arquivo | Função |
|---|---|
| `app.py` | Painel web (Flask) e rotas |
| `scheduler.py` | Agendador (APScheduler) e envio na hora certa |
| `telegram_api.py` | Chamadas à Bot API do Telegram |
| `agenda.py` | Regras de dias da semana e filtros da listagem |
| `db.py` | Banco SQLite dos disparos |
| `config.py` | Configurações lidas do `.env` |
| `templates/index.html` | Interface do painel |

Testes (não precisam de nada instalado além do projeto):

```powershell
python test_render_html.py    # formatação das mensagens
python test_agenda.py         # dias da semana e filtros
```
