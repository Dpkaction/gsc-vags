import base64
import hashlib
from dataclasses import dataclass

from ecdsa import SECP256k1, SigningKey


def _hash160(data: bytes) -> bytes:
    """RIPEMD160(SHA256(data)) style hash (simplified)."""
    sha = hashlib.sha256(data).digest()
    ripe = hashlib.new("ripemd160", sha).digest()
    return ripe


def _base58_encode(data: bytes) -> str:
    """
    Very small base58 encoder for demo purposes.
    """
    alphabet = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(data, "big")
    enc = b""
    while num > 0:
        num, rem = divmod(num, 58)
        enc = alphabet[rem:rem + 1] + enc
    # Leading zeros
    pad = 0
    for b in data:
        if b == 0:
            pad += 1
        else:
            break
    return (alphabet[0:1] * pad + enc).decode()


@dataclass
class Wallet:
    private_key: bytes
    public_key: bytes
    address: str


def create_wallet() -> Wallet:
    """
    Generate a new ECDSA keypair and derive a P2PKH-style address.
    """
    sk = SigningKey.generate(curve=SECP256k1)
    vk = sk.verifying_key
    pub_bytes = b"\x04" + vk.to_string()  # uncompressed
    h160 = _hash160(pub_bytes)
    # Version byte 0x00 for simplicity (like Bitcoin mainnet P2PKH)
    payload = b"\x00" + h160
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    addr_bytes = payload + checksum
    address = _base58_encode(addr_bytes)
    return Wallet(private_key=sk.to_string(), public_key=pub_bytes, address=address)


def export_wallet(wallet: Wallet) -> str:
    """
    Export a wallet to a simple base64 string (insecure, demo only).
    """
    data = wallet.private_key + wallet.public_key
    return base64.b64encode(data).decode()


def import_wallet(encoded: str) -> Wallet:
    raw = base64.b64decode(encoded.encode())
    sk_bytes = raw[:32]
    pub_bytes = raw[32:]
    sk = SigningKey.from_string(sk_bytes, curve=SECP256k1)
    vk = sk.verifying_key
    # Derive address again
    h160 = _hash160(pub_bytes)
    payload = b"\x00" + h160
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    addr_bytes = payload + checksum
    address = _base58_encode(addr_bytes)
    return Wallet(private_key=sk.to_string(), public_key=pub_bytes, address=address)


