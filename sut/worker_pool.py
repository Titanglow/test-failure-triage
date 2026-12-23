"""병렬 체크 실행기."""
import threading


def run_checks(n_workers: int = 32) -> int:
    results = []
    lock = threading.Lock()
    barrier = threading.Barrier(n_workers, timeout=10)

    def work(i: int) -> None:
        barrier.wait()
        with lock:
            results.append(i)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(n_workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return len(results)
