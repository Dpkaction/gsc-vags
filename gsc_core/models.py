import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional


def sha256d(data: bytes) -> str:
    """Double SHA-256, like Bitcoin."""
    return hashlib.sha256(hashlib.sha256(data).digest()).hexdigest()


@dataclass
class TxOutput:
    value: int  # in smallest units, e.g. satoshi-style
    address: str  # simple string address


@dataclass
class TxInput:
    txid: str
    index: int
    signature: str = ""  # placeholder; not enforced in this minimal demo


@dataclass
class Transaction:
    inputs: List[TxInput]
    outputs: List[TxOutput]
    timestamp: float = field(default_factory=lambda: time.time())

    def to_dict(self) -> Dict:
        return {
            "inputs": [vars(i) for i in self.inputs],
            "outputs": [vars(o) for o in self.outputs],
            "timestamp": self.timestamp,
        }

    def txid(self) -> str:
        encoded = json.dumps(self.to_dict(), sort_keys=True).encode()
        return sha256d(encoded)


@dataclass
class Block:
    index: int
    prev_hash: str
    timestamp: float
    nonce: int
    transactions: List[Transaction]

    def header_dict(self) -> Dict:
        return {
            "index": self.index,
            "prev_hash": self.prev_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "merkle_root": self.merkle_root(),
        }

    def merkle_root(self) -> str:
        # For simplicity, just hash the concatenation of txids
        if not self.transactions:
            return sha256d(b"")
        concat = "".join(tx.txid() for tx in self.transactions).encode()
        return sha256d(concat)

    def hash(self) -> str:
        header_json = json.dumps(self.header_dict(), sort_keys=True).encode()
        return sha256d(header_json)

    def to_dict(self) -> Dict:
        return {
            "index": self.index,
            "prev_hash": self.prev_hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce,
            "hash": self.hash(),
            "transactions": [tx.to_dict() for tx in self.transactions],
        }


class UTXOSet:
    """
    Very small in-memory UTXO set.
    Key: (txid, index) -> TxOutput
    """

    def __init__(self) -> None:
        self.utxos: Dict[str, TxOutput] = {}

    @staticmethod
    def _key(txid: str, index: int) -> str:
        return f"{txid}:{index}"

    def add_output(self, txid: str, index: int, output: TxOutput) -> None:
        self.utxos[self._key(txid, index)] = output

    def spend_output(self, txid: str, index: int) -> None:
        self.utxos.pop(self._key(txid, index), None)

    def balance(self, address: str) -> int:
        return sum(o.value for o in self.utxos.values() if o.address == address)

    def snapshot(self) -> Dict[str, Dict]:
        return {k: {"value": v.value, "address": v.address} for k, v in self.utxos.items()}


