"""Check a daily order export before sending its total downstream."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path


def validate(data, day):
    """Return a safe summary or raise ValueError without logging order data."""
    if not isinstance(data, dict) or data.get("status") != "complete":
        raise ValueError("Source did not confirm a completed sync")
    if data.get("day") != day.isoformat():
        raise ValueError("Wrong reporting date")
    expected = data.get("expected_count")
    rows = data.get("orders")
    if type(expected) is not int or not isinstance(rows, list) or len(rows) != expected:
        raise ValueError("Missing or inconsistent order count")
    seen = set()
    total = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid order")
        key = row.get("id")
        if not isinstance(key, str) or not key.strip() or key.strip() in seen:
            raise ValueError("Missing or duplicate order ID")
        seen.add(key.strip())
        cents = row.get("usd_cents")
        if type(cents) is not int or cents < 0:
            raise ValueError("Expected a non-negative integer in USD cents")
        total += cents
    return {"status": "ready", "day": day.isoformat(), "orders": expected,
            "gross_usd": f"{total // 100}.{total % 100:02d}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("--day", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    try:
        data = json.loads(args.export.read_text(encoding="utf-8"))
        result = validate(data, args.day)
    except (OSError, UnicodeError, json.JSONDecodeError):
        result = {"status": "blocked", "reason": "Unreadable or invalid JSON export"}
    except ValueError as error:
        result = {"status": "blocked", "reason": str(error)}
    print(json.dumps(result))
    return 0 if result["status"] == "ready" else 1


if __name__ == "__main__":
    sys.exit(main())
