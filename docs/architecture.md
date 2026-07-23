# AutoForge Engineering Blueprint

## Vision & MVP Definition (Frozen Scope)
AutoForge exists to build reliable, production-grade AI systems that become integral parts of our clients' business operations. We are NOT a generic AI Automation Agency. 

Our MVP is specifically an **AI Sales Development Representative (AI SDR)**.
The workflow is strictly defined as follows:
1. **Input:** A founder provides an Industry (e.g., AI Startups) and Location (e.g., USA).
2. **Output:** AutoForge autonomously:
   - Identifies 100 qualified companies
   - Conducts deep company research
   - Identifies key decision makers
   - Drafts hyper-personalized emails
   - Sends the emails
   - Tracks replies
   - Books meetings

This scope is frozen until the MVP is fully functional to prevent scope creep.

## Core Principles
1. **API-First Design:** Everything is built as an API. Our backend serves as a headless engine that orchestrators like `n8n` can seamlessly integrate with.
2. **Strict Separation of Concerns:** Routes handle HTTP, Services handle logic, Schemas handle data validation, and Core handles configuration.
3. **Reusable Services:** Code must be modular so that external APIs (like Gemini or Gmail) are isolated. If we swap a provider, we only touch one file.
4. **Security by Default:** No hardcoded secrets. Environment variables and secure configurations are mandatory for all environments.
5. **Robust Foundations:** We prioritize type hints, data validation, comprehensive logging, and graceful error handling over speed of development.
6. **Vertical Slices:** We implement features as vertical slices (e.g., from API down to the Service/DB) to ensure every sprint produces a usable, end-to-end workflow, rather than building incomplete horizontal layers.

## Architecture Overview
Our v1 architecture utilizes `n8n` for workflow orchestration, sending REST calls to our modular FastAPI backend, which houses specialized autonomous services.

```text
                    AutoForge

                ┌─────────────┐
                │    n8n      │
                └──────┬──────┘
                       │
                REST API Calls
                       │
         ┌─────────────▼─────────────┐
         │       FastAPI Backend     │
         └─────────────┬─────────────┘
                       │
      ┌────────────────┼────────────────┐
      │                │                │
      ▼                ▼                ▼
 Research       Outreach        CRM Service
 Service         Service
      │                │
      ▼                ▼
 Gemini API      Gmail API
      │
      ▼
 Website Analyzer
```

## Modules
- **Research Service (Sprint 1):** Scrapes target websites, analyzes content using LLMs, and returns structured data (company summary, pain points, ideal customers, personalization angles).
- **Outreach Service (Sprint 2):** Ingests research data to draft and dispatch hyper-personalized emails via the Gmail API.
- **CRM Service (Sprint 3):** Synchronizes leads, campaign statuses, and research artifacts directly to the client's database or CRM.
- **Analytics Service (Future):** Tracks open rates, conversion metrics, and system performance.

## Coding Standards
These rules are non-negotiable and strictly enforced:
- **Service-Oriented Architecture:** Every feature starts as a service class (e.g., `ResearchService`), not loose utility files.
- **External Provider Adapters:** Every external provider (e.g., Gemini, Gmail, HubSpot) gets its own dedicated adapter service to isolate third-party dependencies.
- **Interfaces & Dependency Inversion:** Services must depend on abstractions (e.g., `LLMInterface`), not concrete implementations (e.g., `GeminiService`), to prevent vendor lock-in.
- **Strict Routing Rule:** Routes receive requests. Services do work. Routes must NEVER contain business logic.
- **Type Hints Everywhere:** All functions, variables (where ambiguous), and arguments must use Python type hints.
- **Pydantic Models:** Used extensively for data validation, API request/response parsing, and serialization (`app/schemas`). Everything must return Pydantic models—never raw dictionaries.
- **No Hardcoded Keys:** Use `.env` and `app/core/config.py` using `pydantic-settings`.
- **Small Functions:** Functions must focus on a single responsibility.
- **Logging & Error Handling:** Standardized logging (`app/core/logging.py`) and robust error handling (HTTPExceptions) are required.
- **Git Strategy:** Every feature/fix must be its own isolated commit using conventional commit messages (e.g., `feat: add research endpoint`, `fix: improve HTML extraction`).

## Roadmap
- **Sprint 1 — Research Engine**: Website → Business Intelligence
- **Sprint 2**: Industry → Lead Discovery
- **Sprint 3**: Lead → Personalized Outreach
- **Sprint 4**: Email → Tracking
- **Sprint 5**: Interested Lead → Meeting Booking

## Long-Term Vision

```text
                    AutoForge Cloud

                     API Gateway
                          │
        ┌─────────────────┼──────────────────┐
        ▼                 ▼                  ▼
 Research Engine   Outreach Engine     CRM Engine
        │                 │                  │
        └─────────────────┼──────────────────┘
                          ▼
                 PostgreSQL Database
                          │
                          ▼
                    Analytics Engine
                          │
                          ▼
                    React Dashboard
```

**Key Takeaways:**
- No giant monolith of random scripts.
- Every component has exactly one job, keeping the architecture horizontally scalable and maintainable.
