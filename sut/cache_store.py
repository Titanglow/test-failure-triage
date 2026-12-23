"""결과 캐시 저장."""
import os

WORK_DIR = os.environ.get("WORK_DIR", "/work")


def save_cache(key: str, data: bytes, work_dir: str = WORK_DIR) -> str:
    os.makedirs(os.path.join(work_dir, "cache"), exist_ok=True)
    path = os.path.join(work_dir, "cache", f"{key}.bin")
    with open(path, "wb") as f:
        f.write(data)
    return path
