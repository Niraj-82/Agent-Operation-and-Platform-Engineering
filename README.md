# 🤖 Agent Operation and Platform Engineering

A local AI-powered procurement request analyzer using **Qwen 2.5 1.5B** via **Ollama**.  
Runs entirely in the terminal — no database, no server, no frontend.

---

## Architecture

```
demo.py  →  agent_service.py  →  Ollama (qwen2.5:1.5b)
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
| **Ollama** | Running locally on `http://localhost:11434` |
| **Model** | `ollama pull qwen2.5:1.5b` |

## Quick Start

```bash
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
backend/
├── agent_service.py    # Core AI agent — validation, dedup, Ollama integration
├── demo.py             # Standalone terminal demonstration script
└── requirements.txt    # Python dependencies (httpx only)
```

## How It Works

1. **Validation** — checks required fields, types, and value constraints
2. **Duplicate Detection** — compares vendor+product text against a small hardcoded registry using `SequenceMatcher` (≥65% similarity = flagged)
3. **AI Analysis** — sends valid payloads to the local Qwen 2.5 model which returns:
   - `category` — one of: IT Equipment, Software, Office Supplies, Services, Other
   - `risk_flag` — `true` if cost >₹1,00,000 or vendor/product names look suspicious
   - `summary` — a natural-language sentence describing the request
