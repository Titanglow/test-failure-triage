import json

import pytest

from triage.llm_classifier import LLMConfig, build_prompt, check_ollama, classify, parse_response
from triage.loader import Case, Failure


def _case(**kw):
    base = dict(case_id="X-r01", console="E   assert 1 == 2", system="[container] exit_code=1",
                junit_present=True, failures=[Failure("t::a", "failure", "AssertionError", "assert 1 == 2")])
    base.update(kw)
    return Case(**base)


def _cfg(**kw):
    return LLMConfig(**{"mode": "ollama", "retries": 2, **kw})


def _ok(label="flaky"):
    return json.dumps({"label": label, "reason": "r", "evidence": ["e"]})


def no_sleep(_):
    pass


@pytest.mark.parametrize("content,ok", [
    (_ok("environment"), True),
    ('{"label": "bug"}', False),
    ("not json", False),
    ("[1, 2]", False),
])
def test_parse_response(content, ok):
    if ok:
        assert parse_response(content)[0] == "environment"
    else:
        with pytest.raises(ValueError):
            parse_response(content)


def test_classify_success():
    p = classify(_case(), _cfg(), chat=lambda s, u, c: (_ok("flaky"), 900), sleep=no_sleep)
    assert (p.label, p.attempts, p.error, p.prompt_tokens) == ("flaky", 1, None, 900)
    assert p.warnings == []


def test_classify_retries_then_succeeds():
    calls = iter([TimeoutError("slow"), "not json", _ok("environment")])

    def chat(s, u, c):
        v = next(calls)
        if isinstance(v, Exception):
            raise v
        return v, None

    p = classify(_case(), _cfg(), chat=chat, sleep=no_sleep)
    assert (p.label, p.attempts, p.error) == ("environment", 3, None)


def test_classify_gives_up_as_llm_error():
    def chat(s, u, c):
        raise ConnectionError("down")

    p = classify(_case(), _cfg(retries=1), chat=chat, sleep=no_sleep)
    assert p.label == "llm_error" and p.attempts == 2 and "ConnectionError" in p.error


def test_num_ctx_overflow_warning():
    p = classify(_case(), _cfg(num_ctx=1000), chat=lambda s, u, c: (_ok(), 1000), sleep=no_sleep)
    assert p.label == "flaky" and "num_ctx" in p.warnings[0]


def test_prompt_mentions_missing_junit_and_records_truncation():
    case = _case(junit_present=False, failures=[], console="A" * 500)
    user, truncs = build_prompt(case, _cfg(console_max_chars=200))
    assert "junit.xml 없음" in user
    assert truncs[0].truncated and not truncs[1].truncated


def test_prompt_has_no_label_from_dataset():
    user, _ = build_prompt(_case(), _cfg())
    assert "product_defect" not in user and "flaky" not in user


def test_config_overrides(tmp_path):
    p = tmp_path / "s.yaml"
    p.write_text("mode: mock\nllm:\n  model: a\n  num_ctx: 4096\ntruncate:\n  console_max_chars: 10\n",
                 encoding="utf-8")
    cfg = LLMConfig.load(p, mode="ollama", model=None)
    assert (cfg.mode, cfg.model, cfg.num_ctx, cfg.console_max_chars) == ("ollama", "a", 4096, 10)


class _Resp:
    def __init__(self, body):
        self._body = body

    def raise_for_status(self):
        pass

    def json(self):
        return self._body


def test_check_ollama(monkeypatch):
    import requests

    monkeypatch.setattr(requests, "get", lambda *a, **k: _Resp({"models": [{"name": "qwen2.5:7b"}]}))
    assert check_ollama(_cfg(model="qwen2.5:7b")) is None
    assert "ollama pull" in check_ollama(_cfg(model="llama3.1:8b"))

    def down(*a, **k):
        raise requests.ConnectionError("x")

    monkeypatch.setattr(requests, "get", down)
    assert "연결할 수 없습니다" in check_ollama(_cfg())


def test_ollama_request_uses_schema_and_limits(monkeypatch):
    import requests

    from triage.llm_classifier import RESPONSE_SCHEMA, ollama_chat

    sent = {}

    def fake_post(url, json=None, timeout=None):
        sent.update(url=url, body=json, timeout=timeout)
        return _Resp({"message": {"content": _ok()}, "prompt_eval_count": 10})

    monkeypatch.setattr(requests, "post", fake_post)
    content, tokens = ollama_chat("s", "u", _cfg(num_ctx=4096, num_predict=256, timeout_sec=30))
    assert tokens == 10 and sent["timeout"] == 30
    assert sent["body"]["format"] == RESPONSE_SCHEMA
    assert RESPONSE_SCHEMA["properties"]["label"]["enum"] == ["product_defect", "environment", "flaky"]
    assert sent["body"]["options"] == {"num_ctx": 4096, "temperature": 0.0, "num_predict": 256}


def test_system_prompt_has_no_copyable_label_template():
    from triage.llm_classifier import SYSTEM_PROMPT

    assert "product_defect|environment|flaky" not in SYSTEM_PROMPT


def _capture_post(monkeypatch, body):
    import requests

    sent = {}

    def fake_post(url, json=None, timeout=None):
        sent["body"] = json
        return _Resp(body)

    monkeypatch.setattr(requests, "post", fake_post)
    return sent


def test_think_flag_only_for_thinking_models(monkeypatch):
    from triage.llm_classifier import ollama_chat

    sent = _capture_post(monkeypatch, {"message": {"content": _ok()}})
    ollama_chat("s", "u", _cfg())
    assert "think" not in sent["body"]
    ollama_chat("s", "u", _cfg(supports_thinking=True))
    assert sent["body"]["think"] is False


def test_empty_content_is_an_error(monkeypatch):
    from triage.llm_classifier import ollama_chat

    _capture_post(monkeypatch, {"message": {"content": "", "thinking": "x" * 900}, "done_reason": "length"})
    with pytest.raises(ValueError, match="빈 응답.*length.*900"):
        ollama_chat("s", "u", _cfg())


def test_model_capabilities(monkeypatch):
    from triage.llm_classifier import model_capabilities

    _capture_post(monkeypatch, {"capabilities": ["completion", "thinking"]})
    assert "thinking" in model_capabilities(_cfg())


def test_length_cutoff_is_reported(monkeypatch):
    from triage.llm_classifier import ollama_chat

    _capture_post(monkeypatch, {"message": {"content": '{"label": "flaky", "reas'}, "done_reason": "length"})
    with pytest.raises(ValueError, match="num_predict"):
        ollama_chat("s", "u", _cfg())
