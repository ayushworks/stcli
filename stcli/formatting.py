import sys
import json
from datetime import datetime, timezone, timedelta


def parse_date(value: str) -> int:
    """Convert human-friendly date string to Unix timestamp (integer).

    Accepted formats:
        "7d"         →  7 days ago from now
        "30d"        →  30 days ago from now
        "today"      →  midnight UTC today
        "2026-01-01" →  midnight UTC on that date
    """
    value = value.strip().lower()

    # Relative: "7d", "30d", "90d" etc.
    if value.endswith("d") and value[:-1].isdigit():
        days = int(value[:-1])
        dt   = datetime.now(tz=timezone.utc) - timedelta(days=days)
        return int(dt.timestamp())

    # Keyword: "today"
    if value == "today":
        dt = datetime.now(tz=timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        return int(dt.timestamp())

    # Absolute: "2026-01-01"
    try:
        dt = datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    except ValueError:
        pass

    raise ValueError(
        f"Unrecognised date format: '{value}'. "
        "Use '7d', '30d', 'today', or 'YYYY-MM-DD'."
    )


def format_amount(amount: int, currency: str) -> str:
    """Convert Stripe's smallest-unit integer to a readable string.

    Examples:
        5000, "usd"  →  "$50.00"
        1999, "eur"  →  "€19.99"
         500, "gbp"  →  "£5.00"
    """
    symbols = {"usd": "$", "eur": "€", "gbp": "£", "cad": "CA$", "aud": "A$"}
    symbol  = symbols.get(currency.lower(), currency.upper() + " ")

    # Most currencies use 2 decimal places (divide by 100)
    # Zero-decimal currencies (JPY, KRW etc.) are already in whole units
    zero_decimal = {"jpy", "krw", "vnd", "clp", "gnf", "mga", "pyg", "rwf", "ugx", "xaf", "xof"}

    if currency.lower() in zero_decimal:
        return f"{symbol}{amount:,}"
    else:
        return f"{symbol}{amount / 100:,.2f}"


def pick_fields(data, fields: str):
    """Return only the requested fields from a dict or list of dicts.

    Supports dot notation for nested fields: "customer.email"

    Examples:
        pick_fields(charge, "id,amount,status")
        pick_fields(charges, "id,amount_formatted,customer.email")
    """
    if not fields:
        return data

    field_list = [f.strip() for f in fields.split(",")]

    def pick_one(obj: dict) -> dict:
        result = {}
        for field in field_list:
            if "." in field:
                # Dot notation: "customer.email" → obj["customer"]["email"]
                parts  = field.split(".", 1)
                parent = parts[0]
                child  = parts[1]
                if parent in obj and isinstance(obj[parent], dict):
                    result.setdefault(parent, {})[child] = obj[parent].get(child)
            else:
                if field in obj:
                    result[field] = obj[field]
        return result

    if isinstance(data, list):
        return [pick_one(item) for item in data]
    elif isinstance(data, dict):
        return pick_one(data)
    else:
        return data


def enrich_charge(charge: dict) -> dict:
    """Add amount_formatted to a charge object in-place."""
    if "amount" in charge and "currency" in charge:
        charge["amount_formatted"] = format_amount(
            charge["amount"], charge["currency"]
        )
    return charge


def output(data) -> None:
    """Print data as JSON to stdout."""
    print(json.dumps(data, indent=2))


def error(message: str, hint: str = None) -> None:
    """Print an error as JSON to stderr and exit with code 1."""
    err = {"error": message}
    if hint:
        err["hint"] = hint
    print(json.dumps(err), file=sys.stderr)
    sys.exit(1)