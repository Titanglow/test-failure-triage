from pathlib import Path

import pytest

from harness.run_scenarios import (
    RunResult, ScenarioOutcome, build_label_record, check_label, first_failed,
    load_registry, merge_labels,
)

ROOT = Path(__file__).resolve().parent.parent


def _run(tag, failed):
    return RunResult(tag=tag, out_dir=Path("."), exit_code=1 if failed else 0, failed=failed)


@pytest.mark.parametrize("label,constraint,baseline,runs,failed,ok", [
    ("product_defect", False, None, 5, 5, True),
    ("product_defect", False, None, 5, 4, False),
    ("product_defect", True, False, 5, 5, False),   # 제약 없이 통과하면 결함 아님
    ("product_defect", True, True, 5, 5, True),
    ("environment", True, False, 5, 5, True),
    ("environment", True, True, 5, 5, False),       # 제약 없이도 실패하면 환경 아님
    ("environment", False, None, 5, 5, False),
    ("environment", True, False, 5, 3, False),
    ("flaky", False, None, 10, 4, True),
    ("flaky", False, None, 10, 0, False),
    ("flaky", False, None, 10, 10, False),
])
def test_check_label(label, constraint, baseline, runs, failed, ok):
    assert check_label(label, constraint, baseline, runs, failed)[0] is ok


def test_check_label_unknown():
    with pytest.raises(ValueError):
        check_label("bogus", False, None, 1, 1)


def test_registry_loads_and_has_all_classes():
    scenarios = load_registry(ROOT / "scenarios" / "registry.yaml")
    assert {s["label"] for s in scenarios} == {"product_defect", "environment", "flaky"}
    assert all("runs" in s and "timeout_sec" in s for s in scenarios)
    assert len({s["id"] for s in scenarios}) == len(scenarios)


def test_registry_rejects_unknown_label(tmp_path):
    p = tmp_path / "r.yaml"
    p.write_text("scenarios:\n  - id: X\n    label: oops\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_registry(p)


def test_first_failed():
    assert first_failed([_run("r01", False), _run("r02", True), _run("r03", True)]).tag == "r02"
    assert first_failed([_run("r01", False)]) is None


def test_build_label_record_fields():
    s = {"id": "F1", "label": "flaky", "difficulty": "easy", "docker": [], "nodeid": "t.py::t",
         "expected_signals": ["x"], "rationale": "r"}
    outcome = ScenarioOutcome(scenario=s, baseline=None,
                              runs=[_run("r01", False), _run("r02", True)])
    rec = build_label_record(outcome, outcome.runs[1], True, "1/2 실패", "abc123")
    assert rec["case_id"] == "F1-r02"
    assert rec["rerun"] == {"runs": 2, "failed": 1, "baseline_failed": None}
    assert rec["artifacts"]["console"] == "cases/F1-r02/console.log"
    assert rec["git_sha"] == "abc123"


def test_merge_labels_replaces_same_scenario():
    old = [{"scenario": "D1", "case_id": "D1-r01"}, {"scenario": "V1", "case_id": "V1-r01"}]
    new = [{"scenario": "D1", "case_id": "D1-r03"}]
    merged = merge_labels(old, new)
    assert [r["case_id"] for r in merged] == ["D1-r03", "V1-r01"]


@pytest.mark.parametrize("exit_code,console,failed,infra", [
    (0, True, False, False),
    (1, True, True, False),
    (139, True, True, False),          # segfault: 테스트 실패
    (137, True, True, False),          # OOM kill: 테스트 실패
    (None, False, False, True),        # 하네스 타임아웃: 인프라 오류
    (125, False, False, True),         # docker run 오류
    (1, False, False, True),           # 로그가 없으면 판단 불가
])
def test_classify_run(exit_code, console, failed, infra):
    from harness.run_scenarios import classify_run

    f, err = classify_run(exit_code, console)
    assert f is failed
    assert (err is not None) is infra


def test_infra_errors_include_baseline():
    s = {"id": "V1"}
    base = RunResult(tag="baseline", out_dir=Path("."), exit_code=None, failed=False,
                     infra_error="timeout")
    outcome = ScenarioOutcome(scenario=s, baseline=base, runs=[_run("r01", True)])
    assert outcome.infra_errors == [base]
