"""데이터셋 케이스(junit.xml + console.log + system.log)를 읽어 Case로 만든다.

테스트 정보(spec.txt = 요구사항과 테스트케이스, test_source.txt = 테스트 코드)는 있으면 읽는다 (D-035).
정답(labels.jsonl)은 여기서 읽지 않는다. 분류기는 Case만 받는다 (docs/design.md 4절).
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"


@dataclass
class Failure:
    test: str
    kind: str      # failure | error
    type: str      # 예: AssertionError, Failed
    message: str


@dataclass
class Case:
    case_id: str
    console: str
    system: str
    junit_present: bool
    failures: list[Failure] = field(default_factory=list)
    passed: list[str] = field(default_factory=list)
    spec: str = ""         # 무엇을 확인하려는 테스트인가
    test_source: str = ""  # 실행한 테스트 코드

    @property
    def has_test_info(self) -> bool:
        """둘 다 있어야 테스트가 틀렸는지 판단할 수 있다."""
        return bool(self.spec.strip() and self.test_source.strip())


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def parse_junit(path: Path) -> tuple[list[Failure], list[str]]:
    """junit.xml 에서 실패/에러와 통과한 테스트 이름을 꺼낸다. 파일이 없으면 빈 목록."""
    if not path.exists():
        return [], []
    root = ET.parse(path).getroot()
    failures, passed = [], []
    for tc in root.iter("testcase"):
        name = f"{tc.get('classname', '')}::{tc.get('name', '')}"
        bad = tc.find("failure")
        if bad is None:
            bad = tc.find("error")
        if bad is None:
            if tc.find("skipped") is None:
                passed.append(name)
            continue
        failures.append(Failure(test=name, kind=bad.tag, type=bad.get("type", ""),
                                message=bad.get("message", "")))
    return failures, passed


def load_case(case_dir: Path) -> Case:
    failures, passed = parse_junit(case_dir / "junit.xml")
    return Case(
        case_id=case_dir.name,
        console=_read(case_dir / "console.log"),
        system=_read(case_dir / "system.log"),
        junit_present=(case_dir / "junit.xml").exists(),
        failures=failures,
        passed=passed,
        spec=_read(case_dir / "spec.txt"),
        test_source=_read(case_dir / "test_source.txt"),
    )


def load_cases(dataset: Path = DATASET) -> list[Case]:
    return [load_case(d) for d in sorted((dataset / "cases").iterdir()) if d.is_dir()]


def load_labels(dataset: Path = DATASET, valid_only: bool = True) -> dict[str, dict]:
    """평가용 정답. 라벨 검증을 통과한 케이스만 (valid_only)."""
    out = {}
    for line in (dataset / "labels.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if valid_only and not rec.get("label_check", {}).get("ok", False):
            continue
        out[rec["case_id"]] = rec
    return out
