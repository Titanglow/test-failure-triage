"""분류기 입력(console.log)에 정답이 새지 않는지 검사한다.

pytest는 실패한 테스트 함수의 소스(주석 포함)를 traceback에 그대로 출력한다.
그래서 시나리오 테스트와 SUT 코드에는 라벨·버그 위치를 암시하는 주석을 쓰지 않는다.
시나리오 설명은 scenarios/registry.yaml 과 docs/design.md 에만 둔다.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = re.compile(
    r"결함|환경 ?문제|플래키|버그|flaky|defect|product_defect|environment|"
    r"\b[DVF]\d\b",
    re.IGNORECASE,
)


def _sources():
    for base in ("sut", "scenarios/tests"):
        for p in (ROOT / base).rglob("*"):
            if p.suffix in {".py", ".c"}:
                yield p


def test_no_label_hints_in_scenario_sources():
    hits = []
    for p in _sources():
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if FORBIDDEN.search(line):
                hits.append(f"{p.relative_to(ROOT)}:{i}: {line.strip()}")
    assert not hits, "정답을 암시하는 문구:\n" + "\n".join(hits)
