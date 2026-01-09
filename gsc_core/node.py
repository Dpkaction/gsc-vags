import threading
from typing import Any, Dict

from flask import Flask, jsonify, request

from . import config
from .blockchain import Blockchain
from .wallet import create_wallet

app = Flask(__name__)
blockchain = Blockchain()


@app.get("/info")
def info() -> Any:
    tip = blockchain.tip
    return jsonify(
        {
            "coin_name": config.COIN_NAME,
            "ticker": config.COIN_TICKER,
            "height": blockchain.height,
            "best_hash": tip.hash(),
            "difficulty_leading_zeros": config.DIFFICULTY_LEADING_ZEROS,
        }
    )


@app.get("/balance/<address>")
def balance(address: str) -> Any:
    bal = blockchain.utxos.balance(address)
    return jsonify({"address": address, "balance": bal})


@app.post("/mine")
def mine() -> Any:
    data: Dict[str, Any] = request.get_json(force=True, silent=True) or {}
    address = data.get("address")
    if not address:
        return jsonify({"error": "Missing address"}), 400
    block = blockchain.mine_block_to_address(address)
    return jsonify({"mined_block": block.to_dict()})


@app.post("/create_wallet")
def api_create_wallet() -> Any:
    wallet = create_wallet()
    return jsonify(
        {
            "address": wallet.address,
            "private_key_b64": wallet.private_key.hex(),
            "public_key_hex": wallet.public_key.hex(),
        }
    )


def run_node() -> None:
    app.run(host=config.NODE_HOST, port=config.NODE_PORT, debug=False, threaded=True)


if __name__ == "__main__":
    # For convenience when directly running `python -m gsc_core.node`
    run_node()


