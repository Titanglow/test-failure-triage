"""두 계좌 사이 이체. 각 계좌는 자기 락을 가진다."""
import threading
import time


class Account:
    def __init__(self, name: str, balance: int):
        self.name = name
        self.balance = balance
        self.lock = threading.Lock()


def transfer(src: Account, dst: Account, amount: int) -> None:
    with src.lock:
        time.sleep(0.1)
        with dst.lock:
            src.balance -= amount
            dst.balance += amount


def settle_both_ways(a: Account, b: Account, amount: int) -> None:
    t1 = threading.Thread(target=transfer, args=(a, b, amount), name="transfer-a-to-b", daemon=True)
    t2 = threading.Thread(target=transfer, args=(b, a, amount), name="transfer-b-to-a", daemon=True)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
