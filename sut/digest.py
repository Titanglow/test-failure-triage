"""블록 단위 롤링 해시 계산 (CPU 연산)."""
import time


def _block_hash(seed: int, rounds: int) -> int:
    h = seed
    for i in range(rounds):
        h = (h * 1103515245 + i) & 0xFFFFFFFF
    return h


def digest_blocks(blocks: int = 20, rounds: int = 2_000_000) -> int:
    started = time.monotonic()
    acc = 0
    for b in range(blocks):
        acc ^= _block_hash(b, rounds)
        print(f"[digest] block {b + 1}/{blocks} done elapsed={time.monotonic() - started:.1f}s",
              flush=True)
    return acc
