import time
from typing import List

from . import config
from .models import Block, Transaction, TxInput, TxOutput, UTXOSet
from .pow import mine_block, valid_pow


class Blockchain:
    """
    Very small in-memory blockchain with a hard-coded GSC genesis block.
    """

    def __init__(self) -> None:
        self.chain: List[Block] = []
        self.utxos = UTXOSet()
        self._create_genesis_block()

    def _create_genesis_block(self) -> None:
        """
        Creates a simple genesis block with a coinbase transaction sending
        BLOCK_REWARD to a dummy address "GSC_GENESIS".
        """
        coinbase_tx = Transaction(
            inputs=[],
            outputs=[TxOutput(value=config.BLOCK_REWARD * 10**8, address="GSC_GENESIS")],
        )
        genesis = Block(
            index=0,
            prev_hash="0" * 64,
            timestamp=time.time(),
            nonce=0,
            transactions=[coinbase_tx],
        )
        mined_genesis, _ = mine_block(genesis)
        self.chain.append(mined_genesis)
        # Update UTXO set
        txid = coinbase_tx.txid()
        for idx, out in enumerate(coinbase_tx.outputs):
            self.utxos.add_output(txid, idx, out)

    @property
    def height(self) -> int:
        return len(self.chain) - 1

    @property
    def tip(self) -> Block:
        return self.chain[-1]

    def mine_block_to_address(self, address: str) -> Block:
        """
        Very simple miner: creates a single coinbase transaction to `address`
        and mines a block on top of current tip.
        """
        coinbase_tx = Transaction(
            inputs=[],
            outputs=[TxOutput(value=config.BLOCK_REWARD * 10**8, address=address)],
        )

        new_block = Block(
            index=self.tip.index + 1,
            prev_hash=self.tip.hash(),
            timestamp=time.time(),
            nonce=0,
            transactions=[coinbase_tx],
        )
        mined_block, _ = mine_block(new_block)
        self._add_block(mined_block)
        return mined_block

    def _add_block(self, block: Block) -> None:
        """
        Append a validated block and update the UTXO set. In this minimal
        implementation we only support coinbase transactions.
        """
        # Basic checks
        if block.index != self.tip.index + 1:
            raise ValueError("Invalid block index")
        if block.prev_hash != self.tip.hash():
            raise ValueError("Invalid prev_hash")
        if not valid_pow(block):
            raise ValueError("Invalid proof-of-work")

        # Coinbase only: add outputs to UTXO set
        for tx in block.transactions:
            txid = tx.txid()
            for idx, out in enumerate(tx.outputs):
                self.utxos.add_output(txid, idx, out)

        self.chain.append(block)


