# MACS: Merchant Agent Commerce System (IDSS Backend)

Backend of the Interactive Decision Support System (IDSS) project: a conversational shopping agent
for fixed product catalogs. **MACS** separates natural-language interaction from correctness-critical
enforcement. LLMs handle understanding and response generation. Deterministic components handle
hard-constraint filtering in SQL, brand exclusion, progressive relaxation and reasoning over product
relations, and a session-persistent preference layer tracks constraints across turns (budget
overwrites, exclusion reversals). The same backend serves product comparison, cart, checkout and
service queries through MCP, UCP and ACP commerce protocols.

**Paper:** *Verifying Persistent Constraint Compliance in Multi-Turn LLM Agents*, NeurIPS 2026
Workshop "Who Verifies the Agents?". Code and stored outputs for every claim:
[`neurips/release/macs_verifier_audit/`](neurips/release/macs_verifier_audit/README.md).

## Results

All systems recommend from the same catalog: GPT+Catalog and Gemini+Catalog receive MACS's top-10
search results before every turn (see [`EVAL_METHODOLOGY_AND_ANALYSIS.md`](EVAL_METHODOLOGY_AND_ANALYSIS.md)).

| Benchmark | MACS | GPT+Catalog | Gemini+Catalog |
| :--- | :---: | :---: | :---: |
| Multi-turn, 10 scenarios × K=5, macro Pass@5 | **60%** | 54% | 52% |
| Single-turn, 225 queries, mean score / pass rate | 0.681 / 85.3% | | |

The verifier audit qualifies these numbers. The deterministic constraint checker sat at its ceiling
on 149 of 150 multi-turn runs, so the LLM judge drove about 97% of score variance. The final-turn
checker missed all 15 planted carry-over violations on non-final turns. A blinded author rating of 40
transcripts correlates with the judge (ρ = 0.69) but does not reproduce its MACS-first ranking.
Details are in the audit README.

## Quick Start (TL;DR)

**Start all local servers (backend on port 8001 + frontend on 3000):**

```bash
bash start_all_local.sh
```

**Run all unit tests:**

```bash
bash run_all_tests.sh
# Last recorded: 571 backend tests pass, 126 frontend tests pass (March 2026)
```

**Deployed URLs:**

- Frontend: <https://idss-web.vercel.app> (Vercel)
- Backend API: see Railway dashboard → your project → deployment URL (port 8000 in the container)

---

An LLM-driven Interactive Decision Support System that helps users find products through conversational interviews. The **Universal Agent** detects the user's domain, extracts preferences via structured LLM calls, and generates natural follow-up questions before delivering recommendations. Supports **vehicles**, **laptops**, **books**, and **24,000+ electronics** products.

## Architecture

```
                        Frontend (Port 3000)
                       Next.js Chat Interface
                              │
                              ▼
┌──────────────────────────────────────────────────────────┐
│                  MCP Server (Port 8001)                   │
│                                                          │
│  POST /chat ─────► agent/                                │
│                    ├── UniversalAgent (LLM brain)         │
│                    │   ├── Domain detection               │
│                    │   ├── Criteria extraction            │
│                    │   ├── Question generation            │
│                    │   └── Post-rec refinement            │
│                    ├── chat_endpoint.py (orchestrator)    │
│                    └── interview/session_manager.py       │
│                                                          │
│  Search dispatch:                                        │
│    vehicles ──► Supabase (direct import, no HTTP)        │
│    laptops  ──► PostgreSQL                               │
│    books    ──► PostgreSQL                               │
└──────────────────────────────────────────────────────────┘
              │                         │
              ▼                         ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│        Supabase         │   │      PostgreSQL          │
│   Vehicle Data          │   │    (mcp_ecommerce)       │
│   ~147k vehicles        │   │  - Electronics (~21k)    │
│   Embeddings + Phrases  │   │  - Books (~66)           │
└─────────────────────────┘   └─────────────────────────┘
```

**Key design:** There is no separate IDSS API server. Vehicle search functions (`idss.recommendation.*`) are imported directly into the MCP server process. Only **one server** (port 8001) is needed.

## Project Structure

```
idss-backend/
├── agent/                           # Agent brain (independent of server)
│   ├── __init__.py                  # Public API re-exports
│   ├── universal_agent.py           # LLM-driven pipeline (domain → extract → question → search)
│   ├── domain_registry.py           # Domain schemas (slots, priorities, allowed values)
│   ├── prompts.py                   # All LLM prompt templates (tune without touching logic)
│   ├── chat_endpoint.py             # /chat orchestrator + search dispatchers
│   └── interview/
│       └── session_manager.py       # Session state + Redis/Neo4j persistence
│
├── mcp-server/                      # HTTP server + tools
│   ├── app/
│   │   ├── main.py                  # FastAPI app (port 8001)
│   │   ├── endpoints.py             # MCP tool-call endpoints
│   │   ├── tools/vehicle_search.py  # IDSS vehicle search wrapper (direct import)
│   │   ├── formatters.py            # Product formatting for frontend
│   │   ├── research_compare.py      # Post-rec research/compare handlers
│   │   ├── database.py              # PostgreSQL connection
│   │   ├── models.py                # SQLAlchemy models
│   │   └── ...                      # Cache, metrics, UCP, etc.
│   ├── scripts/
│   │   ├── seed_diverse.sql         # Creates tables + seed products
│   │   ├── seed_laptops_expanded.sql # Additional laptop data
│   │   ├── seed_books_expanded.sql  # Additional book data
│   │   └── merge_supabase_data.py   # Import ~24k products from Supabase
│   └── tests/
│
├── idss/                            # IDSS Vehicle Recommendation Engine
│   ├── recommendation/              # Embedding similarity, coverage-risk
│   ├── diversification/             # Entropy bucketing
│   └── core/                        # Controller
│
├── scripts/                         # Evaluation harnesses, baselines, latency benchmarks, eval_results/
├── evaluation/                      # Earlier DeepEval / custom-judge evaluation pipeline
├── neurips/release/                 # NeurIPS workshop verifier-audit artifacts
├── channels/, openclaw-skill/       # Slack and OpenClaw integrations
├── config/default.yaml              # IDSS recommendation config
├── requirements.txt
└── .env                             # Environment variables
```

## Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.10+ | Runtime |
| PostgreSQL | 14+ | Product database (laptops, books, electronics) |
| OpenAI API key | - | LLM calls (domain detection, extraction, question generation) |

**Optional:**

| Software | Purpose |
|----------|---------|
| Redis 6+ / Upstash | Session caching (falls back to in-memory) |

## Quick Start

### 1. Clone and Install

```bash
git clone <repo-url> idss-backend
cd idss-backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the **project root** (not inside `mcp-server/`):

```bash
# Required
OPENAI_API_KEY="sk-REPLACE-ME"
DATABASE_URL="postgresql://YOUR_USERNAME@localhost:5432/mcp_ecommerce"

# Supabase (vehicle search)
SUPABASE_URL="https://your-project.supabase.co"
SUPABASE_KEY="your-supabase-anon-key"

# LLM model configuration
OPENAI_MODEL="gpt-5-nano"
# OPENAI_REASONING_EFFORT="low"
```

**Finding your PostgreSQL username:** On Mac, it's usually your system username. Check with:
```bash
whoami
# or
psql -c "\du"
```

**Using Supabase (recommended):** Replace `DATABASE_URL` with your Supabase direct connection string from Project Settings > Database > Connection string > URI.

### 3. Setup Database

**Option A: Use Supabase cloud (recommended — data already loaded)**

If your Supabase already has the 24,150 products, just set `DATABASE_URL` in `.env` and skip to step 4.

**Option B: Seed a local PostgreSQL**

```bash
# Create the database
createdb mcp_ecommerce

# Create tables + seed initial products
cd mcp-server
psql -d mcp_ecommerce -f scripts/seed_diverse.sql
psql -d mcp_ecommerce -f scripts/seed_laptops_expanded.sql
psql -d mcp_ecommerce -f scripts/seed_books_expanded.sql
```

#### Import full product catalog from Supabase (recommended)

This imports ~24,000 real products (laptops, monitors, GPUs, keyboards, etc.) from a shared Supabase database into your local PostgreSQL. It's a one-time operation that takes ~30-60 seconds:

```bash
python scripts/merge_supabase_data.py --skip-redis --skip-kg
```

The script is idempotent — running it again skips already-imported products.

#### Verify

```bash
psql -d mcp_ecommerce -c "SELECT category, COUNT(*) FROM products GROUP BY category ORDER BY count DESC;"
```

With full import you should see:
```
  category   | count
-------------+-------
 Electronics | ~21000+
 Books       |    66
```

Without Supabase import (seed data only):
```
  category   | count
-------------+-------
 Electronics |    37
 Books       |    50
```

### 4. Start the Server

```bash
source .venv/bin/activate
uvicorn app.main:app --app-dir mcp-server --reload --port 8001
```

This one process runs the agent, the MCP tools and vehicle search (imported directly, no separate
IDSS server). First startup preloads vehicle embedding models (~60–120 seconds).
`bash start_all_local.sh` does the same and also starts the frontend.

### 5. Verify

```bash
curl http://localhost:8001/health

curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" \
  -d '{"message": "I want a gaming laptop"}'
curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" \
  -d '{"message": "looking for a mystery novel"}'
curl -X POST http://localhost:8001/chat -H "Content-Type: application/json" \
  -d '{"message": "I need an SUV under 30k"}'
```

## How It Works

### The Universal Agent Pipeline

Every `/chat` message goes through this flow:

1. **Domain Detection** — Classifies into `laptops`, `books`, `vehicles`, or `unknown`
2. **Criteria Extraction** — Extracts slot values using domain-specific schemas
3. **Interview Decision** — Ask another question or show results?
4. **Question Generation** — Natural follow-up with quick replies
5. **Search Dispatch** — Supabase PostgreSQL with progressive filter relaxation
6. **Recommendation Explanation** — Conversational message highlighting standout products
7. **Post-Rec Refinement** — Filter changes, comparisons, research, checkout

### Chat Request

```json
{
  "message": "I want a laptop for gaming",
  "session_id": "optional-session-id",
  "k": 3,
  "user_actions": [
    {"type": "favorite", "product_id": "uuid-here"},
    {"type": "unfavorite", "product_id": "uuid-here"}
  ]
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `message` | string | required | User message |
| `session_id` | string | auto-generated | Session ID for multi-turn conversations |
| `k` | int | 3 | Max interview questions |
| `user_actions` | array | [] | Favorite/unfavorite actions to sync |

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Main conversation endpoint |
| `/health` | GET | Health check |
| `/ucp/checkout-sessions` | POST | Create checkout session |
| `/ucp/checkout-sessions/{id}/complete` | POST | Complete checkout |
| `/ucp/checkout-sessions/{id}/cancel` | POST | Cancel checkout |
| `/session/{id}` | GET | Get session state |
| `/session/reset` | POST | Reset/create session |

## Evaluation

| Script | What it runs |
| :--- | :--- |
| `scripts/run_geval.py` | Single-turn benchmark (225 queries): type, brand, filter, stock and explanation checks plus a GPT-4o-mini judge; `--runs K` for Pass@K, `--save` to write JSON |
| `scripts/run_multiturn_geval.py` | Multi-turn harness: 10 scripted 3–5-turn scenarios (constraint accumulation, mind changes, brand-exclusion persistence, budget overwrite, exclusion reversal), deterministic final-turn and every-turn drift checks, plus a judge; Pass@K |
| `scripts/run_augmented_gpt_baseline.py`, `run_augmented_gemini_baseline.py` | Catalog-bound GPT and Gemini baselines (same product pool as MACS) |
| `scripts/run_ablation.py` | Session-state and SQL ablations |
| `scripts/run_shopping_bench.py` | ShoppingBench evaluation |
| `scripts/run_agent_latency_benchmark.py`, `run_mcp_latency_benchmark.py` | Agent pipeline and protocol latency |

```bash
python scripts/run_geval.py --url http://localhost:8001 --save results.json
python scripts/run_multiturn_geval.py --url http://localhost:8001 --systems idss,gpt,gemini
```

`run_geval.py` defaults to `--url http://localhost:8000`, so pass the local port. Stored results are
in `scripts/` and `scripts/eval_results/`. The earlier DeepEval and custom-judge pipeline is in
`evaluation/`. The NeurIPS audit folder re-scores stored outputs only and reproduces exactly with the
standard library: see [its README](neurips/release/macs_verifier_audit/README.md).

## Troubleshooting

**"role does not exist"** — Wrong PostgreSQL username in `DATABASE_URL`. Find yours with `whoami` (Mac) or `psql -c "\du"`.

**"Column expression expected, got Price"** — The old `Price` model is now a stub. If a script uses `db.query(Price)`, update it to use `product.price_value` directly.

**"Values of type UUID are not supported"** — Neo4j doesn't accept Python `uuid.UUID` objects. Convert with `str(product.product_id)` before passing to Cypher queries.

**"column does not exist" (e.g. `kg_features`, `product_type`)** — Your table schema is outdated. Drop and recreate: `psql -d mcp_ecommerce -f scripts/seed_diverse.sql` (warning: this drops all data, re-run seed scripts and Supabase import after).

**No products returned** — Check `psql -d mcp_ecommerce -c "SELECT COUNT(*) FROM products;"`. If 0, run the seed scripts (step 3c) and optionally the Supabase import (step 3d).

**Supabase import fails** — The Supabase import connects to a shared remote database. If it fails with a connection error, the remote may be unavailable. The seed data (37 laptops + 50 books) is sufficient to run the system without the Supabase import.

**Redis connection errors** — Redis is optional. The system falls back to in-memory sessions. The warning is harmless.

**UUID vs String IDs** — Supabase uses UUID for `id`. Old code that used string IDs like `"laptop-1"` needs updating to use UUIDs.

**Neo4j port confusion** — Docker maps `7475→7474` and `7688→7687`. Use `localhost:7475` for the browser and `bolt://localhost:7688` for the driver. Do NOT use the default ports (7474/7687) — those may be a separate local Neo4j install.

**Vehicle search returns no results** — Check that `SUPABASE_URL` and `SUPABASE_KEY` are set correctly in your `.env` file.

**Server crashes on startup (ImportError)** — Make sure you're running from the repo root with `--app-dir mcp-server`. The agent package must be importable from the repo root.

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | OpenAI API key for agent LLM calls (do not commit real keys) |
| `DATABASE_URL` | Yes | - | PostgreSQL connection string (e.g. `postgresql://user@localhost:5432/mcp_ecommerce`) |
| `SUPABASE_URL` | Yes | - | Supabase project URL for vehicle search |
| `SUPABASE_KEY` | Yes | - | Supabase anon key for vehicle search |
| `OPENAI_MODEL` | No | gpt-5-nano | Model for all agent LLM calls |
| `OPENAI_REASONING_EFFORT` | No | low | Reasoning effort: low, medium, high |
| `LOG_LEVEL` | No | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `REDIS_HOST` | No | localhost | Redis host for session caching |
| `REDIS_PORT` | No | 6379 | Redis port |
| `NEO4J_URI` | No | - | Neo4j connection for knowledge graph |
