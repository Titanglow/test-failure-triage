from triage.context import facts, render
from triage.llm_classifier import LLMConfig, build_prompt, classify
from triage.loader import Case, Failure
from triage.rule_classifier import classify_with_context

REC = {"scenario": "X", "retry": {"failed": True, "exit_code": 137, "infra_error": None},
       "unconstrained": {"failed": False, "exit_code": 0, "infra_error": None}}


def _oom_case():
    return Case(case_id="X-r01", console="collected 1 item", system="[container] exit_code=137",
                junit_present=False)


def _assert_case():
    return Case(case_id="Y-r01", console="E   assert 1 == 2", system="[container] exit_code=1",
                junit_present=True, failures=[Failure("t::a", "failure", "AssertionError", "assert 1 == 2")])


def test_facts_by_level_and_infra_error():
    assert facts(REC, 0) == {}
    assert facts(REC, 1) == {"retry": "failed"}
    assert facts(REC, 2) == {"retry": "failed", "unconstrained": "passed"}
    broken = {**REC, "retry": {"failed": False, "exit_code": None, "infra_error": "타임아웃"}}
    assert facts(broken, 1) == {"retry": None}          # 인프라 오류는 통과로 치지 않는다
    assert facts(None, 2) == {"retry": None, "unconstrained": None}
    assert "결과 없음" in render({"retry": None})


def test_render_does_not_reveal_original_constraint():
    text = render(facts(REC, 2))
    assert "--memory" not in text and "137" not in text


def test_rule_with_context():
    assert classify_with_context(_assert_case(), {"retry": "passed"}).label == "flaky"
    assert classify_with_context(_oom_case(), {"retry": "failed", "unconstrained": "passed"}).label == "environment"
    assert classify_with_context(_oom_case(), {"retry": "failed", "unconstrained": "failed"}).label == "product_defect"
    # 결정적이지 않은 정보(둘 다 결과 없음)는 로그 규칙 그대로
    assert classify_with_context(_assert_case(), {"retry": None, "unconstrained": None}).rule_id == "DEFECT_ASSERT"


def test_llm_prompt_gets_context_only_when_given():
    cfg = LLMConfig(mode="ollama")
    assert "재실행 정보" not in build_prompt(_assert_case(), cfg)[0]
    assert "재실행 정보" in build_prompt(_assert_case(), cfg, context="- x")[0]
    seen = {}

    def chat(system, user, cfg):
        seen["system"], seen["user"] = system, user
        return '{"label": "flaky", "reason": "r", "evidence": []}', 10

    classify(_assert_case(), cfg, chat=chat, context=render({"retry": "passed"}))
    assert "재실행 정보" in seen["system"] and "통과" in seen["user"]
