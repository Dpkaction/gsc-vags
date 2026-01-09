## GSC Coin - Minimal Bitcoin-Style Fork (Educational)

GSC Coin is a **minimal, from-scratch Bitcoin-style blockchain** implementation created for learning and experimentation.  
It is **not** a direct fork of the C++ Bitcoin Core codebase, but it follows similar concepts:

- **UTXO-based ledger**
- **Proof-of-Work mining** with configurable difficulty
- **Genesis block** hard-coded for GSC Coin
- **Simple wallet** for key generation and balance tracking
- **Lightweight desktop-style GUI** (Python + Tkinter) that can be packaged as a **Windows `.exe`**

This project is intentionally much simpler than real Bitcoin Core. It is **not production-ready**, not secure for real value, and should only be used for testing and education.

---

### 1. Project Structure

- **`gsc_core/`** – Core blockchain, PoW, wallet, and HTTP node
  - `config.py` – Coin parameters (name, symbol, difficulty, ports)
  - `models.py` – Block, transaction, and UTXO models
  - `pow.py` – Proof-of-Work logic (difficulty based on leading zeros)
  - `blockchain.py` – In-memory blockchain, genesis block, validation
  - `wallet.py` – Key generation, address derivation, signing
  - `node.py` – Simple HTTP API node (Flask) for chain, wallet, mining
- **`gsc_wallet_cli.py`** – Basic CLI wallet that talks to the node
- **`gsc_gui/`**
  - `main.py` – Tkinter GUI which can be packaged as `.exe`
- **`requirements.txt`** – Python dependencies

---

### 2. Coin Parameters (GSC Coin)

Configured in `gsc_core/config.py`:

- **Coin name**: `GSC Coin`
- **Ticker symbol**: `GSC`
- **Genesis block**: Generated at startup with hard-coded data
- **Initial difficulty**: `2` (meaning hash must start with `"00"` in hex)
- **Block reward**: `50 GSC` (constant for demo)
- **Default node port**: `18444` (similar to Bitcoin regtest style)

You can change these in `gsc_core/config.py` and restart the node to create a different chain (new genesis).

---

### 3. Quick Start (Windows / Python)

1. **Install Python 3.10+** and ensure `python` and `pip` are in `PATH`.

2. **Create and activate a virtual environment (recommended)**:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Run the GSC node (HTTP API + in-memory chain)**:

```bash
python -m gsc_core.node
```

The node will:
- Create the **GSC genesis block** on first run.
- Start an HTTP server on `http://127.0.0.1:18444`.

---

### 4. Using the CLI Wallet

In a separate terminal (same virtualenv activated):

```bash
python gsc_wallet_cli.py create-wallet
python gsc_wallet_cli.py balance --address YOUR_ADDRESS_HERE
python gsc_wallet_cli.py mine --address YOUR_ADDRESS_HERE
```

Basic commands:

- **`create-wallet`** – Creates a new keypair and prints the GSC address.
- **`balance`** – Queries the node for UTXO balance of an address.
- **`mine`** – Asks the node to mine a new block paying the block reward to the given address.

---

### 5. GUI Desktop App (Packaged as `.exe`)

The GUI is a minimal Tkinter application that talks to the same HTTP node.

Run it directly in Python:

```bash
python -m gsc_gui.main
```

You will see:

- Network status and best height
- Button to **create a wallet**
- Button to **mine a block** for your address
- A fake **“Download GSC Core (.exe)”** button that opens a placeholder URL

#### Build Windows `.exe` with PyInstaller

1. Install PyInstaller:

```bash
pip install pyinstaller
```

2. Build the GUI `.exe`:

```bash
pyinstaller --onefile --windowed gsc_gui\main.py -n GSC-Core
```

This will create a standalone `GSC-Core.exe` in the `dist` folder, which you can distribute.  
Users just run `GSC-Core.exe` (with the node running) to interact with the GSC Coin network.

> If you want a single `.exe` that runs both node and GUI, you can embed node startup logic inside `gsc_gui/main.py`. For clarity, this template keeps them separate.

---

### 6. HTTP API Overview

Once the node is running (`python -m gsc_core.node`), main endpoints:

- `GET /info` – Basic chain info (height, best hash, difficulty)
- `GET /balance/<address>` – UTXO balance for an address
- `POST /mine` – Mine a block to a given address (`{"address": "GSC..."}`

You can extend this with:

- Transaction broadcasting
- Peer-to-peer gossip
- Persistent storage (right now the chain is in-memory)

---

### 7. Important Notes & Limitations

- **Not a real fork of `bitcoin/bitcoin` C++ code** – This is a clean, small Python implementation with similar ideas.
- **No real P2P networking** – Single-node, in-memory chain only.
- **Security is minimal** – No proper wallet encryption, fee handling, mempool, or consensus rules beyond basic PoW.
- **Do not use with real money** – Educational and prototype only.

You can continue to evolve this into a fuller GSC Coin implementation, or later port the logic into C++/Rust/Go if you want to get closer to true Bitcoin Core architecture.


