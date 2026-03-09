# stcli — Agent Skill File

stcli is an agent-first Stripe CLI. It wraps the Stripe API and outputs clean JSON.
Use it for all Stripe operations. Never call the Stripe API directly.

---

## Auth

No auth flags needed. stcli resolves the key automatically:
1. `STRIPE_API_KEY` environment variable (CI/agents)
2. `~/.stcli/config` file (local dev)

If neither is set, stcli exits with code 1 and instructions on stderr.

---

## Output rules

- stdout → JSON data (pipe this to jq)
- stderr → JSON error `{"error": "...", "hint": "..."}` 
- exit 0 → success
- exit 1 → failure

---

## Date formats

All `--since` and `--until` flags accept:

```
7d            7 days ago
30d           30 days ago
90d           90 days ago
today         midnight UTC today
2026-01-01    specific date (YYYY-MM-DD)
```

---

## Balance

```bash
# Get full balance
stcli balance get

# Get only available balance
stcli balance get --fields available

# Get available and pending
stcli balance get --fields available,pending
```

**Useful fields:** `available`, `pending`

Each entry in available/pending contains:
- `amount` — raw integer (cents)
- `amount_formatted` — e.g. "$1,023.45"
- `currency` — e.g. "usd"

---

## Customers

```bash
# List 10 customers
stcli customers list

# List with specific fields
stcli customers list --fields id,email,name,created

# List more customers
stcli customers list --limit 50 --fields id,email,name

# Filter by email (exact match)
stcli customers list --email user@example.com

# Get a single customer
stcli customers get cus_abc123

# Get customer with specific fields
stcli customers get cus_abc123 --fields id,email,name,created,phone

# Search by email (Stripe query syntax)
stcli customers search "email:'user@example.com'"

# Search by name
stcli customers search "name:'John Smith'"

# Search with field filter
stcli customers search "email:'user@example.com'" --fields id,email,name
```

**Useful fields:** `id`, `email`, `name`, `phone`, `created`, `description`, `metadata`

---

## Charges

```bash
# List recent charges
stcli charges list

# List with key fields only
stcli charges list --fields id,amount_formatted,status,customer

# List failed charges last 7 days
stcli charges list --since 7d --status failed

# List succeeded charges last 30 days
stcli charges list --since 30d --status succeeded --limit 100

# List charges for a specific customer
stcli charges list --customer cus_abc123 --since 90d

# List charges in a date range
stcli charges list --since 2026-01-01 --until 2026-02-01

# Get a single charge
stcli charges get ch_abc123

# Get charge with specific fields
stcli charges get ch_abc123 --fields id,amount_formatted,status,customer,description
```

**Useful fields:** `id`, `amount`, `amount_formatted`, `currency`, `status`, `customer`, `description`, `created`, `failure_message`, `payment_method_details`

**Status values:** `succeeded`, `pending`, `failed`

---

## Configure

```bash
# Set API key
stcli configure --api-key sk_test_...

# View current config (masked)
stcli configure --show
```

---

## jq Recipes

Use these pipelines for aggregations. Always pipe stcli output directly.

```bash
# Count failed charges last 7 days
stcli charges list --since 7d --status failed --limit 100 --fields id \
  | jq 'length'

# Total revenue from succeeded charges last 30 days (in cents)
stcli charges list --since 30d --status succeeded --limit 100 --fields amount \
  | jq '[.[].amount] | add'

# Total revenue formatted (divide cents by 100)
stcli charges list --since 30d --status succeeded --limit 100 --fields amount \
  | jq '[.[].amount] | add | . / 100'

# List just customer emails from a search
stcli customers list --limit 50 --fields email \
  | jq '[.[].email]'

# Find all failed charges and show amount + reason
stcli charges list --since 30d --status failed --fields id,amount_formatted,failure_message \
  | jq '.[] | {id, amount_formatted, failure_message}'

# Get available balance as a number
stcli balance get --fields available \
  | jq '.available[0].amount_formatted'
```

---

## Common agent workflows

**"How much revenue did we make last month?"**
```bash
stcli charges list --since 30d --status succeeded --limit 100 --fields amount \
  | jq '[.[].amount] | add | . / 100'
```

**"How many charges failed this week?"**
```bash
stcli charges list --since 7d --status failed --limit 100 --fields id \
  | jq 'length'
```

**"Find the customer with this email"**
```bash
stcli customers search "email:'user@example.com'" --fields id,email,name
```

**"What is our current balance?"**
```bash
stcli balance get --fields available
```

**"Show me all charges for customer X"**
```bash
stcli charges list --customer cus_abc123 --since 90d \
  --fields id,amount_formatted,status,created
```

**"Did this customer's charge succeed?"**
```bash
stcli charges list --customer cus_abc123 --since 7d \
  --fields id,amount_formatted,status | jq '.[] | select(.status == "succeeded")'
```

---

## Limits and gotchas

- `--limit` max is 100 per request — Stripe API hard limit
- `--status failed` only returns charges with `status: failed` — not disputed or refunded
- Customer search uses Stripe query syntax — wrap values in single quotes inside double quotes: `"email:'x@y.com'"`
- `amount` is always in smallest currency unit (cents for USD) — use `amount_formatted` for display
- All dates are interpreted as UTC midnight