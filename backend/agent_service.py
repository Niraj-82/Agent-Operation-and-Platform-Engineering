"""
agent_service.py — Procurement AI Agent (In-Memory, Terminal-Only)

Core responsibilities:
  1. Validate incoming request payloads
  2. Check for duplicates against a small in-memory registry (text similarity)
  3. Send valid data to a local Qwen 2.5 1.5B model via Ollama for
     categorization, risk flagging, and natural-language summarisation
  4. Return a clean, safe Python dictionary — no DB, no email, no side-effects
"""

import json
import logging
import os
import httpx
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

# ─── Ollama Configuration ────────────────────────────────────────────────────
# Use the Docker network hostname 'ollama', but fallback to localhost for local testing
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL_NAME = "qwen2.5:1.5b"

# ─── Hardcoded In-Memory Registry (for duplicate detection) ──────────────────
EXISTING_REQUESTS = [
    {
        "vendor_name": "Dell India",
        "product_name": "Dell Latitude 5450 Laptop",
        "estimated_cost": 85000,
        "requested_by": "Sanil Samir Mhatre",
    },
    {
        "vendor_name": "Microsoft",
        "product_name": "Office 365 License",
        "estimated_cost": 15000,
        "requested_by": "Tanishq Gideon Trevor Pinto",
    },
    {
        "vendor_name": "HP India",
        "product_name": "HP LaserJet Pro MFP",
        "estimated_cost": 32000,
        "requested_by": "Ishwari Shinde",
    },
]

# ─── Static Fallback (when Ollama is unreachable) ────────────────────────────
FALLBACK_RESPONSE = {
    "category": "Other",
    "risk_flag": False,
    "summary": "AI analysis unavailable — Ollama service offline.",
}

VALID_CATEGORIES = ["IT Equipment", "Software", "Office Supplies", "Services", "Other"]

DUPLICATE_SIMILARITY_THRESHOLD = 0.65  # 65 % text overlap → flag as duplicate


# ═══════════════════════════════════════════════════════════════════════════════
#  Validation
# ═══════════════════════════════════════════════════════════════════════════════

def _validate_payload(data: dict) -> list[str]:
    """Return a list of human-readable validation errors (empty = valid)."""
    errors: list[str] = []

    required_fields = {
        "request_title": str,
        "vendor_name": str,
        "product_name": str,
        "estimated_cost": (int, float),
        "requested_by": str,
    }

    for field, expected_type in required_fields.items():
        value = data.get(field)
        if value is None:
            errors.append(f"Missing required field: '{field}'")
        elif not isinstance(value, expected_type):
            errors.append(
                f"Invalid type for '{field}': expected {expected_type}, "
                f"got {type(value).__name__}"
            )
        elif isinstance(value, str) and not value.strip():
            errors.append(f"Field '{field}' must not be empty or blank")

    cost = data.get("estimated_cost")
    if isinstance(cost, (int, float)) and cost < 0:
        errors.append("'estimated_cost' cannot be negative")

    return errors


# ═══════════════════════════════════════════════════════════════════════════════
#  Duplicate Detection (text similarity)
# ═══════════════════════════════════════════════════════════════════════════════

def _similarity(a: str, b: str) -> float:
    """Return 0.0–1.0 similarity ratio between two strings (case-insensitive)."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _check_duplicate(data: dict) -> dict | None:
    """
    Compare the incoming request against EXISTING_REQUESTS.
    If any existing entry has a combined vendor+product similarity ≥ threshold,
    return the matching record; otherwise return None.
    """
    incoming_text = f"{data.get('vendor_name', '')} {data.get('product_name', '')}"

    for existing in EXISTING_REQUESTS:
        existing_text = f"{existing['vendor_name']} {existing['product_name']}"
        score = _similarity(incoming_text, existing_text)
        if score >= DUPLICATE_SIMILARITY_THRESHOLD:
            return {
                "matched_vendor": existing["vendor_name"],
                "matched_product": existing["product_name"],
                "similarity_score": round(score, 3),
            }

    return None


# ═══════════════════════════════════════════════════════════════════════════════
#  Ollama / Qwen Integration
# ═══════════════════════════════════════════════════════════════════════════════

async def _call_ollama(request_data: dict) -> dict:
    """Send the procurement payload to the local Qwen model and parse its JSON response."""

    system_prompt = (
        "You are a strict backend data enrichment agent for a procurement system.\n"
        "Your task is to analyze an incoming procurement request and return a JSON object.\n"
        "You MUST classify the item, calculate a risk flag, and generate a brief natural language summary.\n\n"
        "CRITICAL RULES:\n"
        "1. 'category' MUST be exactly one of: ['IT Equipment', 'Software', 'Office Supplies', 'Services', 'Other'].\n"
        "2. 'risk_flag' MUST be true if the estimated_cost is greater than 100000, or if vendor_name or product_name looks like incomplete/garbage text. Otherwise, false.\n"
        "3. 'summary' MUST be a clean, single-sentence human-readable summary of the request.\n"
        "4. Output ONLY valid JSON matching the exact schema. Do not write markdown, code blocks (```json), or conversational explanations.\n\n"
        "ONE-SHOT EXAMPLE:\n"
        'Input: {"request_title": "New Dev Laptop", "vendor_name": "Dell India", "product_name": "Dell Latitude 7440", "estimated_cost": 120000, "requested_by": "Ishwari Shinde"}\n'
        'Output: {"category": "IT Equipment", "risk_flag": true, "summary": "Request for a Dell Latitude 7440 worth ₹1,20,000 raised by Ishwari Shinde."}'
    )

    user_prompt = f"Analyze this procurement request data:\n{json.dumps(request_data)}"

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.0},
        "format": "json",
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_URL, json=payload, timeout=30.0)

            if response.status_code != 200:
                logger.error(f"Ollama returned status {response.status_code}")
                return FALLBACK_RESPONSE

            result = response.json()
            raw_content = result.get("message", {}).get("content", "")
            parsed = json.loads(raw_content.strip())

            # Ensure the response has all required keys
            if all(k in parsed for k in ("category", "risk_flag", "summary")):
                # Clamp category to valid values
                if parsed["category"] not in VALID_CATEGORIES:
                    parsed["category"] = "Other"
                return parsed

            logger.warning(f"Ollama JSON missing expected keys: {raw_content}")
            return FALLBACK_RESPONSE

    except Exception as e:
        logger.error(f"Ollama communication failed: {e}")
        return FALLBACK_RESPONSE


# ═══════════════════════════════════════════════════════════════════════════════
#  Public API — the single entry point used by demo.py
# ═══════════════════════════════════════════════════════════════════════════════

async def analyze_request(request_data: dict) -> dict:
    """
    Full pipeline: validate → duplicate-check → AI analysis.

    Returns a clean Python dict:
    {
        "status": "success" | "validation_error",
        "validation_errors": [...],        # empty list if valid
        "is_duplicate": bool,
        "duplicate_match": { ... } | None,
        "input": { ... },                  # echo of original payload
        "ai_analysis": {
            "category": str,
            "risk_flag": bool,
            "summary": str,
        }
    }
    """
    result: dict = {
        "status": "success",
        "validation_errors": [],
        "is_duplicate": False,
        "duplicate_match": None,
        "input": request_data,
        "ai_analysis": None,
    }

    # Step 1 — Validate
    errors = _validate_payload(request_data)
    if errors:
        result["status"] = "validation_error"
        result["validation_errors"] = errors
        result["ai_analysis"] = {
            "category": "Other",
            "risk_flag": True,
            "summary": "Validation failed — request contains bad or missing data.",
        }
        return result

    # Step 2 — Duplicate check
    dup = _check_duplicate(request_data)
    if dup:
        result["is_duplicate"] = True
        result["duplicate_match"] = dup

    # Step 3 — AI enrichment via Ollama / Qwen
    ai = await _call_ollama(request_data)
    result["ai_analysis"] = ai

    return result
