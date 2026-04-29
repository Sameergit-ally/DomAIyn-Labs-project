from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from collections import OrderedDict
from typing import Any


class AnalysisCache:
    """In-memory LRU cache with TTL and optional file persistence."""

    def __init__(
        self, max_size: int = 512, ttl_seconds: int = 3600, persist_path: str | None = None
    ) -> None:
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.persist_path = persist_path
        self._store: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._lock = threading.Lock()
        self._hits = 0
        self._misses = 0

        if self.persist_path:
            self._load_from_disk()

    @staticmethod
    def _normalized_payload(source_text: str, response_text: str) -> str:
        return json.dumps(
            {
                "source_text": source_text.strip(),
                "response_text": response_text.strip(),
            },
            sort_keys=True,
            ensure_ascii=True,
        )

    def key_for(self, source_text: str, response_text: str) -> str:
        payload = self._normalized_payload(source_text, response_text)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _is_expired(self, created_at: float) -> bool:
        return (time.time() - created_at) > self.ttl_seconds

    def _prune_expired_locked(self) -> None:
        expired_keys = [
            key
            for key, entry in self._store.items()
            if self._is_expired(float(entry.get("created_at", 0.0)))
        ]
        for key in expired_keys:
            self._store.pop(key, None)

    def _load_from_disk(self) -> None:
        if not self.persist_path or not os.path.exists(self.persist_path):
            return
        try:
            with open(self.persist_path, "r", encoding="utf-8") as fp:
                payload = json.load(fp)

            raw_items = payload.get("entries", [])
            for item in raw_items:
                key = str(item["key"])
                created_at = float(item["created_at"])
                value = item["value"]
                if not self._is_expired(created_at):
                    self._store[key] = {"value": value, "created_at": created_at}
            self._trim_to_size_locked()
        except Exception:
            # Cache persistence is best effort; startup must not fail on corrupt file.
            self._store.clear()

    def _trim_to_size_locked(self) -> None:
        while len(self._store) > self.max_size:
            self._store.popitem(last=False)

    def _persist_locked(self) -> None:
        if not self.persist_path:
            return

        os.makedirs(os.path.dirname(self.persist_path), exist_ok=True)
        tmp_path = f"{self.persist_path}.tmp"
        payload = {
            "entries": [
                {
                    "key": key,
                    "created_at": entry["created_at"],
                    "value": entry["value"],
                }
                for key, entry in self._store.items()
            ]
        }
        with open(tmp_path, "w", encoding="utf-8") as fp:
            json.dump(payload, fp, ensure_ascii=True)
        os.replace(tmp_path, self.persist_path)

    def get(self, key: str) -> dict[str, Any] | None:
        with self._lock:
            self._prune_expired_locked()
            entry = self._store.get(key)
            if entry is None:
                self._misses += 1
                return None

            created_at = float(entry.get("created_at", 0.0))
            if self._is_expired(created_at):
                self._store.pop(key, None)
                self._misses += 1
                self._persist_locked()
                return None

            self._hits += 1
            self._store.move_to_end(key)
            return entry["value"]

    def set(self, key: str, value: dict[str, Any]) -> None:
        with self._lock:
            self._prune_expired_locked()
            self._store[key] = {"value": value, "created_at": time.time()}
            self._store.move_to_end(key)
            self._trim_to_size_locked()
            self._persist_locked()

    def stats(self) -> dict[str, Any]:
        with self._lock:
            self._prune_expired_locked()
            return {
                "entries": len(self._store),
                "max_size": self.max_size,
                "ttl_seconds": self.ttl_seconds,
                "hits": self._hits,
                "misses": self._misses,
                "persistent": bool(self.persist_path),
            }
