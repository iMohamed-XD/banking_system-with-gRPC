"""JSON-backed successful transfer history."""
import json
from pathlib import Path
from threading import Lock

class TransactionDatabase:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path(__file__).with_name("transactions.json")
        self.lock = Lock()
        if not self.path.exists() or self.path.stat().st_size == 0:
            self._write([])

    def _read(self):
        with self.path.open(encoding="utf-8") as file:
            return json.load(file)

    def _write(self, records):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        with temp.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)
            file.write("\n")
        temp.replace(self.path)

    def add_transfer(self, source, destination, amount_cents):
        with self.lock:
            records = self._read()
            transaction_id = f"TX{len(records) + 1:04d}"
            records.append({"transaction_id": transaction_id, "from_account": source,
                            "to_account": destination, "amount_cents": amount_cents})
            self._write(records)
            return transaction_id
