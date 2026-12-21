"""스레드에서 함께 쓰는 처리 건수 카운터."""
import random
import time


class HitCounter:
    def __init__(self, yield_chance: float = 0.0007):
        self.value = 0
        self._yield_chance = yield_chance

    def hit(self) -> None:
        current = self.value
        if random.random() < self._yield_chance:
            time.sleep(0.0005)
        self.value = current + 1
