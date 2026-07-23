# AutoForge Engineering Rules

These rules must be strictly followed when writing code for AutoForge:

- **Type hints everywhere**: All functions, variables (where ambiguous), and arguments must have type hints.
- **Pydantic models**: Use Pydantic for data validation, parsing, and serialization.
- **No business logic inside routes**: Routes (`app/api/`) should only handle HTTP concerns (request parsing, response formatting). Core logic belongs in `app/services/`.
- **No hardcoded API keys**: Use `.env` and `app/core/config.py`.
- **Small functions**: Keep functions focused on a single responsibility.
- **Logging**: Use the standard `logging` module. Do not use `print()`.
- **Error handling**: Catch exceptions appropriately and use HTTPExceptions in routes where needed.

- **Git Strategy**: Use conventional commits (e.g., 'feat: add feature', 'fix: resolve bug'). Every distinct feature or fix should be its own commit with a descriptive message.

- **Service-Oriented Architecture**: Every feature starts as a service class (e.g., `ResearchService`). Do not use loose util files.
- **Strict Routing Rule**: Routes receive requests and return responses. They NEVER contain business logic. They must delegate work to services.

- **Strict Pydantic Returns**: Everything returns Pydantic models. Never return raw dictionaries from services or routes.

- **External Provider Adapters**: Every external provider (e.g., Gemini, Gmail, HubSpot) must have its own dedicated adapter service class. This isolates external dependencies.

- **Vertical Slices**: Implement features in vertical slices (e.g., API + Service + DB for one specific feature) rather than building horizontal layers across the entire app at once. Every sprint must produce something usable end-to-end.

- **Dependency Inversion / Interfaces**: Services should depend on abstractions (Protocols or ABCs), not concrete implementations (e.g., depend on an `LLMInterface`, not `GeminiService`) to avoid vendor lock-in.
