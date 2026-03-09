from stcli.auth import save_api_key, show_config
from stcli.formatting import error


def cmd_configure(args):
    if args.show:
        show_config()
        return

    if args.api_key:
        # Basic key format validation before saving
        key = args.api_key.strip()
        if not (key.startswith("sk_test_") or key.startswith("sk_live_")):
            error(
                "Invalid API key format.",
                hint="Stripe keys start with 'sk_test_' or 'sk_live_'"
            )
        save_api_key(key)
        return

    # Neither --api-key nor --show was passed
    error(
        "No action specified.",
        hint="Use --api-key to set a key, or --show to view current config"
    )


def register(subparsers):
    parser_configure = subparsers.add_parser(
        "configure",
        help="Configure stcli credentials"
    )
    parser_configure.add_argument(
        "--api-key",
        dest="api_key",
        metavar="KEY",
        default=None,
        help="Set your Stripe API key e.g. sk_test_..."
    )
    parser_configure.add_argument(
        "--show",
        action="store_true",
        default=False,
        help="Show current configuration"
    )
    parser_configure.set_defaults(func=cmd_configure)