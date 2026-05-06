import time
from typing import Any, Optional

_cache: dict = {}


def cache_set(key: str, value: Any, ttl_seconds: int = 60):
    _cache[key] = {"value": value, "expires": time.time() + ttl_seconds}


def cache_get(key: str) -> Optional[Any]:
    item = _cache.get(key)
    if item and item["expires"] > time.time():
        return item["value"]
    _cache.pop(key, None)
    return None


def cache_delete(key: str):
    _cache.pop(key, None)


def cache_clear_prefix(prefix: str):
    keys = [k for k in _cache if k.startswith(prefix)]
    for k in keys:
        del _cache[k]
