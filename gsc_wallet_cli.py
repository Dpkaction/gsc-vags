import argparse
import json
from typing import Any, Dict

import requests

from gsc_core import config
from gsc_core.wallet import create_wallet


NODE_URL = f"http://{config.NODE_HOST}:{config.NODE_PORT}"


def cmd_create_wallet() -> None:
    wallet = create_wallet()
    print("Created new GSC wallet:")
    print(f"Address: {wallet.address}")
    print(f"Private key (hex, DO NOT SHARE): {wallet.private_key.hex()}")


def cmd_balance(args: argparse.Namespace) -> None:
    url = f"{NODE_URL}/balance/{args.address}"
    resp = requests.get(url, timeout=5)
    data = resp.json()
    print(json.dumps(data, indent=2))


def cmd_mine(args: argparse.Namespace) -> None:
    url = f"{NODE_URL}/mine"
    payload: Dict[str, Any] = {"address": args.address}
    resp = requests.post(url, json=payload, timeout=10)
    data = resp.json()
    print(json.dumps(data, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="GSC Coin simple CLI wallet")
    sub = parser.add_subparsers(dest="command", required=True)

    sub_create = sub.add_parser("create-wallet", help="Create a new wallet")
    sub_create.set_defaults(func=lambda _args: cmd_create_wallet())

    sub_balance = sub.add_parser("balance", help="Check balance of an address")
    sub_balance.add_argument("--address", required=True)
    sub_balance.set_defaults(func=cmd_balance)

    sub_mine = sub.add_parser("mine", help="Mine a block paying reward to address")
    sub_mine.add_argument("--address", required=True)
    sub_mine.set_defaults(func=cmd_mine)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()


