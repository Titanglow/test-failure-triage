"""분류기에 줄 추가 정보(재실행 결과) (추가 실험, D-033).

- level 0: 실패 1회분 로그만 (1단계 기본)
- level 1: + 같은 조건에서 다시 돌린 1회의 결과
- level 2: + 리소스 제한을 모두 푼 환경에서 돌린 1회의 결과

결과는 harness/record_retries.py 가 실제로 돌려 기록한 dataset/retries.jsonl 에서만 가져온다.
원래 실행에 어떤 docker 제약이 있었는지는 주지 않는다.
"""
from __future__ import annotations

import json
from pathlib import Path

from triage.loader import DATASET


def load_retries(dataset: Path = DATASET) -> dict[str, dict]:
    path = dataset / "retries.jsonl"
    if not path.exists():
        return {}
    return {r["scenario"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines()) if r}


def _outcome(r: dict | None) -> str | None:
    """'failed' | 'passed' | None(기록 없음·인프라 오류)."""
    if not r or r.get("infra_error"):
        return None
    return "failed" if r["failed"] else "passed"


def facts(retry_rec: dict | None, level: int) -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    if level >= 1:
        out["retry"] = _outcome((retry_rec or {}).get("retry"))
    if level >= 2:
        out["unconstrained"] = _outcome((retry_rec or {}).get("unconstrained"))
    return out


KO = {"failed": "실패", "passed": "통과", None: "결과 없음 (기록 없음 또는 인프라 오류)"}


def render(f: dict[str, str | None]) -> str:
    lines = []
    if "retry" in f:
        lines.append(f"- 같은 조건에서 같은 테스트를 다시 1회 실행: {KO[f['retry']]}")
    if "unconstrained" in f:
        lines.append(f"- 메모리·CPU·디스크·네트워크·ulimit 제한을 모두 푼 환경에서 1회 실행: {KO[f['unconstrained']]}")
    return "\n".join(lines)
