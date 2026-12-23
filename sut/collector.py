"""여러 장비에서 상태를 모은다."""
import random
import threading
import time


def collect(devices: list[str]) -> list[str]:
    results = []
    lock = threading.Lock()

    def poll(dev: str) -> None:
        time.sleep(random.uniform(0.0, 0.02))
        with lock:
            results.append(f"{dev}:ok")

    threads = [threading.Thread(target=poll, args=(d,)) for d in devices]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results
