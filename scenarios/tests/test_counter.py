import threading

from sut.counter import HitCounter


def test_parallel_hits_are_counted():
    counter = HitCounter()

    def worker():
        for _ in range(500):
            counter.hit()

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert counter.value == 2000
