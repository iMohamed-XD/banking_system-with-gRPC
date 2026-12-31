"""JSON-backed demo user store."""
import json
from pathlib import Path
from threading import Lock

class UserDatabase:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path(__file__).with_name("users.json")
        self.lock = Lock()
        if not self.path.exists() or self.path.stat().st_size == 0:
            self._write({"alice": {"password": "wonderland", "account_id": "1001"},
                         "bob": {"password": "builder", "account_id": "1002"}})

    def _read(self):
        with self.path.open(encoding="utf-8") as file:
            return json.load(file)

    def _write(self, users):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        with temp.open("w", encoding="utf-8") as file:
            json.dump(users, file, indent=2)
            file.write("\n")
        temp.replace(self.path)

    def get_user(self, username):
        with self.lock:
            return self._read().get(username)
