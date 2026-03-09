# stcli

An agent-first Stripe CLI that wraps the Stripe API and outputs clean JSON. Designed to be piped into `jq` or used directly by AI agents.

## Features

- Clean JSON on stdout, JSON errors on stderr
- Human-friendly date filters (`7d`, `30d`, `today`, `YYYY-MM-DD`)
- Field selection to trim output to only what you need
- Zero external dependencies — pure Python standard library
- Automatic auth via environment variable or config file

## Installation

```bash
pip install -e .
```

## Authentication

stcli resolves your Stripe API key automatically in this order:

1. `STRIPE_API_KEY` environment variable
2. `~/.stcli/config` file (set via `stcli configure`)

If neither is set, stcli exits with code `1` and instructions.

```bash
# Set API key via CLI
stcli configure --api-key sk_test_...

# View current config (key is masked)
stcli configure --show

# Or use an environment variable
export STRIPE_API_KEY=sk_test_...
```

## Commands

### Balance

```bash
# Get full balance
stcli balance get

# Get only available balance
stcli balance get --fields available

# Get available and pending
stcli balance get --fields available,pending
```

### Customers

```bash
# List customers (default: 10)
stcli customers list

# List with specific fields
stcli customers list --fields id,email,name,created

# List more customers
stcli customers list --limit 50

# Filter by email (exact match)
stcli customers list --email user@example.com

# Get a single customer
stcli customers get cus_abc123

# Get customer with specific fields
stcli customers get cus_abc123 --fields id,email,name,phone

# Search using Stripe query syntax
stcli customers search "email:'user@example.com'"
stcli customers search "name:'John Smith'" --fields id,email,name
```

### Charges

```bash
# List recent charges
stcli charges list

# List with key fields only
stcli charges list --fields id,amount_formatted,status,customer

# Filter by date range
stcli charges list --since 30d
stcli charges list --since 2026-01-01 --until 2026-02-01

# Filter by status
stcli charges list --since 7d --status failed
stcli charges list --since 30d --status succeeded --limit 100

# Filter by customer
stcli charges list --customer cus_abc123 --since 90d

# Get a single charge
stcli charges get ch_abc123
stcli charges get ch_abc123 --fields id,amount_formatted,status,failure_message
```

## Date Formats

All `--since` and `--until` flags accept:

| Value        | Meaning                  |
|--------------|--------------------------|
| `7d`         | 7 days ago               |
| `30d`        | 30 days ago              |
| `90d`        | 90 days ago              |
| `today`      | Midnight UTC today       |
| `2026-01-01` | Specific date (YYYY-MM-DD) |

## Output

- **stdout** — JSON data (pipe to `jq`)
- **stderr** — JSON error `{"error": "...", "hint": "..."}`
- **exit 0** — success
- **exit 1** — failure

## jq Recipes

```bash
# Count failed charges in the last 7 days
stcli charges list --since 7d --status failed --limit 100 --fields id \
  | jq 'length'

# Total revenue from succeeded charges last 30 days (dollars)
stcli charges list --since 30d --status succeeded --limit 100 --fields amount \
  | jq '[.[].amount] | add | . / 100'

# List all customer emails
stcli customers list --limit 100 --fields email \
  | jq '[.[].email]'

# Show failed charges with reasons
stcli charges list --since 30d --status failed --fields id,amount_formatted,failure_message \
  | jq '.[] | {id, amount_formatted, failure_message}'

# Get available balance as formatted string
stcli balance get --fields available \
  | jq '.available[0].amount_formatted'
```

## Project Structure

```
stcli/
├── main.py          # Entry point and CLI setup
├── auth.py          # API key resolution and config management
├── client.py        # Stripe REST API client
├── formatting.py    # Date parsing, amount formatting, field selection
└── commands/
    ├── balance.py   # stcli balance
    ├── customers.py # stcli customers
    ├── charges.py   # stcli charges
    └── configure.py # stcli configure
```

## Notes

- `--limit` max is `100` per request (Stripe API hard limit)
- `amount` is always in the smallest currency unit (cents for USD) — use `amount_formatted` for display
- Customer search uses Stripe query syntax — wrap values in single quotes: `"email:'x@y.com'"`
- All dates are interpreted as UTC midnight
- `--status failed` filters only charges with `status: failed`, not disputed or refunded charges
