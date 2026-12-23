"""긴 로그를 프롬프트에 맞게 자르고, 어떻게 잘랐는지 기록한다.

head_tail: 앞부분(실행 명령·헤더)과 뒷부분(에러·요약)을 남기고 가운데를 생략한다.
pytest 로그는 보통 원인이 끝쪽(FAILURES, short test summary)에 모이고, 실행 조건이 앞쪽에 있다.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Truncation:
    source: str
    strategy: str
    original_chars: int
    kept_chars: int

    @property
    def truncated(self) -> bool:
        return self.kept_chars < self.original_chars


def head_tail(text: str, max_chars: int, source: str, head_ratio: float = 0.3) -> tuple[str, Truncation]:
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if len(text) <= max_chars:
        return text, Truncation(source, "none", len(text), len(text))
    marker = f"\n... [{source}: 가운데 {{omitted}}자 생략] ...\n"
    budget = max(max_chars - len(marker.format(omitted=len(text))), 0)
    head_n = int(budget * head_ratio)
    tail_n = budget - head_n
    omitted = len(text) - head_n - tail_n
    out = text[:head_n] + marker.format(omitted=omitted) + (text[-tail_n:] if tail_n else "")
    return out, Truncation(source, "head_tail", len(text), head_n + tail_n)
