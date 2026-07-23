# AutoForge 🔥

> **An AI-powered Sales Development Representative that runs while you sleep.**

AutoForge is not another automation template or no-code tool. It's a production-grade backend engine that thinks, researches, writes, and reaches out — autonomously. Give it an industry and a location. It gives you booked meetings.

---

## What is it actually doing?

Most outreach tools just blast generic emails. AutoForge doesn't.

Here's the pipeline it runs end-to-end:

1. **You say:** "Find me AI startups in the USA"
2. **AutoForge finds** 100 qualified companies that match your Ideal Customer Profile
3. **For each company,** it scrapes their website, reads what they do, identifies their pain points, and figures out exactly why *your* product matters to them
4. **It finds** the right decision-maker (not just anyone, the person who can say yes)
5. **It writes** a hyper-personalized email — not a template, an actual relevant message
6. **It sends** the email via Gmail
7. **It tracks** replies, open rates, and interested leads
8. **It books** meetings with the ones who bite

You just check your calendar.

---

## Current Status

This is an active build. Here's where things stand:

| Feature | Status |
|---|---|
| Research Engine (website → business intelligence) | ✅ Live |
| ICP (Ideal Customer Profile) generation | ✅ Live |
| Lead management (create, list, qualify) | ✅ Live |
| Contact discovery (decision-maker finder) | ✅ Live |
| Outreach email generation | 🔄 In Progress |
| Gmail integration | 📋 Planned |
| Reply tracking | 📋 Planned |
| Meeting booking | 📋 Planned |

---

## Architecture

The backend is built with FastAPI. Every piece of it follows a strict service-oriented design — no spaghetti, no monolith. The orchestration layer (n8n) talks to the API. The API delegates to services. Services talk to external providers. Each provider is isolated behind its own adapter.

```
n8n Workflow Orchestrator
         │
         ▼
   FastAPI Backend
         │
   ┌─────┼──────┐
   ▼     ▼      ▼
Research ICP  Contacts
Service  Svc   Service
   │           │
   ▼           ▼
Gemini      Hunter/Apollo
   │
   ▼
Website Scraper
```

**Tech Stack:**
- **Runtime**: Python 3.13 with `uv` for dependency management
- **API Framework**: FastAPI
- **Database**: PostgreSQL via Supabase + SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **AI Provider**: Google Gemini via `google-genai`
- **Scraping**: HTTPX + BeautifulSoup4
- **Orchestration**: n8n (external)

---

## Project Layout

```
AutoForge/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # Route handlers (HTTP only, no business logic)
│   │   │   ├── research.py
│   │   │   ├── icp.py
│   │   │   ├── leads.py
│   │   │   └── contacts.py
│   │   ├── services/        # All business logic lives here
│   │   │   ├── research.py
│   │   │   ├── icp.py
│   │   │   ├── qualification.py
│   │   │   ├── contact_discovery.py
│   │   │   ├── gemini.py    # Gemini adapter
│   │   │   └── scraper.py   # Web scraper adapter
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── schemas/         # Pydantic request/response models
│   │   ├── repositories/    # DB query layer
│   │   ├── prompts/         # LLM prompt templates
│   │   └── core/            # Config, logging
│   ├── alembic/             # Database migrations
│   └── pyproject.toml
├── docs/
│   └── architecture.md      # Deep dive into design decisions
└── workflows/               # n8n workflow exports
```

---

## Getting Started

**Prerequisites:** Python 3.13+, `uv`, a Supabase project, a Gemini API key.

```bash
# 1. Clone the repo
git clone https://github.com/goldenboy-free/AutoForge.git
cd AutoForge/backend

# 2. Install dependencies (uv is fast, like really fast)
uv sync

# 3. Set up environment variables
cp .env.example .env
# Edit .env and fill in:
#   DATABASE_URL=postgresql+asyncpg://...
#   GEMINI_API_KEY=your-key-here

# 4. Run database migrations
uv run alembic upgrade head

# 5. Start the server
uv run uvicorn app.main:app --reload
```

The API will be live at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

---

## API Overview

All routes are under `/api/v1/`.

```
GET  /                                                    → health check
POST /api/v1/research                                     → research a company website
POST /api/v1/projects/{id}/icp                            → generate ICP for a project
GET  /api/v1/projects/{id}/icp                            → get current ICP
POST /api/v1/projects/{id}/leads                          → create a lead
GET  /api/v1/projects/{id}/leads                          → list leads
POST /api/v1/projects/{id}/leads/{lid}/qualify            → qualify a lead against ICP
POST /api/v1/projects/{id}/leads/{lid}/contacts/discover  → find decision-makers
GET  /api/v1/projects/{id}/leads/{lid}/contacts           → list discovered contacts
```

---

## Engineering Rules

This isn't a "move fast, fix later" codebase. Every PR must follow these:

- **Type hints everywhere** — if the type isn't obvious, annotate it
- **Pydantic for everything** — no raw dicts in or out of any function
- **Routes are dumb** — they parse requests and return responses, nothing else
- **Services are smart** — all logic lives in `app/services/`
- **Adapters are isolated** — Gemini, Gmail, Hunter each get their own service class. Swapping providers = changing one file.
- **No hardcoded secrets** — `.env` + `pydantic-settings`, always
- **Conventional commits** — `feat:`, `fix:`, `refactor:`, `chore:` prefixes required

---

## Roadmap

- **Sprint 1** ✅ Research Engine — website → structured business intelligence  
- **Sprint 2** ✅ Lead System — ICP, lead management, qualification scoring  
- **Sprint 3** ✅ Contact Discovery — finding the actual humans to talk to  
- **Sprint 4** 🔄 Outreach Engine — generating and sending personalized emails  
- **Sprint 5** 📋 Reply Tracking — knowing who's interested  
- **Sprint 6** 📋 Meeting Booking — closing the loop  

---

## Why Build This?

The AI agency space is full of people selling automations built on brittle no-code glue. We're building something different — an actual system with real engineering standards, real data models, and a real product vision. The goal is a backend that a founder can point at any industry and walk away while it fills their calendar.

---

## License

MIT — do what you want, just don't blame us if you send 10,000 emails and forget to check the unsubscribe rate.

---

*Built with way too much Gemini API usage and a genuine belief that sales prospecting shouldn't require a human.*
