"""일별 통계 내보내기."""
import json
import os

WORK_DIR = os.environ.get("WORK_DIR", "/work")


def export_daily(stats: dict, day: str, work_dir: str = WORK_DIR) -> str:
    year, month, _ = day.split("-")
    path = os.path.join(work_dir, "exports", year, month, f"{day}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(stats, f)
    return path
