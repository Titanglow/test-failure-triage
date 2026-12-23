"""규칙 기반(정규식) 분류기.

규칙은 실무에서 흔히 쓰는 트리아지 경험칙을 그대로 옮겼다. 데이터셋 케이스 하나하나에 맞춘
규칙(예: "size가 capacity를 넘으면 결함")은 넣지 않는다. 그런 규칙은 이 13개에만 맞는
과적합이라 비교의 의미가 없어진다 (docs/decisions.md D-017).

위에서부터 처음 맞는 규칙 하나로 판정한다. 아무것도 안 맞으면 "unknown".
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from triage.loader import Case

LABELS = ("product_defect", "environment", "flaky")


@dataclass(frozen=True)
class Rule:
    rule_id: str
    label: str
    pattern: re.Pattern
    why: str


def _r(rule_id: str, label: str, pattern: str, why: str) -> Rule:
    return Rule(rule_id, label, re.compile(pattern, re.IGNORECASE | re.MULTILINE), why)


RULES: list[Rule] = [
    _r("ENV_NETWORK", "environment",
       r"Temporary failure in name resolution|Name or service not known|Network is unreachable"
       r"|No route to host",
       "DNS·네트워크 단절은 보통 실행 환경 문제"),
    _r("ENV_DISK", "environment",
       r"No space left on device|ENOSPC|Read-only file system|Disk quota exceeded",
       "디스크 공간·권한 부족은 실행 환경 문제"),
    _r("ENV_OOM", "environment",
       r"exit_code=137\b|killed by signal 9\b|MemoryError|oom_kill [1-9]",
       "OOM kill은 보통 메모리 제한·자원 부족"),
    _r("DEFECT_CRASH", "product_defect",
       r"Segmentation fault|exit_code=139\b|killed by signal 11\b|Fatal Python error",
       "segfault는 보통 코드의 메모리 접근 오류"),
    _r("ENV_TIMEOUT", "environment",
       r"Failed: Timeout >|TimeoutError|timed out",
       "타임아웃은 보통 느린 장비·과부하"),
    _r("ENV_CONNECTION", "environment",
       r"ConnectionRefusedError|Connection refused|ConnectionResetError",
       "연결 거부는 보통 의존 서비스가 안 떠 있음"),
    _r("FLAKY_TIMING", "flaky",
       r"\bsleep\b|not finished|race condition|intermittent|flaky",
       "고정 대기·타이밍 의존 메시지는 플래키의 전형"),
    _r("DEFECT_ASSERT", "product_defect",
       r"AssertionError|^E\s+assert ",
       "단언 실패는 기대값과 실제값이 다름 = 코드 결함"),
]


@dataclass
class Prediction:
    case_id: str
    label: str            # LABELS 중 하나 또는 "unknown"
    rule_id: str | None
    evidence: str | None  # 맞은 텍스트


def _search_text(case: Case) -> str:
    junit = "\n".join(f"{f.type}: {f.message}" for f in case.failures)
    return "\n".join([case.console, case.system, junit])


def classify(case: Case) -> Prediction:
    text = _search_text(case)
    for rule in RULES:
        m = rule.pattern.search(text)
        if m:
            return Prediction(case.case_id, rule.label, rule.rule_id, m.group(0))
    return Prediction(case.case_id, "unknown", None, None)
