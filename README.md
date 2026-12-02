# 🎬 Agendador de Vídeos para Instagram

Aplicativo web para agendar e publicar Reels automaticamente no Instagram.
Construído com **Python + FastAPI + SQLite** e design baseado no protótipo de referência.

## 📋 Funcionalidades

| Recurso | Descrição |
|---------|-----------|
| ✅ Agendar Reel | Enviar legenda, link do vídeo (HTTPS) e escolher data/hora |
| ✅ Lista de posts | Ver todos os agendamentos com status (agendado, publicado, erro) |
| ✅ Editar/Cancelar | Modificar ou cancelar um post antes da publicação |
| ✅ Agendador automático | Roda a cada minuto, publica posts vencidos |
| ✅ Conversão ffmpeg | Converte vídeo para o formato exigido pelo Reels (9:16, MP4, faststart) |
| ✅ Painel com gráficos | Estatísticas de publicação por dia e por situação |
| ✅ Calendário | Visualização mensal dos agendamentos |
| ✅ Biblioteca | Grade de miniaturas dos vídeos |
| ✅ Design responsivo | Layout mobile (abas abaixo) e PC (menu lateral) |

## 🚀 Instalação rápida

### 1. Instalar dependências

```powershell
# Na pasta do projeto
pip install -r requirements.txt
```

### 2. Instalar ffmpeg (obrigatório para converter vídeos)

O Instagram exige vídeos em formato específico. Instale o ffmpeg:

**Windows (PowerShell como administrador):**
```powershell
winget install ffmpeg -s winget --accept-package-agreements --accept-source-agreements
```

**Ou baixe manualmente:** https://www.gyan.dev/ffmpeg/builds/

Verifique a instalação:
```powershell
ffmpeg -version
```

### 3. Configurar variáveis de ambiente

```powershell
copy .env.example .env
```

Abra o arquivo `.env` no Bloco de Notas e preencha:

| Variável | Onde encontrar |
|----------|---------------|
| `APP_ID` | Facebook Developers → Meus Apps → Configurações → Básico → ID do app |
| `APP_SECRET` | Facebook Developers → Meus Apps → Configurações → Básico → Chave secreta |
| `INSTAGRAM_ACCOUNT_ID` | Graph API Explorer → `me/accounts` → `instagram_business_account.id` |
| `ACCESS_TOKEN` | Graph API Explorer → Gerar token de acesso (com permissão `instagram_content_publish`) |

> ⚠️ Nunca envie o arquivo `.env` para o GitHub.

### 4. Configurar o Instagram (primeira vez)

1. Transforme seu Instagram em **Conta Profissional** (Configurações → Tipo de conta)
2. Crie um app em https://developers.facebook.com/
3. Adicione o produto **Instagram Graph API**
4. Gere um token de acesso com a permissão `instagram_content_publish`
5. Anote o ID da conta do Instagram

### 5. Hospedar vídeos (link HTTPS público)

O Instagram baixa o vídeo de um link público. Hospede seu vídeo em:
- **GitHub Pages** (grátis)
- **Cloudflare R2**
- **Supabase Storage**
- Qualquer serviço que forneça link direto HTTPS terminando em `.mp4`

### 6. Rodar o servidor

```powershell
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Acesse: `http://localhost:8000/`

### 7. Rodar o agendador (em uma janela separada)

O agendador publica automaticamente os posts vencidos a cada minuto:

```powershell
python scheduler.py
```

## 📱 Estrutura do projeto

```
instagram-reels-scheduler/
├── main.py              → Servidor FastAPI (rotas e lógica)
├── scheduler.py         → Agendador automático (executa separado)
├── database.py          → Conexão SQLite
├── models.py            → Modelo de dados (Post)
├── instagram_api.py     → Integração com Instagram Graph API
├── ffmpeg_helper.py     → Conversão de vídeo com ffmpeg
├── requirements.txt     → Dependências Python
├── .env.example         → Exemplo de variáveis de ambiente
├── .env                 → SUAS variáveis (NÃO commitar)
├── db.sqlite            → Banco de dados (criado automaticamente)
├── static/
│   ├── style.css        → Design system (tokens do protótipo)
│   └── app.js           → Lógica do navegador
├── templates/
│   ├── agendar.html     → Novo vídeo (formulário)
│   ├── lista.html       → Início (lista de agendamentos)
│   ├── painel.html      → Gráficos e estatísticas
│   ├── calendario.html  → Calendário mensal
│   └── biblioteca.html  → Grade de vídeos
└── videos/              → Vídeos temporários (ffmpeg)
```

## 🎨 Layout

- **Celular (< 900px):** Coluna única centralizada, cabeçalho sticky, barra inferior com 5 abas (Início, Calendário, Novo vídeo, Biblioteca, Gráficos)
- **PC (≥ 900px):** Menu lateral fixo à esquerda, cabeçalho de 60px, conteúdo deslocado para a direita

## ⚠️ Limitações atuais

- Vídeos devem estar hospedados em link HTTPS público (o Instagram não acessa localhost)
- Token de acesso expira (gerar novo de 60 dias para produção)
- Não há upload direto de arquivo (apenas link externo)

## 🆘 Solução de problemas

| Problema | Solução |
|----------|---------|
| Token expirado | Gere um novo token no Graph API Explorer |
| Vídeo não processa | Verifique se o link é HTTPS público e direto ao arquivo .mp4 |
| ffmpeg não encontrado | Instale o ffmpeg e adicione ao PATH do Windows |
| Erro de SSL | Verifique se a data/hora do computador estão corretas |

## 📄 Licença

Uso livre.
