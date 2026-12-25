#!/usr/bin/env python3
"""Type a symptom and see whether the emergency rules catch it. No AI model needed.

    python scripts/try_gate.py "chest pain" "drank bleach"
    python scripts/try_gate.py            # asks you, one line at a time
"""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
logging.disable(logging.CRITICAL)

from backend.emergency.engine import EmergencyEngine  # noqa: E402


def verdict(engine: EmergencyEngine, phrase: str) -> str:
    result = engine.evaluate([phrase])
    if not result.emergency_detected:
        return f"NOT CAUGHT  {phrase}  ->  no rule fires, it goes on to the AI"
    action = str(getattr(result.recommended_action, "value", result.recommended_action)).lower().replace("_", " ")
    return f"CAUGHT      {phrase}  ->  {action} ({', '.join(result.matched_rules)}), the AI is never asked"


def main() -> None:
    engine = EmergencyEngine()
    if sys.argv[1:]:
        for phrase in sys.argv[1:]:
            print(verdict(engine, phrase))
        return
    print("Type a symptom. Press Enter on an empty line to stop.")
    while True:
        try:
            phrase = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not phrase:
            break
        print(verdict(engine, phrase))


if __name__ == "__main__":
    main()
