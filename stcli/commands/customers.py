from stcli.auth import get_api_key
from stcli.client import StripeClient, StripeAPIError
from stcli.formatting import pick_fields, output, error


def cmd_customers_list(args):
    api_key = get_api_key()
    client  = StripeClient(api_key)

    try:
        response = client.list_customers(
            limit=args.limit,
            email=args.email,
        )
    except StripeAPIError as e:
        error(e.message, hint=f"HTTP {e.status_code}" if e.status_code else None)

    # Stripe list responses wrap data in a "data" array
    customers = response.get("data", [])
    result    = pick_fields(customers, args.fields)
    output(result)


def cmd_customers_get(args):
    api_key = get_api_key()
    client  = StripeClient(api_key)

    try:
        customer = client.get_customer(args.customer_id)
    except StripeAPIError as e:
        error(e.message, hint=f"HTTP {e.status_code}" if e.status_code else None)

    result = pick_fields(customer, args.fields)
    output(result)


def cmd_customers_search(args):
    api_key = get_api_key()
    client  = StripeClient(api_key)

    try:
        response = client.search_customers(
            query=args.query,
            limit=args.limit,
        )
    except StripeAPIError as e:
        error(e.message, hint=f"HTTP {e.status_code}" if e.status_code else None)

    # Search responses also wrap results in "data"
    customers = response.get("data", [])
    result    = pick_fields(customers, args.fields)
    output(result)


def register(subparsers):
    # stcli customers
    parser_customers = subparsers.add_parser(
        "customers",
        help="Manage and query customers"
    )
    customers_sub = parser_customers.add_subparsers(dest="customers_command")
    customers_sub.required = True

    # stcli customers list
    parser_list = customers_sub.add_parser(
        "list",
        help="List customers"
    )
    parser_list.add_argument("--limit",  type=int, default=10,  metavar="N",      help="Number of customers to return (default: 10, max: 100)")
    parser_list.add_argument("--email",  default=None,          metavar="EMAIL",  help="Filter by exact email address")
    parser_list.add_argument("--fields", default=None,          metavar="FIELDS", help="Comma-separated fields e.g. id,email,name")
    parser_list.set_defaults(func=cmd_customers_list)

    # stcli customers get <customer_id>
    parser_get = customers_sub.add_parser(
        "get",
        help="Get a single customer by ID"
    )
    parser_get.add_argument("customer_id", metavar="CUSTOMER_ID", help="Customer ID e.g. cus_abc123")
    parser_get.add_argument("--fields", default=None, metavar="FIELDS",   help="Comma-separated fields e.g. id,email,name,created")
    parser_get.set_defaults(func=cmd_customers_get)

    # stcli customers search <query>
    parser_search = customers_sub.add_parser(
        "search",
        help="Search customers using Stripe query syntax"
    )
    parser_search.add_argument("query", metavar="QUERY",   help="Search query e.g. \"email:'user@example.com'\"")
    parser_search.add_argument("--limit", type=int, default=10, metavar="N",      help="Number of results to return (default: 10)")
    parser_search.add_argument("--fields", default=None,        metavar="FIELDS", help="Comma-separated fields e.g. id,email,name")
    parser_search.set_defaults(func=cmd_customers_search)