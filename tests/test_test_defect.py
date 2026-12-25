"""테스트 정보(요구사항, 테스트 코드)가 있는 케이스의 분류 (D-035)."""
import json

import pytest

from triage import llm_classifier
from triage.llm_classifier import RESPONSE_SCHEMA, SYSTEM_PROMPT, TEST_INFO_PROMPT, TEST_INFO_SCHEMA, LLMConfig
from triage.loader import load_case
from triage.pipeline import build_graph, run_case
from triage.rule_classifier import classify

OPTION_LOG = "TimeoutError: Locator.select_option: Timeout 5000ms exceeded.\n  - did not find some options"


def _case_dir(tmp_path, console="AssertionError: x", spec="요구사항 문장", source="page.click()"):
    folder = tmp_path / "case"
    folder.mkdir()
    (folder / "console.log").write_text(console, encoding="utf-8")
    for name, text in (("spec.txt", spec), ("test_source.txt", source)):
        if text is not None:
            (folder / name).write_text(text, encoding="utf-8")
    return folder


def _answer(label):
    return json.dumps({"reason": "이유", "label": label, "evidence": []})


@pytest.mark.parametrize(("spec", "source"), [(None, "code"), ("요구사항", None), (" ", "code")])
def test_needs_both_spec_and_source(tmp_path, spec, source):
    """하나만 있으면 테스트가 틀렸는지 알 수 없으므로 원래 세 라벨로만 분류한다."""
    case = load_case(_case_dir(tmp_path, OPTION_LOG, spec, source))
    assert not case.has_test_info
    assert classify(case).label == "environment"
    prediction = llm_classifier.classify(case, LLMConfig(retries=0), chat=lambda *_: (_answer("test_defect"), 1))
    assert prediction.label == "llm_error"


@pytest.mark.parametrize(
    ("log", "label"),
    [
        (OPTION_LOG, "test_defect"),
        ("TypeError: Page.select_option() missing 1 required positional argument", "test_defect"),
        ("Error: strict mode violation: locator resolved to 2 elements", "test_defect"),
        ("AssertionError: 기대와 다름", "product_defect"),
        ("서버 로그\nTypeError: 앱 안에서 난 예외\nAssertionError", "product_defect"),
        ("OSError: [Errno 28] No space left on device", "environment"),
    ],
)
def test_rules_with_test_info(tmp_path, log, label):
    assert classify(load_case(_case_dir(tmp_path, log))).label == label


def test_llm_gets_test_info_and_four_labels(tmp_path):
    seen = {}

    def chat(system, user, cfg):
        seen.update(system=system, user=user)
        return _answer("test_defect"), 1

    prediction = llm_classifier.classify(load_case(_case_dir(tmp_path)), LLMConfig(), chat=chat)
    assert prediction.label == "test_defect"
    assert seen["system"] == TEST_INFO_PROMPT
    assert "요구사항 문장" in seen["user"] and "page.click()" in seen["user"]


@pytest.mark.parametrize(
    ("spec", "prompt", "schema"),
    [("요구사항", TEST_INFO_PROMPT, TEST_INFO_SCHEMA), (None, SYSTEM_PROMPT, RESPONSE_SCHEMA)],
)
def test_ollama_request_uses_matching_prompt_and_schema(tmp_path, monkeypatch, spec, prompt, schema):
    sent = {}

    def fake_chat(system, user, cfg, schema=RESPONSE_SCHEMA):
        sent.update(system=system, schema=schema)
        return _answer("flaky"), 1

    monkeypatch.setattr(llm_classifier, "ollama_chat", fake_chat)
    case = load_case(_case_dir(tmp_path, spec=spec))
    llm_classifier.classify(case, LLMConfig(mode="ollama"))
    assert sent == {"system": prompt, "schema": schema}


def test_test_defect_gets_no_defect_report(tmp_path):
    result = run_case(build_graph(LLMConfig()), _case_dir(tmp_path, OPTION_LOG), "rule")
    assert result["prediction"]["label"] == "test_defect" and result["report"] is None
