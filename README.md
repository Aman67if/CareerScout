# CareerScout

An automated job search API built with FastAPI and Ollama that turns natural-language queries into structured, tool-assisted job searches.

> [!IMPORTANT]
> **Core Goal:** Keep this job-search automation running **locally** and reliably on the lowest-cost hardware possible. Research and experimentation toward lighter models, lower resource usage, and efficient execution are actively ongoing.

## Purpose

CareerScout explores combining a local LLM (via Ollama tool calling) with structured query building and automated web retrieval. Instead of manually crafting search engine X-Ray queries across job boards, a user sends a plain-text request and the backend orchestrates validation, query generation, result fetching, and response synthesis.

## Current Features

- **Chat endpoint (`POST /ask`)**: Accepts a JSON query payload (`Query` schema) and returns the model's response as JSON (`{"response": "..."}`).
- **Async tool-calling loop**: Uses Ollama's `AsyncClient` with up to **5 tool-call retry rounds** (`MAX_TOOL_TRIES = 5`), supporting both synchronous and asynchronous tools (`inspect.iscoroutinefunction`).
- **Safe tool execution**: Catches unknown tool names and runtime tool errors, feeding them back to the model as tool messages instead of crashing the API.
- **Strict input validation (`JobSearch`)**: Validates and cleans job search arguments using Pydantic (`str_strip_whitespace=True`, removes blank list entries while rejecting non-string items and empty lists, normalizes `posted` to `'d'`, `'w'`, or `'m'`).
- **X-Ray query builder**: Converts validated inputs into URL-encoded `site:` search queries with quoted phrases, `OR` grouping for multi-value fields, and recency filtering (`df=d|w|m`).
- **Headless browser scraper service**: Uses Playwright (Chromium) to load DuckDuckGo HTML search pages, extract result `title`, `url`, and `snippet` fields, unwrap redirect query-parameter URLs into direct links, check for HTTP `>= 400` responses, and always close the browser cleanly.
- **Registered tools**:
  - `job_search_tool` — Validates parameters, builds the X-Ray query, calls the scraper service, and returns results or a descriptive message on validation errors / empty results.
  - `add_nums` — Simple utility tool for summing a list of integers (used to test synchronous tool calling).
- **Environment-based configuration**: Loads runtime settings via `python-dotenv` with sensible fallbacks for scraper configuration.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Language | Python (`>=3.15`) |
| API Framework | FastAPI, Uvicorn |
| LLM Integration | Ollama (`AsyncClient`) |
| Validation | Pydantic v2 |
| Scraping | Playwright (async Chromium) |
| Configuration | `python-dotenv` |
| Tooling | `uv`, Ruff |

## Workflow

```text
User Request (POST /ask)
        │
        ▼
  ask_service
  ├─ Sends system prompt + user query + tool schemas to Ollama
  ├─ If no tool calls → returns model response directly
  └─ If tool calls are requested (up to 5 rounds):
       ├─ Looks up tool in TOOLS registry (sync or async)
       ├─ For job_search_tool:
       │    ├─ Validates inputs with JobSearch (Pydantic)
       │    ├─ Builds URL-encoded X-Ray (site:) query + df filter
       │    ├─ Calls scrape_search_results (Playwright / DuckDuckGo HTML)
       │    └─ Normalizes redirect URLs & extracts title, url, snippet
       ├─ Appends tool result (or error message) to messages
       └─ Calls Ollama again for the next step or final response
        │
        ▼
  JSON Response: {"response": "..."}
```

## Current Limitations

- **DuckDuckGo HTML blocking**: Automated headless Chromium requests to DuckDuckGo's HTML endpoint currently return `HTTP 403` Sometimes. The scraper detects and surfaces this as a `RuntimeError` (returned to the model as a tool error) rather than silently returning empty results.
- **Stateless requests**: Each `POST /ask` call starts a fresh message list; previous turns are not persisted.
- **Single-board queries**: `job_search_tool` searches one target job board URL per call with no built-in default board list or automatic query relaxation.
- **DuckDuckGo-specific selectors**: Parsing relies on DuckDuckGo HTML CSS classes (`.result`, `.result__a`, `.result__snippet`), which only apply to that endpoint and may break if markup changes.
- **Debug/utility tool still registered**: `add_nums` is currently registered alongside `job_search_tool` in the `TOOLS` map.
- **No automated test suite yet**: End-to-end and unit tests have not been added to the repo.

## Roadmap

- Add configurable default job boards (with aliases and user-confirmed saving) via a structured data file and management tool/endpoints.
- Support automatic query relaxation (e.g., relaxing experience or recency filters) when strict searches return zero results.
- Add conversation history / session memory for multi-turn follow-ups.
- Add a streaming response endpoint and structured logging.
- Add automated unit and integration tests and remove the sample `add_nums` tool once no longer needed.
