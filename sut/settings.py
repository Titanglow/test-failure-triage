"""전역 설정."""
DEFAULTS = {"timeout_sec": 30, "retries": 3}
_current = dict(DEFAULTS)


def get(key):
    return _current[key]


def override(**kwargs) -> None:
    _current.update(kwargs)
