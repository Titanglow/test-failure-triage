"""태그 정규화."""


def normalize_tags(raw: list[str]) -> list[str]:
    return list({t.strip().lower() for t in raw if t.strip()})
