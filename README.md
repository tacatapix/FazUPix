# WhatsApp Automation Platform

Plataforma completa de automação para WhatsApp Business com painel web, autenticação,
banco de dados e todos os módulos inspirados na suíte Wati:

1. **Chatbot sem código** – construtor visual de fluxos com nós arrastáveis
2. **Agente de suporte de IA** – atendimento automático via LLM com base de conhecimento
3. **Anúncios Cliques para WhatsApp** – geração e rastreio de campanhas click-to-WhatsApp
4. **Caixa de entrada da equipe** – inbox compartilhada com atribuição e WebSocket em tempo real
5. **Ligações do WhatsApp Business** – integração com a Calling API da Meta
6. **Wati AI / Copilot** – sugestões de resposta, resumos e automações internas

## Stack

- **Backend:** FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL + Redis (pub/sub + queue)
- **Frontend:** React 18 + Vite + TypeScript + TailwindCSS + React Router + TanStack Query
- **Auth:** JWT + bcrypt (login/senha tradicional)
- **Integrações:** Meta WhatsApp Cloud API + OpenAI
- **Deploy:** Docker Compose (dev) — pronto para Fly.io / Render / Railway

## Como rodar local

### 1. Subir Postgres + Redis
```bash
docker compose up -d db redis
```

### 2. Backend
```bash
cd backend
uv sync   # ou: pip install -e .
cp .env.example .env   # e preencha as credenciais
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

Acesse `http://localhost:5173`.

## Variáveis de ambiente (backend/.env)

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | URL Postgres (padrão: `postgresql+psycopg://wa:wa@localhost:5432/wa`) |
| `JWT_SECRET` | Segredo para assinar JWTs |
| `OPENAI_API_KEY` | Chave OpenAI para agente de IA e Copilot |
| `WHATSAPP_TOKEN` | Token da Meta Cloud API |
| `WHATSAPP_PHONE_ID` | Phone Number ID |
| `WHATSAPP_VERIFY_TOKEN` | Token do webhook (qualquer string) |
| `FRONTEND_ORIGIN` | Origem CORS do frontend |

## Webhook WhatsApp

Configure no painel Meta:
- **Callback URL:** `https://<seu-dominio>/api/webhooks/whatsapp`
- **Verify Token:** o mesmo valor de `WHATSAPP_VERIFY_TOKEN`
- **Subscribe to fields:** `messages`

## Licença
MIT
