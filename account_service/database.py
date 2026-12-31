"""JSON-backed demo account balances, stored as integer cents."""
import json
from pathlib import Path
from threading import Lock

class AccountDatabase:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path(__file__).with_name("accounts.json")
        self.lock = Lock()
        if not self.path.exists() or self.path.stat().st_size == 0:
            self._write({"1001": 100000, "1002": 50000})

    def _read(self):
        with self.path.open(encoding="utf-8") as file:
            return json.load(file)

    def _write(self, balances):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        with temp.open("w", encoding="utf-8") as file:
            json.dump(balances, file, indent=2)
            file.write("\n")
        temp.replace(self.path)

    def get_balance(self, account_id):
        with self.lock:
            return self._read().get(account_id)

    def transfer(self, source, destination, amount):
        with self.lock:
            balances = self._read()
            src, dst = balances.get(source), balances.get(destination)
            if src is None or dst is None: return False, "Source or destination account not found", 0, 0
            if source == destination: return False, "Cannot transfer to same account", src, dst
            if amount <= 0: return False, "Amount must be positive", src, dst
            if src < amount: return False, "Insufficient funds", src, dst
            balances[source] -= amount
            balances[destination] += amount
            self._write(balances)
            return True, "Transfer successful", balances[source], balances[destination]
