"""테스트 리포트 파일 작성."""
import os

WORK_DIR = os.environ.get("WORK_DIR", "/work")


def write_report(name: str, size_bytes: int, work_dir: str = WORK_DIR) -> str:
    path = os.path.join(work_dir, name)
    chunk = b"x" * 65536
    written = 0
    with open(path, "wb") as f:
        while written < size_bytes:
            n = min(len(chunk), size_bytes - written)
            f.write(chunk[:n])
            written += n
        f.flush()
        os.fsync(f.fileno())
    return path
