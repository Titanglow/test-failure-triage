"""고정 용량 LRU 캐시."""
from collections import deque

from sut.procinfo import rss_mb


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self._data: dict = {}
        self._order: deque = deque()

    def put(self, key, value) -> None:
        if key not in self._data:
            self._order.append(key)
        self._data[key] = value
        while len(self._order) > self.capacity:
            self._order.popleft()

    def get(self, key):
        return self._data.get(key)

    def __len__(self) -> int:
        return len(self._data)


def bulk_load(cache: LRUCache, count: int, value_size: int, report_every: int = 1000) -> None:
    for i in range(count):
        cache.put(i, bytearray(value_size))
        if (i + 1) % report_every == 0:
            print(f"[cache] inserted={i + 1} size={len(cache)} capacity={cache.capacity} "
                  f"rss_mb={rss_mb():.0f}", flush=True)
