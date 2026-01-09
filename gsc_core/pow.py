from typing import Tuple

from .config import DIFFICULTY_LEADING_ZEROS
from .models import Block


def valid_pow(block: Block) -> bool:
    """Check if block hash satisfies difficulty (leading hex zeros)."""
    target_prefix = "0" * DIFFICULTY_LEADING_ZEROS
    return block.hash().startswith(target_prefix)


def mine_block(block: Block) -> Tuple[Block, int]:
    """
    Increment nonce until the block hash meets difficulty.
    Returns the mined block and number of attempts.
    """
    attempts = 0
    while True:
        attempts += 1
        if valid_pow(block):
            return block, attempts
        block.nonce += 1


