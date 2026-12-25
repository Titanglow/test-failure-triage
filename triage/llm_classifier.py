"""LLM 분류기 (Ollama / Mock).

- 입력은 규칙 기반과 같다: 실패 1회분의 junit.xml, console.log, system.log.
- 프롬프트에는 라벨의 일반적인 정의만 넣는다. 시나리오별 힌트는 넣지 않는다.
- 호출이 실패하면(타임아웃, 연결 오류, JSON 아님, 모르는 라벨) 재시도하고, 끝내 실패하면
  label="llm_error"로 남긴다. 다른 값으로 채우지 않는다 (docs/decisions.md D-018).
- Mock 모드는 GPU 없이 파이프라인이 끝까지 도는지 확인하는 용도다. Mock 결과는 LLM 정확도로
  보고하지 않는다.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass, field
from functools import partial
from pathlib import Path
from typing import Callable

import yaml

from triage.loader import ROOT, Case
from triage.rule_classifier import LABELS, TEST_DEFECT, labels_for
from triage.truncate import Truncation, head_tail

SYSTEM_PROMPT = """너는 Linux 테스트 실패를 트리아지하는 시니어 QA 엔지니어다.
실패한 테스트 1회분의 로그를 보고 원인을 아래 셋 중 하나로 분류한다.

- product_defect: 테스트 대상 코드의 결함. 실행 환경과 무관하게 같은 입력이면 매번 실패한다. 고칠 곳은 제품 코드다.
- environment: 실행 환경 문제. 코드는 정상이고 메모리·디스크·네트워크·CPU·ulimit 같은 환경 제약이나 설정 때문에 실패한다. 고칠 곳은 인프라·설정이다.
- flaky: 같은 코드·같은 환경에서도 실행할 때마다 결과가 달라지는 실패. 타이밍, 스레드 경합, 테스트 실행 순서 같은 비결정성이 원인이다.

에러 종류만 보고 정하지 말고, 진행 로그·스택·시스템 정보(종료 코드, cgroup, ulimit)까지 보고 원인을 추론하라.
같은 증상(OOM, 타임아웃, segfault, AssertionError)도 원인에 따라 라벨이 다를 수 있다.

반드시 JSON 객체 하나만 출력한다. 필드는 세 개다.
- label: product_defect, environment, flaky 중 정확히 하나의 문자열
- reason: 한두 문장 근거
- evidence: 로그에서 그대로 인용한 핵심 줄 1~3개의 배열 (각 줄은 120자 이내로)"""

# Ollama 구조화 출력: 응답을 이 스키마로 강제한다. 라벨은 세 값 중 하나만 나올 수 있다.
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "label": {"type": "string", "enum": list(LABELS)},
        "reason": {"type": "string"},
        "evidence": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["label", "reason", "evidence"],
}

# 요구사항과 테스트 코드가 함께 있는 케이스용 (D-035). 위 프롬프트와 수치는 그대로 둔다.
TEST_INFO_PROMPT = """너는 자동화 테스트 실패를 트리아지하는 시니어 QA 엔지니어다.
실패한 테스트 1회분의 로그, 요구사항과 테스트케이스, 실행한 테스트 코드를 보고 원인을 아래 넷 중 하나로 분류한다.
테스트케이스와 테스트 코드는 자동으로 만든 것이라 틀렸을 수 있다. 기준은 요구사항이다.

- product_defect: 제품의 결함. 테스트가 요구사항에 맞는 입력과 순서로 확인했는데 제품이 요구사항과 다르게 동작했다. 고칠 곳은 제품 코드다.
- test_defect: 테스트의 문제. 제품은 요구사항대로 동작했는데 테스트가 틀려서 실패했다. 고칠 곳은 테스트케이스나 테스트 코드다.
- environment: 실행 환경 문제. 메모리·디스크·네트워크 같은 환경 제약이나 설정 때문에 실패했다. 고칠 곳은 인프라·설정이다.
- flaky: 같은 코드·같은 환경에서도 실행할 때마다 결과가 달라지는 실패. 타이밍이나 실행 순서 같은 비결정성의 근거가 있어야 한다.

다음 순서로 판단한다.
1. 테스트 코드가 실제로 무엇을 입력하고 눌렀는지 읽는다. 빠뜨린 입력, 형식이 틀린 값, 다른 사용자, 제품에 없는 선택지가 있는지 본다.
2. 테스트의 기대결과가 요구사항과 맞는지 본다. 요구사항과 반대이거나 요구사항에 없는 것을 기대하면 test_defect다.
3. 로그에서 실패한 순간 제품이 실제로 한 일(메시지, 화면 내용)을 찾는다. 그 입력에 대해 요구사항이 정한 동작이면 test_defect, 요구사항에 어긋나면 product_defect다.
4. 확인하려던 것과 다른 이유로 거부됐거나, 확인할 단계까지 가지 못하고 테스트 코드에서 멈췄으면 보통 test_defect다.
타임아웃이라는 이유만으로 flaky나 environment로 정하지 않는다. 기대값과 다르다는 이유만으로 product_defect로 정하지 않는다.

반드시 JSON 객체 하나만 출력한다. 필드는 세 개다.
- reason: 한두 문장 근거. 테스트가 한 일, 제품이 한 일, 요구사항을 비교한다
- label: product_defect, test_defect, environment, flaky 중 정확히 하나의 문자열
- evidence: 로그에서 그대로 인용한 핵심 줄 1~3개의 배열 (각 줄은 120자 이내로)"""

TEST_INFO_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},  # 근거를 먼저 쓰고 라벨을 정하게 한다
        "label": {"type": "string", "enum": [*LABELS, TEST_DEFECT]},
        "evidence": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["reason", "label", "evidence"],
}


@dataclass
class LLMConfig:
    mode: str = "mock"
    base_url: str = "http://localhost:11434"
    model: str = "qwen2.5:7b"
    num_ctx: int = 8192
    temperature: float = 0.0
    timeout_sec: float = 120
    retries: int = 2
    num_predict: int = 1024         # 응답 토큰 상한 (끝없이 생성하는 경우 방지)
    think: bool = False             # 생각(thinking) 모델의 생각 단계를 켤지. 끄면 바로 답한다
    supports_thinking: bool = False # 실행 전에 /api/show 로 확인해 채운다
    console_max_chars: int = 12000
    system_max_chars: int = 4000
    test_info_max_chars: int = 6000  # 요구사항·테스트케이스와 테스트 코드 각각

    @classmethod
    def load(cls, path: Path = ROOT / "config" / "settings.yaml", **overrides) -> "LLMConfig":
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        llm, tr = data.get("llm", {}), data.get("truncate", {})
        cfg = cls(mode=data.get("mode", "mock"),
                  **{k: llm[k] for k in ("base_url", "model", "num_ctx", "temperature",
                                         "timeout_sec", "retries", "num_predict", "think") if k in llm},
                  **{k: tr[k] for k in ("console_max_chars", "system_max_chars", "test_info_max_chars") if k in tr})
        # 컨테이너 안에서는 호스트의 Ollama 주소가 다르다 (예: http://host.docker.internal:11434)
        if os.environ.get("OLLAMA_BASE_URL"):
            cfg.base_url = os.environ["OLLAMA_BASE_URL"]
        for k, v in overrides.items():
            if v is not None:
                setattr(cfg, k, v)
        return cfg


@dataclass
class LLMPrediction:
    case_id: str
    label: str                      # labels_for(case) 중 하나 또는 "llm_error"
    reason: str = ""
    evidence: list[str] = field(default_factory=list)
    error: str | None = None
    attempts: int = 0
    latency_sec: float = 0.0
    prompt_chars: int = 0
    prompt_tokens: int | None = None   # Ollama prompt_eval_count
    warnings: list[str] = field(default_factory=list)
    truncation: list[dict] = field(default_factory=list)
    model: str = ""


CONTEXT_NOTE = """
아래에 "재실행 정보"가 주어지면 로그와 함께 판단 근거로 쓴다.
같은 조건에서 다시 돌렸을 때 결과가 달라지는지, 제한을 푼 환경에서도 실패하는지는 원인을 가르는 단서다."""


def build_prompt(case: Case, cfg: LLMConfig, context: str | None = None) -> tuple[str, list[Truncation]]:
    console, t1 = head_tail(case.console, cfg.console_max_chars, "console.log")
    system, t2 = head_tail(case.system, cfg.system_max_chars, "system.log")
    if case.junit_present:
        junit = "\n".join(f"- {f.test} [{f.kind}] {f.type}: {f.message}" for f in case.failures) or "- (실패 항목 없음)"
        if case.passed:
            junit += "\n" + "\n".join(f"- {p} [passed]" for p in case.passed)
    else:
        junit = "(junit.xml 없음: pytest 프로세스가 결과를 쓰기 전에 종료됨)"
    user = (f"## junit 요약\n{junit}\n\n"
            f"## console.log\n```\n{console}\n```\n\n"
            f"## system.log\n```\n{system}\n```")
    if context:
        user += f"\n\n## 재실행 정보\n{context}"
    truncations = [t1, t2]
    if case.has_test_info:
        spec, t3 = head_tail(case.spec, cfg.test_info_max_chars, "spec.txt")
        source, t4 = head_tail(case.test_source, cfg.test_info_max_chars, "test_source.txt")
        user = f"## 요구사항과 테스트케이스\n{spec}\n\n## 테스트 코드\n```\n{source}\n```\n\n{user}"
        truncations += [t3, t4]
    return user, truncations


def parse_response(content: str, labels: tuple[str, ...] = LABELS) -> tuple[str, str, list[str]]:
    """모델 응답(JSON 문자열)에서 (label, reason, evidence). 형식이 틀리면 ValueError."""
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON 아님: {content[:80]!r}") from e
    if not isinstance(data, dict):
        raise ValueError("JSON 객체가 아님")
    label = str(data.get("label", "")).strip()
    if label not in labels:
        raise ValueError(f"모르는 라벨: {label!r}")
    evidence = data.get("evidence") or []
    if not isinstance(evidence, list):
        evidence = [str(evidence)]
    return label, str(data.get("reason", "")), [str(e) for e in evidence]


# ---- 모델 호출 ----
# chat(system, user, cfg) -> (content, prompt_tokens | None)
ChatFn = Callable[[str, str, LLMConfig], tuple[str, int | None]]


def ollama_chat(system: str, user: str, cfg: LLMConfig,
                schema: dict = RESPONSE_SCHEMA) -> tuple[str, int | None]:
    import requests

    payload = {"model": cfg.model, "stream": False, "format": schema,
               "messages": [{"role": "system", "content": system},
                            {"role": "user", "content": user}],
               "options": {"num_ctx": cfg.num_ctx, "temperature": cfg.temperature,
                           "num_predict": cfg.num_predict}}
    if cfg.supports_thinking:
        # 생각 모델은 생각에 토큰을 다 쓰고 빈 답을 낼 수 있다 (D-024)
        payload["think"] = cfg.think
    resp = requests.post(f"{cfg.base_url.rstrip('/')}/api/chat", json=payload,
                         timeout=cfg.timeout_sec)
    resp.raise_for_status()
    body = resp.json()
    msg = body.get("message", {})
    content = msg.get("content", "")
    if not content.strip():
        thinking = len(msg.get("thinking") or "")
        raise ValueError(f"빈 응답 (done_reason={body.get('done_reason')}, 생각 {thinking}자)")
    if body.get("done_reason") == "length":
        raise ValueError(f"응답 상한(num_predict={cfg.num_predict}) 도달로 잘림 ({len(content)}자)")
    return content, body.get("prompt_eval_count")


def model_capabilities(cfg: LLMConfig) -> list[str]:
    """Ollama /api/show 의 capabilities (예: completion, thinking, tools). 못 읽으면 빈 목록."""
    import requests

    try:
        resp = requests.post(f"{cfg.base_url.rstrip('/')}/api/show", json={"model": cfg.model}, timeout=10)
        resp.raise_for_status()
        return list(resp.json().get("capabilities") or [])
    except Exception:
        return []


def check_ollama(cfg: LLMConfig) -> str | None:
    """Ollama에 연결되고 모델이 받아져 있는지. 문제가 있으면 안내 문구."""
    import requests

    try:
        resp = requests.get(f"{cfg.base_url.rstrip('/')}/api/tags", timeout=5)
        resp.raise_for_status()
    except Exception as e:
        return (f"Ollama({cfg.base_url})에 연결할 수 없습니다: {type(e).__name__}. "
                "Ollama가 실행 중인지 확인하세요 (예: ollama serve).")
    names = {m.get("name", "") for m in resp.json().get("models", [])}
    if cfg.model not in names and f"{cfg.model}:latest" not in names:
        have = ", ".join(sorted(names)) or "없음"
        return f"모델 {cfg.model}이(가) 없습니다. ollama pull {cfg.model} 로 받으세요. (설치된 모델: {have})"
    return None


def mock_chat(system: str, user: str, cfg: LLMConfig) -> tuple[str, int | None]:
    """GPU 없이 파이프라인 확인용. 항상 같은 형식의 응답을 돌려준다(내용은 의미 없음)."""
    return json.dumps({"label": "product_defect", "reason": "mock 응답",
                       "evidence": ["mock"]}, ensure_ascii=False), None


def classify(case: Case, cfg: LLMConfig, chat: ChatFn | None = None,
             sleep: Callable[[float], None] = time.sleep, context: str | None = None) -> LLMPrediction:
    if chat is None:
        chat = mock_chat
        if cfg.mode != "mock":
            schema = TEST_INFO_SCHEMA if case.has_test_info else RESPONSE_SCHEMA
            chat = partial(ollama_chat, schema=schema)
    user, truncs = build_prompt(case, cfg, context)
    system = (TEST_INFO_PROMPT if case.has_test_info else SYSTEM_PROMPT) + (CONTEXT_NOTE if context else "")
    pred = LLMPrediction(case_id=case.case_id, label="llm_error",
                         model="mock" if cfg.mode == "mock" else cfg.model,
                         prompt_chars=len(system) + len(user),
                         truncation=[{**asdict(t), "truncated": t.truncated} for t in truncs])
    started = time.monotonic()
    last_error = None
    for attempt in range(1, cfg.retries + 2):
        pred.attempts = attempt
        try:
            content, tokens = chat(system, user, cfg)
            pred.prompt_tokens = tokens
            if tokens is not None and tokens >= cfg.num_ctx:
                pred.warnings.append(
                    f"prompt_tokens({tokens}) >= num_ctx({cfg.num_ctx}): 모델이 프롬프트 앞부분을 잘랐을 수 있음")
            pred.label, pred.reason, pred.evidence = parse_response(content, labels_for(case))
            pred.error = None
            break
        except Exception as e:  # 네트워크·타임아웃·형식 오류 모두 재시도 대상
            last_error = f"{type(e).__name__}: {e}"
            pred.error = last_error
            if attempt <= cfg.retries:
                sleep(min(2 ** (attempt - 1), 8))
    pred.latency_sec = round(time.monotonic() - started, 2)
    if pred.error:
        pred.label = "llm_error"
    return pred
