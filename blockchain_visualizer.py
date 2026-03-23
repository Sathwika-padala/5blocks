import hashlib
import json
import time
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ─────────────────────────────────────────────
#  BLOCKCHAIN CORE
# ─────────────────────────────────────────────

class Block:
    def __init__(self, index, data, previous_hash="0" * 64):
        self.index         = index
        self.timestamp     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data          = data
        self.previous_hash = previous_hash
        self.nonce         = 0
        self.hash          = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index":         self.index,
            "timestamp":     self.timestamp,
            "data":          self.data,
            "previous_hash": self.previous_hash,
            "nonce":         self.nonce,
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, difficulty=2):
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()

    def is_valid(self):
        return self.hash == self.calculate_hash()


class Blockchain:
    def __init__(self):
        self.chain      = []
        self.difficulty = 2
        genesis = Block(0, {"message": "Genesis Block", "amount": 0, "sender": "System", "receiver": "System"})
        genesis.mine_block(self.difficulty)
        self.chain.append(genesis)

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        new_block = Block(
            index         = len(self.chain),
            data          = data,
            previous_hash = self.get_latest_block().hash
        )
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.calculate_hash():
                return False, i
            if current.previous_hash != previous.hash:
                return False, i
        return True, -1

    def update_block_data(self, index, new_data):
        if 0 < index < len(self.chain):
            self.chain[index].data      = new_data
            self.chain[index].timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.chain[index].nonce     = 0
            self.chain[index].hash      = self.chain[index].calculate_hash()


# ─────────────────────────────────────────────
#  GUI APPLICATION
# ─────────────────────────────────────────────

class BlockchainGUI:

    # ── colours (light pastel theme) ─────────
    BG          = "#f5f0ff"
    BG2         = "#ede8ff"
    BG3         = "#e0d9ff"
    BORDER      = "#c4b5fd"
    ACCENT      = "#7c3aed"
    ACCENT2     = "#6d28d9"
    TEXT        = "#2e1065"
    TEXT2       = "#7c6fa0"
    DANGER      = "#dc2626"
    WARNING     = "#d97706"
    SUCCESS     = "#059669"
    VALID_COL   = "#059669"
    INVALID_COL = "#dc2626"

    def __init__(self, root):
        self.root       = root
        self.blockchain = Blockchain()
        self.root.title("⛓  Blockchain Visualizer — Live Hash Demo")
        self.root.configure(bg=self.BG)
        self.root.geometry("1300x800")
        self.root.resizable(True, True)
        self._build_ui()
        self._refresh_chain()

    def _build_ui(self):
        hdr = tk.Frame(self.root, bg=self.BG2, height=56)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="⛓  Blockchain Visualizer", font=("Courier", 16, "bold"),
                 bg=self.BG2, fg=self.ACCENT).pack(side="left", padx=20, pady=10)
        self.validity_label = tk.Label(hdr, text="✅  Chain Valid",
                                        font=("Courier", 11, "bold"),
                                        bg=self.BG2, fg=self.VALID_COL)
        self.validity_label.pack(side="right", padx=20)

        main = tk.PanedWindow(self.root, orient="horizontal", bg=self.BG, sashwidth=4)
        main.pack(fill="both", expand=True)

        left = tk.Frame(main, bg=self.BG2, width=320)
        main.add(left, minsize=280)
        self._build_form(left)

        right = tk.Frame(main, bg=self.BG)
        main.add(right, minsize=500)
        self._build_chain_view(right)

    def _build_form(self, parent):
        tk.Label(parent, text="ADD NEW BLOCK", font=("Courier", 11, "bold"),
                 bg=self.BG2, fg=self.ACCENT).pack(anchor="w", padx=16, pady=(16, 4))

        fields = [
            ("Sender",   "sender",   "Alice"),
            ("Receiver", "receiver", "Bob"),
            ("Amount",   "amount",   "0.5"),
            ("Message",  "message",  "Payment for work"),
        ]
        self.form_vars = {}
        for label, key, placeholder in fields:
            tk.Label(parent, text=label, font=("Courier", 9),
                     bg=self.BG2, fg=self.TEXT2).pack(anchor="w", padx=16, pady=(8, 2))
            var = tk.StringVar(value=placeholder)
            tk.Entry(parent, textvariable=var, font=("Courier", 10),
                     bg=self.BG3, fg=self.TEXT, insertbackground=self.ACCENT,
                     relief="flat", bd=6).pack(fill="x", padx=16)
            self.form_vars[key] = var

        tk.Button(parent, text="⛏  Mine & Add Block",
                  font=("Courier", 10, "bold"),
                  bg=self.ACCENT, fg="#ffffff",
                  activebackground=self.ACCENT2, activeforeground="#fff",
                  relief="flat", bd=0, pady=10, cursor="hand2",
                  command=self._add_block).pack(fill="x", padx=16, pady=16)

        tk.Frame(parent, bg=self.BORDER, height=1).pack(fill="x", padx=16)

        tk.Label(parent, text="TAMPER A BLOCK (Demo)", font=("Courier", 11, "bold"),
                 bg=self.BG2, fg=self.WARNING).pack(anchor="w", padx=16, pady=(16, 4))
        tk.Label(parent, text="Block Index", font=("Courier", 9),
                 bg=self.BG2, fg=self.TEXT2).pack(anchor="w", padx=16, pady=(4, 2))
        self.tamper_index = tk.IntVar(value=1)
        tk.Spinbox(parent, from_=1, to=100, textvariable=self.tamper_index,
                   font=("Courier", 10), bg=self.BG3, fg=self.TEXT,
                   buttonbackground=self.BG3, relief="flat", bd=6).pack(fill="x", padx=16)

        tk.Label(parent, text="New Message", font=("Courier", 9),
                 bg=self.BG2, fg=self.TEXT2).pack(anchor="w", padx=16, pady=(8, 2))
        self.tamper_msg = tk.StringVar(value="HACKED DATA!")
        tk.Entry(parent, textvariable=self.tamper_msg, font=("Courier", 10),
                 bg=self.BG3, fg=self.DANGER, insertbackground=self.DANGER,
                 relief="flat", bd=6).pack(fill="x", padx=16)

        tk.Button(parent, text="💀  Tamper Block (Break Chain)",
                  font=("Courier", 10, "bold"),
                  bg=self.DANGER, fg="#ffffff",
                  activebackground="#cc2a20",
                  relief="flat", bd=0, pady=10, cursor="hand2",
                  command=self._tamper_block).pack(fill="x", padx=16, pady=12)

        tk.Button(parent, text="🔄  Reset Blockchain",
                  font=("Courier", 10, "bold"),
                  bg=self.BG3, fg=self.TEXT2,
                  relief="flat", bd=0, pady=8, cursor="hand2",
                  command=self._reset_chain).pack(fill="x", padx=16, pady=(0, 16))

        tk.Frame(parent, bg=self.BORDER, height=1).pack(fill="x", padx=16)
        self.stats_label = tk.Label(parent, text="", font=("Courier", 9),
                                     bg=self.BG2, fg=self.TEXT2, justify="left")
        self.stats_label.pack(anchor="w", padx=16, pady=12)

    def _build_chain_view(self, parent):
        tk.Label(parent, text="BLOCKCHAIN CHAIN VIEW", font=("Courier", 11, "bold"),
                 bg=self.BG, fg=self.TEXT2).pack(anchor="w", padx=16, pady=(12, 4))

        frame = tk.Frame(parent, bg=self.BG)
        frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(frame, bg=self.BG, highlightthickness=0)
        scrollbar_y = ttk.Scrollbar(frame, orient="vertical",   command=self.canvas.yview)
        scrollbar_x = ttk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        scrollbar_y.pack(side="right",  fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1*(e.delta//120), "units"))
        self.blocks_frame  = tk.Frame(self.canvas, bg=self.BG)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.blocks_frame, anchor="nw")
        self.blocks_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>",       self._on_canvas_configure)

    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _draw_block(self, parent, block, is_valid, col):
        valid, inv_idx = self.blockchain.is_chain_valid()
        block_valid = is_valid and (block.hash == block.calculate_hash())
        if block.index > 0 and not valid and block.index >= inv_idx:
            block_valid = False

        border_color = self.VALID_COL if block_valid else self.INVALID_COL
        bg_color     = "#f0fff8"      if block_valid else "#fff0f0"

        card  = tk.Frame(parent, bg=border_color, padx=2, pady=2)
        card.grid(row=0, column=col * 2, padx=8, pady=12, sticky="n")
        inner = tk.Frame(card, bg=bg_color, padx=14, pady=10)
        inner.pack()

        hdr_frame = tk.Frame(inner, bg=bg_color)
        hdr_frame.pack(fill="x")
        status_icon = "✅" if block_valid else "❌"
        tk.Label(hdr_frame, text=f"{status_icon}  BLOCK #{block.index}",
                 font=("Courier", 11, "bold"),
                 bg=bg_color, fg=border_color).pack(side="left")
        if block.index == 0:
            tk.Label(hdr_frame, text=" [GENESIS]",
                     font=("Courier", 9), bg=bg_color, fg=self.TEXT2).pack(side="left")

        tk.Frame(inner, bg=border_color, height=1).pack(fill="x", pady=6)

        fields = [
            ("🕐 Timestamp", block.timestamp),
            ("👤 Sender",    block.data.get("sender",   "—")),
            ("📨 Receiver",  block.data.get("receiver", "—")),
            ("💰 Amount",    str(block.data.get("amount", "—")) + " ETH"),
            ("📝 Message",   block.data.get("message",  "—")),
            ("🔢 Nonce",     str(block.nonce)),
        ]
        for label, value in fields:
            row = tk.Frame(inner, bg=bg_color)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{label}:", font=("Courier", 8),
                     bg=bg_color, fg=self.TEXT2, width=14, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=("Courier", 9, "bold"),
                     bg=bg_color, fg=self.TEXT, anchor="w").pack(side="left")

        tk.Frame(inner, bg=self.BORDER, height=1).pack(fill="x", pady=6)

        tk.Label(inner, text="PREV HASH", font=("Courier", 8),
                 bg=bg_color, fg=self.TEXT2).pack(anchor="w")
        prev_col = self.TEXT2 if block.index == 0 else (self.VALID_COL if block_valid else self.INVALID_COL)
        tk.Label(inner, text=block.previous_hash[:32] + "\n" + block.previous_hash[32:],
                 font=("Courier", 8), bg=bg_color, fg=prev_col,
                 wraplength=260, justify="left").pack(anchor="w")

        tk.Frame(inner, bg=self.BORDER, height=1).pack(fill="x", pady=6)

        tk.Label(inner, text="CURRENT HASH", font=("Courier", 8),
                 bg=bg_color, fg=self.TEXT2).pack(anchor="w")
        hash_col = self.VALID_COL if block_valid else self.INVALID_COL
        tk.Label(inner, text=block.hash[:32] + "\n" + block.hash[32:],
                 font=("Courier", 8, "bold"), bg=bg_color, fg=hash_col,
                 wraplength=260, justify="left").pack(anchor="w")

        if col < len(self.blockchain.chain) - 1:
            arrow = tk.Frame(parent, bg=self.BG)
            arrow.grid(row=0, column=col * 2 + 1, padx=0, pady=12, sticky="ns")
            tk.Label(arrow, text="⛓\n──►", font=("Courier", 12, "bold"),
                     bg=self.BG, fg=self.ACCENT2 if block_valid else self.INVALID_COL,
                     justify="center").pack(expand=True)

    def _refresh_chain(self):
        for w in self.blocks_frame.winfo_children():
            w.destroy()
        valid, inv_idx = self.blockchain.is_chain_valid()
        for i, block in enumerate(self.blockchain.chain):
            is_valid = valid or i < inv_idx
            self._draw_block(self.blocks_frame, block, is_valid, i)
        if valid:
            self.validity_label.config(text="✅  Chain Valid", fg=self.VALID_COL)
        else:
            self.validity_label.config(
                text=f"❌  Chain BROKEN at Block #{inv_idx}",
                fg=self.INVALID_COL)
        self.stats_label.config(
            text=f"Blocks    : {len(self.blockchain.chain)}\n"
                 f"Difficulty: {self.blockchain.difficulty}\n"
                 f"Valid     : {'YES ✅' if valid else 'NO ❌'}"
        )

    def _add_block(self):
        try:
            data = {
                "sender":   self.form_vars["sender"].get().strip()   or "Unknown",
                "receiver": self.form_vars["receiver"].get().strip() or "Unknown",
                "amount":   float(self.form_vars["amount"].get().strip() or 0),
                "message":  self.form_vars["message"].get().strip()  or "—",
            }
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number!")
            return
        self.validity_label.config(text="⛏  Mining block...", fg=self.WARNING)
        self.root.update()
        self.blockchain.add_block(data)
        self._refresh_chain()
        self.canvas.update_idletasks()
        self.canvas.xview_moveto(1.0)

    def _tamper_block(self):
        idx = self.tamper_index.get()
        if idx <= 0 or idx >= len(self.blockchain.chain):
            messagebox.showerror("Error", f"Block index must be between 1 and {len(self.blockchain.chain)-1}")
            return
        new_data = dict(self.blockchain.chain[idx].data)
        new_data["message"] = self.tamper_msg.get()
        self.blockchain.update_block_data(idx, new_data)
        self._refresh_chain()
        messagebox.showwarning(
            "⚠️ Chain Broken!",
            f"Block #{idx} data was tampered!\n\n"
            f"The hash has changed and no longer matches.\n"
            f"All blocks after #{idx} are now INVALID.\n\n"
            f"This demonstrates why blockchain is tamper-proof!"
        )

    def _reset_chain(self):
        if messagebox.askyesno("Reset", "Reset the entire blockchain?"):
            self.blockchain = Blockchain()
            self._refresh_chain()


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Vertical.TScrollbar",   background="#c4b5fd", troughcolor="#f5f0ff", bordercolor="#f5f0ff")
    style.configure("Horizontal.TScrollbar", background="#c4b5fd", troughcolor="#f5f0ff", bordercolor="#f5f0ff")

    app = BlockchainGUI(root)

    demo = [
        {"sender": "Alice",   "receiver": "Bob",     "amount": 1.5,  "message": "Website payment"},
        {"sender": "Bob",     "receiver": "Charlie", "amount": 0.75, "message": "Design work"},
        {"sender": "Charlie", "receiver": "Alice",   "amount": 2.0,  "message": "Smart contract audit"},
    ]
    for d in demo:
        app.blockchain.add_block(d)
    app._refresh_chain()

    root.mainloop()
