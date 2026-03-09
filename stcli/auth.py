import os
from pathlib import Path
import json
import sys

CONFIG_DIR = Path("~/.stcli").expanduser()
CONFIG_FILE = Path("~/.stcli/config").expanduser()

def get_api_key() -> str:
    key = os.environ.get('STRIPE_API_KEY')
    if key:
        return key.strip()

    if CONFIG_FILE.exists():
        try:
            config = json.loads(CONFIG_FILE.read_text())
            key = config.get("api_key")
            if key:
                return key.strip()
        except (json.decoder.JSONDecodeError, OSError):
            pass

    print("Error: No Stripe API key found.", file=sys.stderr)
    print("Run: stcli configure --api-key sk_test_...", file=sys.stderr)
    print("Or:  export STRIPE_API_KEY=sk_test_...", file=sys.stderr)
    sys.exit(1)

def save_api_key(api_key: str) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    config = {"api_key": api_key.strip()}
    CONFIG_FILE.write_text(json.dumps(config, indent=2))
    CONFIG_FILE.chmod(0o600)

    print(f"API key saved to {CONFIG_FILE}", file=sys.stderr)

def show_config() -> None:
    print(f"Config file: {CONFIG_FILE}")

    if not CONFIG_FILE.exists():
        print("Status: not configured")
        print("Hint:   run 'stcli configure --api-key sk_test_...' to set a key")
        return

    try:
        config = json.loads(CONFIG_FILE.read_text())
    except (json.JSONDecodeError, OSError) as e:
        print(f"Status: config file unreadable ({e})")
        return

    key = config.get("api_key", "")
    if key:
        masked = key[:8] + ("•" * 16) + key[-4:]
        print(f"API key: {masked}")
    else:
        print("API key: not set")

    env_key = os.environ.get("STRIPE_API_KEY")
    if env_key:
        masked_env = env_key[:8] + ("•" * 16) + env_key[-4:]
        print(f"Env var: {masked_env} (this takes priority over config file)")