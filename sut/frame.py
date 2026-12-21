"""프레임 합성: 타일을 읽은 뒤 전체 프레임 버퍼를 한 번에 잡는다."""
from sut.procinfo import rss_mb

WIDTH, HEIGHT, BYTES_PER_PIXEL = 4096, 4096, 10


def compose_frame(tiles: int = 4) -> int:
    for t in range(tiles):
        _tile = bytearray(256 * 1024)
        print(f"[frame] tile {t + 1}/{tiles} loaded rss_mb={rss_mb():.0f}", flush=True)
    size = WIDTH * HEIGHT * BYTES_PER_PIXEL
    print(f"[frame] allocating frame buffer {WIDTH}x{HEIGHT}x{BYTES_PER_PIXEL} "
          f"({size // (1024 * 1024)} MB)", flush=True)
    buf = bytearray(size)
    buf[::4096] = b"\x01" * len(buf[::4096])
    print(f"[frame] composed rss_mb={rss_mb():.0f}", flush=True)
    return len(buf)
