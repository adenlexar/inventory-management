# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

> ⚠️ **This repository and any fork you create are PUBLIC.** Do not commit credentials, internal hostnames, or private registry URLs. `client/.npmrc` pins the public npm registry and `client/package-lock.json` is gitignored to prevent locally-configured registries from leaking into commits — leave both in place.

## Critical Tool Usage Rules

### Subagents
Use the Agent tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Commands

```bash
# Backend (http://localhost:8001, docs at /docs)
cd server
uv run python main.py

# Frontend (http://localhost:3000)
cd client
npm install && npm run dev
npm run build            # production build -> client/dist/

# Backend tests (run from tests/ so pytest.ini and conftest.py are picked up)
cd tests
uv run --project ../server pytest                                   # all
uv run --project ../server pytest backend/test_inventory.py         # one file
uv run --project ../server pytest backend/test_inventory.py::TestClass::test_x  # one test
```

- There are no frontend tests, linters, or type checkers configured.
- `scripts/start.sh` / `stop.sh` (also `/start`, `/stop` commands) are macOS/Linux only; on Windows start each server manually.
- Without `uv`: `python -m venv server/.venv`, `pip install -r server/requirements.txt` (plus `pytest pytest-asyncio httpx` for tests), then run with that venv's python.

## Architecture

- **Backend is one file**: `server/main.py` holds all Pydantic models, routes, and the shared helpers `apply_filters()` (warehouse/category/status, `'all'` = no filter) and `filter_by_month()`. `mock_data.py` loads every JSON file once at import; data is module-level and in-memory, so restart the server after editing `server/data/*.json`.
- **Month filter values** are `YYYY-MM` (substring-matched against `order_date`) or `Q1-2025`..`Q4-2025` via `QUARTER_MAP`. Data is 2025 only.
- **Filter state** lives in `client/src/composables/useFilters.js` as module-level refs (a singleton shared across all views); `FilterBar.vue` writes it, views call `getCurrentFilters()` and refetch. `api.js` drops any param equal to `'all'`.
- **i18n**: `composables/useI18n.js` with `locales/en.js` and `ja.js` — add new UI strings to both.
- **Tests** import `server/main.py` directly by inserting `server/` into `sys.path` (`tests/backend/conftest.py`); there is no separate test app.
- `client/CLAUDE.md` and `server/CLAUDE.md` hold area-specific conventions.

## API Endpoints
- `GET /api/inventory` - Filters: warehouse, category
- `GET /api/orders` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters
- `GET /api/demand`, `/api/backlog` - No filters
- `GET /api/spending/*` - Summary, monthly, categories, transactions
- `GET /api/reports/quarterly`, `/api/reports/monthly-trends`
- `/{inventory,orders}/{id}` return 404 when not found

**Known frontend/backend mismatches**: `api.js` calls `/api/tasks` (GET/POST/PATCH/DELETE) and `/api/purchase-orders`, but neither exists in `main.py` (the `PurchaseOrder` models and `purchase_orders.json` are loaded but unused). `Dashboard.vue` uses a `<PurchaseOrderModal>` component that doesn't exist.

## Key Patterns

**Data Flow**: Vue filters → `client/src/api.js` → FastAPI → In-memory filtering → Pydantic validation → Computed properties
**Reactivity**: Raw data in refs (`allOrders`, `inventoryItems`), derived data in computed properties

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Conventions
- Always document non-obvious logic changes with comments

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
