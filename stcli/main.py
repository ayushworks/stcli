import argparse

from stcli.commands import customers, charges, configure, balance


def main():
    parser = argparse.ArgumentParser(
        prog="stcli",
        description="Agent-first Stripe CLI",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="stcli 0.1.0"
    )

    # Register all command modules
    subparsers = parser.add_subparsers(dest="command")
    subparsers.required = True

    balance.register(subparsers)
    customers.register(subparsers)
    charges.register(subparsers)
    configure.register(subparsers)

    # Parse args and dispatch to the right command function
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()