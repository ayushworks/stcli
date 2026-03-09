from stcli.auth import get_api_key
from stcli.client import StripeClient, StripeAPIError
from stcli.formatting import pick_fields, output, error


def cmd_balance_get(args):
    # Step 1: resolve auth
    api_key = get_api_key()

    # Step 2: build client
    client = StripeClient(api_key)

    # Step 3: call the API
    try:
        response = client.get_balance()
    except StripeAPIError as e:
        error(str(e.message), hint=f"HTTP {e.status_code}" if e.status_code else None)

    # Step 4: enrich amounts in available and pending arrays
    for entry in response.get("available", []):
        if "amount" in entry and "currency" in entry:
            from stcli.formatting import format_amount
            entry["amount_formatted"] = format_amount(entry["amount"], entry["currency"])

    for entry in response.get("pending", []):
        if "amount" in entry and "currency" in entry:
            from stcli.formatting import format_amount
            entry["amount_formatted"] = format_amount(entry["amount"], entry["currency"])

    # Step 5: apply --fields if requested, then output
    result = pick_fields(response, args.fields)
    output(result)


def register(subparsers):
    # stcli balance
    parser_balance = subparsers.add_parser(
        "balance",
        help="Retrieve account balance"
    )
    balance_sub = parser_balance.add_subparsers(dest="balance_command")
    balance_sub.required = True

    # stcli balance get
    parser_get = balance_sub.add_parser(
        "get",
        help="Get current available and pending balance"
    )
    parser_get.add_argument(
        "--fields",
        metavar="FIELDS",
        help="Comma-separated fields to return e.g. available,pending",
        default=None,
    )
    parser_get.set_defaults(func=cmd_balance_get)