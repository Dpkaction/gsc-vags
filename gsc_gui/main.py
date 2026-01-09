import json
import threading
import webbrowser
from tkinter import BOTH, Button, END, Frame, Label, StringVar, Text, Tk

import requests

from gsc_core import config
from gsc_core.wallet import create_wallet


NODE_URL = f"http://{config.NODE_HOST}:{config.NODE_PORT}"


class GSCGui(Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("GSC Coin Core")
        self.geometry("600x400")

        self.info_var = StringVar(value="Node status: unknown")
        self.address_var = StringVar(value="No wallet yet")
        self.balance_var = StringVar(value="Balance: 0 GSC")

        top = Frame(self)
        top.pack(fill=BOTH, padx=10, pady=10)

        Label(top, textvariable=self.info_var).pack(anchor="w")
        Label(top, textvariable=self.address_var).pack(anchor="w", pady=(5, 0))
        Label(top, textvariable=self.balance_var).pack(anchor="w")

        btn_frame = Frame(self)
        btn_frame.pack(fill=BOTH, padx=10, pady=10)

        Button(btn_frame, text="Refresh Node Info", command=self.refresh_info).pack(
            side="left", padx=5
        )
        Button(btn_frame, text="Create Wallet", command=self.create_wallet).pack(
            side="left", padx=5
        )
        Button(btn_frame, text="Mine Block to My Address", command=self.mine_block).pack(
            side="left", padx=5
        )

        Button(
            self,
            text="Download GSC Core (.exe)",
            command=self.open_download_page,
            fg="blue",
        ).pack(pady=(0, 5))

        self.log = Text(self, height=10)
        self.log.pack(fill=BOTH, expand=True, padx=10, pady=(0, 10))

        self.refresh_info_async()

    def log_line(self, text: str) -> None:
        self.log.insert(END, text + "\n")
        self.log.see(END)

    def open_download_page(self) -> None:
        """
        Placeholder: open a URL where you will host your GSC-Core.exe.
        Replace with your real download page.
        """
        webbrowser.open("https://example.com/gsc-core-download")

    def refresh_info_async(self) -> None:
        threading.Thread(target=self.refresh_info, daemon=True).start()

    def refresh_info(self) -> None:
        try:
            resp = requests.get(f"{NODE_URL}/info", timeout=3)
            data = resp.json()
            self.info_var.set(
                f"Node: {data['coin_name']} ({data['ticker']}) | "
                f"Height: {data['height']} | Difficulty: {data['difficulty_leading_zeros']}"
            )
        except Exception as e:  # noqa: BLE001
            self.info_var.set("Node status: offline")
            self.log_line(f"Error contacting node: {e}")

        # Refresh balance if we have an address
        addr = self.address_var.get().replace("Address: ", "")
        if addr and addr != "No wallet yet":
            self.refresh_balance(addr)

    def refresh_balance(self, address: str) -> None:
        try:
            resp = requests.get(f"{NODE_URL}/balance/{address}", timeout=3)
            data = resp.json()
            # Convert from smallest unit to GSC
            bal_gsc = data["balance"] / 10**8
            self.balance_var.set(f"Balance: {bal_gsc} GSC")
        except Exception as e:  # noqa: BLE001
            self.log_line(f"Error getting balance: {e}")

    def create_wallet(self) -> None:
        wallet = create_wallet()
        self.address_var.set(f"Address: {wallet.address}")
        self.balance_var.set("Balance: 0 GSC")
        self.log_line("New wallet created:")
        self.log_line(f"  Address: {wallet.address}")
        self.log_line(f"  Private key (hex, DO NOT SHARE): {wallet.private_key.hex()}")

    def mine_block(self) -> None:
        addr_text = self.address_var.get()
        if not addr_text.startswith("Address: "):
            self.log_line("Create a wallet first.")
            return
        address = addr_text.replace("Address: ", "")
        if not address or address == "No wallet yet":
            self.log_line("Create a wallet first.")
            return

        def _mine() -> None:
            self.log_line("Mining block, please wait...")
            try:
                resp = requests.post(
                    f"{NODE_URL}/mine", json={"address": address}, timeout=20
                )
                data = resp.json()
                self.log_line("Mined block:")
                self.log_line(json.dumps(data, indent=2))
                self.refresh_balance(address)
            except Exception as e:  # noqa: BLE001
                self.log_line(f"Error mining block: {e}")

        threading.Thread(target=_mine, daemon=True).start()


def main() -> None:
    app = GSCGui()
    app.mainloop()


if __name__ == "__main__":
    main()


