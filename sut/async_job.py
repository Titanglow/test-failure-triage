"""백그라운드 작업. 처리 시간이 실행마다 다르다."""
import random
import threading
import time


class AsyncJob:
    def __init__(self, min_sec: float = 0.05, max_sec: float = 0.25):
        self.done = False
        self._duration = random.uniform(min_sec, max_sec)
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        time.sleep(self._duration)
        self.done = True

    def start(self) -> "AsyncJob":
        self._thread.start()
        return self
