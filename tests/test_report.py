import json

from triage.llm_classifier import LLMConfig
from triage.loader import Case, Failure
from triage.report import build_repro, count_grounded, generate, location_hit, summarize

LABEL = {"case_id": "X-r01", "scenario": "X", "nodeid": "scenarios/tests/test_x.py::test_x",
         "induced_by": {"docker": ["--memory=64m"], "pytest_args": []},
         "rerun": {"runs": 5, "failed": 5, "baseline_failed": True}, "git_sha": "abc1234"}
SCENARIO = {"id": "X", "timeout_sec": 20, "cause_files": ["parser.py"]}


def _case():
    return Case(case_id="X-r01",
                console='  File "/app/sut/parser.py", line 9, in parse_ranges\nE   assert   [1, 2] == [1, 2, 3]',
                system="[container] exit_code=1", junit_present=True,
                failures=[Failure("t::x", "failure", "AssertionError", "assert [1, 2] == [1, 2, 3]")])


def _chat(content):
    return lambda system, user, cfg: (content, 100)


def _cfg():
    return LLMConfig(mode="ollama", retries=1)


def test_repro_steps_come_from_records():
    steps, env = build_repro(LABEL, SCENARIO, _case())
    assert "abc1234" in steps[0]
    assert "--memory=64m" in steps[2] and "test_x.py::test_x 20" in steps[2]
    assert "종료 코드 1" in steps[3]
    assert env == ["재현율: 5/5회 실패", "제약 없이 실행: 실패", "docker 제약: --memory=64m"]


def test_grounding_ignores_whitespace_but_not_wording():
    case = _case()
    assert count_grounded(["E assert [1, 2] == [1, 2, 3]", "made up line", ""], case) == 1


def test_location_hit():
    assert location_hit("sut/parser.py:parse_ranges", ["parser.py"]) is True
    # 테스트 파일은 결함 파일이 아니다
    assert location_hit("scenarios/tests/test_parser.py:5", ["parser.py"]) is False
    assert location_hit("알 수 없음", ["parser.py"]) is False
    assert location_hit("x", None) is None


def test_generate_measures_report():
    content = json.dumps({"title": "t", "cause_summary": "c", "suspected_location": "sut/parser.py:parse_ranges",
                          "evidence": ['File "/app/sut/parser.py", line 9, in parse_ranges', "없는 줄"]})
    rep = generate(_case(), LABEL, SCENARIO, _cfg(), chat=_chat(content), sleep=lambda _: None)
    assert rep.error is None and rep.location_hit is True and rep.evidence_grounded == 1


def test_llm_failure_is_kept_as_failure():
    rep = generate(_case(), LABEL, SCENARIO, _cfg(), chat=_chat("not json"), sleep=lambda _: None)
    assert rep.error and rep.attempts == 2 and rep.title == "" and rep.location_hit is None
    assert rep.repro_steps  # 기록 기반 부분은 LLM 실패와 무관하게 남는다
    s = summarize([rep])
    assert s["llm_error"] == 1 and s["location_hit"] == 0 and s["location_total"] == 1


def test_pipeline_reports_only_predicted_defects():
    from triage.loader import DATASET
    from triage.pipeline import build_graph, run_case

    graph = build_graph(LLMConfig(mode="mock"))
    d1 = run_case(graph, DATASET / "cases" / "D1-r01", "rule")   # 규칙: AssertionError → 결함
    v1 = run_case(graph, DATASET / "cases" / "V1-r01", "rule")   # 규칙: 네트워크 → 환경
    assert d1["prediction"]["label"] == "product_defect" and d1["report"]["repro_steps"]
    assert v1["prediction"]["label"] == "environment" and v1["report"] is None


def test_llm_error_does_not_become_defect_report():
    from triage.loader import DATASET
    from triage.pipeline import build_graph, run_case

    graph = build_graph(LLMConfig(mode="ollama", retries=0), chat=_chat("not json"))
    r = run_case(graph, DATASET / "cases" / "D1-r01", "llm")
    assert r["prediction"]["label"] == "llm_error" and r["report"] is None


def test_cause_in_log_and_unknown():
    from triage.report import cause_in_log, says_unknown

    assert cause_in_log(_case(), ["parser.py"]) is True
    assert cause_in_log(_case(), ["cache.py"]) is False
    assert says_unknown("알 수 없음") and says_unknown("bulk_load()") and not says_unknown("sut/x.py:f")
