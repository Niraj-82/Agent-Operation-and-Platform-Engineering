"""
demo.py — Standalone Terminal Demonstration

Runs three hardcoded procurement scenarios through the AI agent pipeline
and prints beautifully formatted results directly to the console.

Usage:
    python demo.py

Prerequisites:
    - GEMINI_API_KEY set in .env file (get one from https://aistudio.google.com/apikey)
    - pip install httpx python-dotenv
"""

import asyncio
import json
import sys
from datetime import datetime

from agent_service import analyze_request


# ─── ANSI Colour Codes ───────────────────────────────────────────────────────
class C:
    """Terminal colour helpers (safe on Windows 10+ / modern terminals)."""
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    MAGENTA = "\033[95m"
    WHITE   = "\033[97m"
    BLUE    = "\033[94m"
    BG_DIM  = "\033[48;5;236m"


# ─── Formatting Helpers ──────────────────────────────────────────────────────

def _header_banner():
    """Print the application header banner."""
    w = 72
    print()
    print(f"{C.CYAN}{C.BOLD}{'━' * w}")
    print(f"{'':>4}🤖  PROCUREMENT AI AGENT  —  TERMINAL DEMONSTRATION")
    print(f"{'━' * w}{C.RESET}")
    print(f"{C.DIM}{'':>4}Model : Gemini API (gemini-2.0-flash)")
    print(f"{'':>4}Time  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'':>4}Mode  : In-memory processing (no database / no server){C.RESET}")
    print()


def _section_divider(label: str, emoji: str = "📋", colour: str = C.MAGENTA):
    """Print a labelled section divider."""
    w = 72
    print(f"\n{colour}{C.BOLD}{'─' * w}")
    print(f"  {emoji}  {label}")
    print(f"{'─' * w}{C.RESET}")


def _kv(key: str, value, key_colour: str = C.WHITE, val_colour: str = C.RESET):
    """Print a key-value pair with consistent alignment."""
    print(f"  {key_colour}{key:<20}{C.RESET} {val_colour}{value}{C.RESET}")


def _print_input_payload(data: dict):
    """Pretty-print the input payload."""
    print(f"\n  {C.BOLD}{C.BLUE}▸ INPUT PAYLOAD{C.RESET}")
    print(f"  {C.DIM}{'·' * 50}{C.RESET}")
    _kv("Request Title", data.get("request_title", "—"), C.DIM)
    _kv("Vendor", data.get("vendor_name", "—"), C.DIM)
    _kv("Product", data.get("product_name", "—"), C.DIM)
    cost = data.get("estimated_cost", 0)
    cost_display = f"₹{cost:,.2f}" if isinstance(cost, (int, float)) else str(cost)
    _kv("Estimated Cost", cost_display, C.DIM)
    _kv("Requested By", data.get("requested_by", "—"), C.DIM)


def _print_agent_output(result: dict):
    """Pretty-print the agent's output."""
    print(f"\n  {C.BOLD}{C.GREEN}▸ AGENT OUTPUT{C.RESET}")
    print(f"  {C.DIM}{'·' * 50}{C.RESET}")

    # — Status
    status = result.get("status", "unknown")
    if status == "success":
        _kv("Status", f"{C.GREEN}✅ SUCCESS{C.RESET}")
    else:
        _kv("Status", f"{C.RED}❌ {status.upper()}{C.RESET}")

    # — Validation errors
    errors = result.get("validation_errors", [])
    if errors:
        _kv("Validation", f"{C.RED}FAILED ({len(errors)} error(s)){C.RESET}")
        for err in errors:
            print(f"  {' ' * 20} {C.RED}• {err}{C.RESET}")
    else:
        _kv("Validation", f"{C.GREEN}Passed{C.RESET}")

    # — Duplicate check
    is_dup = result.get("is_duplicate", False)
    dup_match = result.get("duplicate_match")
    if is_dup and dup_match:
        _kv("Duplicate", f"{C.YELLOW}⚠  DUPLICATE DETECTED{C.RESET}")
        _kv("  ↳ Matched", f"{dup_match['matched_vendor']} — {dup_match['matched_product']}", C.DIM)
        _kv("  ↳ Similarity", f"{dup_match['similarity_score'] * 100:.1f}%", C.DIM)
    else:
        _kv("Duplicate", f"{C.GREEN}No duplicates found{C.RESET}")

    # — AI Analysis
    ai = result.get("ai_analysis")
    if ai:
        print(f"\n  {C.BOLD}{C.CYAN}▸ AI ANALYSIS{C.RESET}")
        print(f"  {C.DIM}{'·' * 50}{C.RESET}")
        _kv("Category", f"{C.CYAN}{ai.get('category', '—')}{C.RESET}")

        risk = ai.get("risk_flag", False)
        if risk:
            _kv("Risk Flag", f"{C.RED}🚩 HIGH RISK{C.RESET}")
        else:
            _kv("Risk Flag", f"{C.GREEN}✅ Normal{C.RESET}")

        _kv("Summary", f"{C.ITALIC}{ai.get('summary', '—')}{C.RESET}")


def _footer():
    """Print the footer bar."""
    w = 72
    print(f"\n{C.CYAN}{C.BOLD}{'━' * w}")
    print(f"{'':>4}✅  All scenarios processed — demonstration complete.")
    print(f"{'━' * w}{C.RESET}\n")


# ─── Scenario Definitions ────────────────────────────────────────────────────

SCENARIOS = [
    {
        "title": "SCENARIO 1 — Standard Valid Request",
        "emoji": "📦",
        "colour": C.GREEN,
        "payload": {
            "request_title": "Developer Mouse",
            "vendor_name": "Logitech",
            "product_name": "MX Master 3S",
            "estimated_cost": 8500,
            "requested_by": "Ishaan Sanjeev Vivrekar",
        },
    },
    {
        "title": "SCENARIO 2 — Duplicate Request",
        "emoji": "🔁",
        "colour": C.YELLOW,
        "payload": {
            "request_title": "New Work Laptop",
            "vendor_name": "Dell",
            "product_name": "Dell Latitude 5450",
            "estimated_cost": 86000,
            "requested_by": "Tanishq Gideon Trevor Pinto",
        },
    },
    {
        "title": "SCENARIO 3 — Bad / Corrupted Data",
        "emoji": "💀",
        "colour": C.RED,
        "payload": {
            "request_title": "",
            "vendor_name": "asdfghjkl",
            "product_name": "",
            "estimated_cost": -500,
            "requested_by": "",
        },
    },
]


# ─── Main ────────────────────────────────────────────────────────────────────

async def main():
    # Enable UTF-8 output and ANSI escape processing on Windows
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        # Force stdout to UTF-8 so Unicode box-drawing chars & emojis render
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    _header_banner()

    for i, scenario in enumerate(SCENARIOS, start=1):
        _section_divider(scenario["title"], scenario["emoji"], scenario["colour"])
        _print_input_payload(scenario["payload"])

        print(f"\n  {C.DIM}⏳ Processing via Gemini API...{C.RESET}")
        result = await analyze_request(scenario["payload"])

        _print_agent_output(result)

    _footer()


if __name__ == "__main__":
    asyncio.run(main())