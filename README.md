# 🤖 Agent Operation and Platform Engineering

An AI-powered procurement request analyzer using the **Gemini API**.  
Runs entirely in the terminal — no database, no server, no frontend.

---

## Architecture

```
demo.py  →  agent_service.py  →  Gemini API
  │               │
  │               ├── Payload validation
  │               ├── Text-similarity duplicate detection
  │               └── AI categorization, risk flagging & summarization
  │
  └── Formatted terminal output
```

## Prerequisites

| Requirement | Details |
|---|---|
| **Python** | 3.11+ |
| **Gemini API Key** | Get one from [Google AI Studio](https://aistudio.google.com/apikey) |

## Quick Start

```bash
# 1. Clone the repository and navigate to it
cd Agent-Operation-and-Platform-Engineering

# 2. Set up your API key
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 3. Navigate to backend
cd backend

# Create virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Run the terminal demonstration
python demo.py
```

## Environment Configuration

Copy `.env.example` to `.env` and fill in your API key:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | ✅ Yes | Your Gemini API key |
| `GEMINI_MODEL` | ❌ No | Model to use (default: `gemini-2.0-flash`) |

> ⚠️ **Never commit your `.env` file.** It is already included in `.gitignore`.

## What the Demo Does

The demo runs **three hardcoded scenarios** through the AI agent pipeline:

| # | Scenario | Tests |
|---|----------|-------|
| 1 | **Standard Valid Request** | Normal categorization and summary |
| 2 | **Duplicate Request** | Text-similarity matching against in-memory registry |
| 3 | **Bad / Corrupted Data** | Validation errors (empty fields, negative cost) |

Each scenario prints the input payload, validation results, duplicate-check outcome, and the AI agent's analysis (category, risk flag, summary).

## Project Structure

```
├── .env.example            # Template for environment variables
├── .env                    # Your local config (git-ignored)
├── docker-compose.yml      # Docker setup
├── Dockerfile              # Container build config
├── install.sh              # Automated setup script
└── backend/
    ├── agent_service.py    # Core AI agent — validation, dedup, Gemini API integration
    ├── demo.py             # Standalone terminal demonstration script
    └── requirements.txt    # Python dependencies (httpx, python-dotenv)
```

## How It Works

1. **Validation** — checks required fields, types, and value constraints
2. **Duplicate Detection** — compares vendor+product text against a small hardcoded registry using `SequenceMatcher` (≥65% similarity = flagged)
3. **AI Analysis** — sends valid payloads to the Gemini API which returns:
   - `category` — one of: IT Equipment, Software, Office Supplies, Services, Other
   - `risk_flag` — `true` if cost >₹1,00,000 or vendor/product names look suspicious
   - `summary` — a natural-language sentence describing the request
