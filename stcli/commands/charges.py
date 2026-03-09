from stcli.auth import get_api_key
from stcli.client import StripeClient, StripeAPIError
from stcli.formatting import parse_date, enrich_charge, pick_fields, output, error


def cmd_charges_list(args):
    api_key = get_api_key()
    client  = StripeClient(api_key)

    # Parse human-friendly dates into Unix timestamps
    created_gte = None
    created_lte = None

    if args.since:
        try:
            created_gte = parse_date(args.since)
        except ValueError as e:
            error(str(e), hint="Use '7d', '30d', 'today', or 'YYYY-MM-DD'")

    if args.until:
        try:
            created_lte = parse_date(args.until)
        except ValueError as e:
            error(str(e), hint="Use '7d', '30d', 'today', or 'YYYY-MM-DD'")

    try:
        response = client.list_charges(
            limit=args.limit,
            customer=args.customer,
            created_gte=created_gte,
            created_lte=created_lte,
            status=args.status,
        )
    except StripeAPIError as e:
        error(e.message, hint=f"HTTP {e.status_code}" if e.status_code else None)

    # Enrich every charge with amount_formatted
    charges = response.get("data", [])
    charges = [enrich_charge(c) for c in charges]

    result = pick_fields(charges, args.fields)
    output(result)


def cmd_charges_get(args):
    api_key = get_api_key()
    client  = StripeClient(api_key)

    try:
        charge = client.get_charge(args.charge_id)
    except StripeAPIError as e:
        error(e.message, hint=f"HTTP {e.status_code}" if e.status_code else None)

    enrich_charge(charge)
    result = pick_fields(charge, args.fields)
    output(result)


def register(subparsers):
    # stcli charges
    parser_charges = subparsers.add_parser(
        "charges",
        help="Query and inspect charges"
    )
    charges_sub = parser_charges.add_subparsers(dest="charges_command")
    charges_sub.required = True

    # stcli charges list
    parser_list = charges_sub.add_parser(
        "list",
        help="List charges with optional filters"
    )
    parser_list.add_argument("--limit",    type=int, default=10,  metavar="N",           help="Number of charges to return (default: 10, max: 100)")
    parser_list.add_argument("--since",    default=None,          metavar="DATE",        help="Return charges created after this date e.g. 7d, 30d, today, 2026-01-01")
    parser_list.add_argument("--until",    default=None,          metavar="DATE",        help="Return charges created before this date e.g. today, 2026-02-01")
    parser_list.add_argument("--status",   default=None,          metavar="STATUS",      help="Filter by status: succeeded, pending, failed")
    parser_list.add_argument("--customer", default=None,          metavar="CUSTOMER_ID", help="Filter by customer ID e.g. cus_abc123")
    parser_list.add_argument("--fields",   default=None,          metavar="FIELDS",      help="Comma-separated fields e.g. id,amount_formatted,status,customer")
    parser_list.set_defaults(func=cmd_charges_list)

    # stcli charges get <charge_id>
    parser_get = charges_sub.add_parser(
        "get",
        help="Get a single charge by ID"
    )
    parser_get.add_argument("charge_id",            metavar="CHARGE_ID", help="Charge ID e.g. ch_abc123")
    parser_get.add_argument("--fields", default=None, metavar="FIELDS",  help="Comma-separated fields e.g. id,amount_formatted,status,customer")
    parser_get.set_defaults(func=cmd_charges_get)