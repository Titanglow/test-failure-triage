"""결함 리포트 초안 생성 (2단계).

나누는 기준 (docs/decisions.md D-027):
- 재현 스텝·재현율·실행 환경은 하네스 기록(labels.jsonl, registry.yaml)에서 코드로 만든다.
  LLM이 지어낼 여지를 두지 않는다.
- LLM은 실패 1회분 로그만 보고 제목·원인 요약·의심 위치·근거 인용을 쓴다.
  분류기와 같은 입력이며 재실행 통계는 주지 않는다.
- 근거 인용이 실제 로그에 있는지, 의심 위치가 실제 결함 파일을 가리키는지 코드로 잰다.
- LLM 호출이 끝내 실패하면 llm_error로 남기고, 템플릿 문장으로 채우지 않는다.
"""
from __future__ import annotations

import argparse
import functools
import json
import re
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

from triage.loader import DATASET, ROOT, Case, load_case, load_labels
from triage.llm_classifier import ChatFn, LLMConfig, build_prompt

IMAGE = "test-failure-triage-sut:latest"

REPORT_PROMPT = """너는 Linux 테스트 실패를 분석해 결함 리포트를 쓰는 시니어 QA 엔지니어다.
아래 실패는 제품 코드 결함으로 분류되었다. 실패한 테스트 1회분의 로그만 보고 리포트 초안을 쓴다.

- 로그에 없는 사실은 쓰지 않는다. 추측이면 "추정"이라고 쓴다.
- 의심 위치는 스택 트레이스·로그에 나온 파일과 함수 이름으로 쓴다 (예: sut/foo.py:bar).
  로그로 알 수 없으면 "알 수 없음"이라고 쓴다.

반드시 JSON 객체 하나만 출력한다. 필드는 네 개다.
- title: 결함 리포트 제목. 증상과 위치를 담아 한 줄 (80자 이내)
- cause_summary: 원인 요약 2~3문장. 무엇이 어떻게 잘못되어 이 실패가 났는지
- suspected_location: 의심되는 파일:함수
- evidence: 로그에서 그대로 복사한 핵심 줄 1~3개의 배열 (각 줄은 120자 이내로)"""

REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "cause_summary": {"type": "string"},
        "suspected_location": {"type": "string"},
        "evidence": {"type": "array", "items": {"type": "string"}, "maxItems": 3},
    },
    "required": ["title", "cause_summary", "suspected_location", "evidence"],
}


@dataclass
class DefectReport:
    case_id: str
    model: str
    title: str = ""
    cause_summary: str = ""
    suspected_location: str = ""
    evidence: list[str] = field(default_factory=list)
    repro_steps: list[str] = field(default_factory=list)   # 하네스 기록에서 만든 것
    environment: list[str] = field(default_factory=list)   # 하네스 기록에서 만든 것
    error: str | None = None
    attempts: int = 0
    latency_sec: float = 0.0
    prompt_tokens: int | None = None
    # 측정값
    evidence_grounded: int = 0
    location_hit: bool | None = None   # 정답 결함 파일이 정해진 케이스만 True/False
    cause_in_log: bool | None = None   # 정답 결함 파일 이름이 로그에 나오는지


# ---- 하네스 기록 → 재현 스텝 ----

def _exit_code(system_log: str) -> str | None:
    m = re.findall(r"\[container\] exit_code=(\S+)", system_log)
    return m[-1] if m else None


def build_repro(label: dict, scenario: dict, case: Case) -> tuple[list[str], list[str]]:
    """(재현 스텝, 실행 환경). 모두 기록된 값에서만 만든다."""
    flags = " ".join(label["induced_by"].get("docker", []))
    args = " ".join(label["induced_by"].get("pytest_args", []))
    run = " ".join(x for x in ["docker run --rm -v <결과 폴더>:/out", flags, IMAGE, label["nodeid"],
                               str(scenario.get("timeout_sec", 60)), args] if x)
    steps = [f"저장소를 커밋 `{label['git_sha']}`로 받는다.",
             f"`docker build -t {IMAGE} -f harness/Dockerfile .`",
             f"`{run}`"]
    first = case.failures[0] if case.failures else None
    if first:
        msg = first.message.splitlines()[0][:160] if first.message else ""
        steps.append("실제 결과: " + (f"`{first.type}` " if first.type else "") + f"`{msg}`")
    else:
        steps.append("실제 결과: junit.xml 없음 (pytest 프로세스가 결과를 쓰기 전에 종료)")
    code = _exit_code(case.system)
    if code:
        steps[-1] += f" (컨테이너 종료 코드 {code})"
    rr = label["rerun"]
    env = [f"재현율: {rr['failed']}/{rr['runs']}회 실패"]
    if rr.get("baseline_failed") is not None:
        env.append("제약 없이 실행: " + ("실패" if rr["baseline_failed"] else "통과"))
    env.append("docker 제약: " + (flags or "없음"))
    return steps, env


# ---- 측정 ----

def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def count_grounded(evidence: list[str], case: Case) -> int:
    """근거 인용 중 실제 입력 로그에 그대로(공백만 무시) 있는 줄 수."""
    corpus = _norm("\n".join([case.console, case.system,
                              *(f"{f.type}: {f.message}" for f in case.failures)]))
    return sum(1 for e in evidence if _norm(e) and _norm(e) in corpus)


_PATH = re.compile(r"[\w./-]+\.(?:py|c)\b")


def _files(text: str) -> set[str]:
    """텍스트에 나온 소스 파일 이름(경로 마지막 부분). test_parser.py 는 parser.py 가 아니다."""
    return {m.rsplit("/", 1)[-1] for m in _PATH.findall(text)}


def location_hit(location: str, cause_files: list[str] | None) -> bool | None:
    if not cause_files:
        return None
    return bool(_files(location) & set(cause_files))


def cause_in_log(case: Case, cause_files: list[str] | None) -> bool | None:
    """정답 결함 파일 이름이 입력 로그에 한 번이라도 나오는지. 안 나오면 로그만으로는 위치를 알 수 없다."""
    if not cause_files:
        return None
    return bool(_files(case.console + "\n" + case.system) & set(cause_files))


def says_unknown(location: str) -> bool:
    return "알 수 없음" in location or not _files(location)


# ---- 생성 ----

def parse_report(content: str) -> dict:
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON 아님: {content[:80]!r}") from e
    if not isinstance(data, dict) or not str(data.get("title", "")).strip():
        raise ValueError("title 없음")
    ev = data.get("evidence") or []
    return {"title": str(data["title"]).strip(),
            "cause_summary": str(data.get("cause_summary", "")).strip(),
            "suspected_location": str(data.get("suspected_location", "")).strip(),
            "evidence": [str(e) for e in (ev if isinstance(ev, list) else [ev])]}


def mock_report_chat(system: str, user: str, cfg: LLMConfig) -> tuple[str, int | None]:
    """GPU 없이 흐름 확인용. 내용은 의미 없음."""
    return json.dumps({"title": "mock 리포트", "cause_summary": "mock",
                       "suspected_location": "알 수 없음", "evidence": ["mock"]},
                      ensure_ascii=False), None


def generate(case: Case, label: dict | None, scenario: dict | None, cfg: LLMConfig,
             chat: ChatFn | None = None,
             sleep: Callable[[float], None] = time.sleep) -> DefectReport:
    if chat is None:
        if cfg.mode == "mock":
            chat = mock_report_chat
        else:
            from triage.llm_classifier import ollama_chat
            chat = functools.partial(ollama_chat, schema=REPORT_SCHEMA)
    user, _ = build_prompt(case, cfg)
    rep = DefectReport(case_id=case.case_id, model="mock" if cfg.mode == "mock" else cfg.model)
    if label and scenario:
        rep.repro_steps, rep.environment = build_repro(label, scenario, case)
    else:
        # 하네스 밖에서 들어온 로그: 기록이 없으면 재현 스텝을 지어내지 않는다
        test = case.failures[0].test if case.failures else "(알 수 없음)"
        rep.repro_steps = [f"하네스 기록 없음. 실패한 테스트: `{test}`. 재현 명령은 직접 확인해야 함."]
    started = time.monotonic()
    for attempt in range(1, cfg.retries + 2):
        rep.attempts = attempt
        try:
            content, rep.prompt_tokens = chat(REPORT_PROMPT, user, cfg)
            for k, v in parse_report(content).items():
                setattr(rep, k, v)
            rep.error = None
            break
        except Exception as e:
            rep.error = f"{type(e).__name__}: {e}"
            if attempt <= cfg.retries:
                sleep(min(2 ** (attempt - 1), 8))
    rep.latency_sec = round(time.monotonic() - started, 2)
    if rep.error is None:
        rep.evidence_grounded = count_grounded(rep.evidence, case)
        rep.location_hit = location_hit(rep.suspected_location, (scenario or {}).get("cause_files"))
    rep.cause_in_log = cause_in_log(case, (scenario or {}).get("cause_files"))
    return rep


# ---- 출력 ----

def summarize(reports: list[DefectReport]) -> dict:
    ok = [r for r in reports if r.error is None]
    hits = [r for r in ok if r.location_hit is not None]
    visible = [r for r in reports if r.cause_in_log]
    hidden = [r for r in reports if r.cause_in_log is False]
    return {"cases": len(reports), "llm_error": len(reports) - len(ok),
            "visible_total": len(visible),
            "visible_hit": sum(1 for r in visible if r.error is None and r.location_hit),
            "hidden_total": len(hidden),
            "hidden_unknown": sum(1 for r in hidden if r.error is None and says_unknown(r.suspected_location)),
            "evidence_total": sum(len(r.evidence) for r in ok),
            "evidence_grounded": sum(r.evidence_grounded for r in ok),
            "location_hit": sum(1 for r in hits if r.location_hit),
            "location_total": len(reports),
            "avg_latency_sec": round(sum(r.latency_sec for r in ok) / len(ok), 1) if ok else None}


def _yn(v: bool | None) -> str:
    return "-" if v is None else ("있음" if v else "없음")


def render_markdown(reports: list[DefectReport], s: dict, cfg: LLMConfig) -> str:
    name = "Mock, 내용 의미 없음" if cfg.mode == "mock" else cfg.model
    lines = [f"## 결함 리포트 초안 ({name})", "",
             f"- 대상: 정답이 결함인 케이스 {s['cases']}개 (분류기 결과와 무관하게 리포트 품질만 봄)",
             f"- 의심 위치 적중: {s['location_hit']}/{s['location_total']} "
             "(의심 위치의 파일 이름이 실제 결함 파일과 같은지)",
             f"  - 결함 파일이 로그에 나온 케이스: {s['visible_hit']}/{s['visible_total']} 적중",
             f"  - 결함 파일이 로그에 안 나온 케이스: {s['hidden_unknown']}/{s['hidden_total']}만 "
             "'알 수 없음'으로 답함 (나머지는 로그에 없는 위치를 지목)",
             f"- 근거 인용 일치: {s['evidence_grounded']}/{s['evidence_total']}줄 "
             "(인용한 줄이 입력 로그에 그대로 있는지, 공백만 무시)",
             f"- LLM 실패(llm_error): {s['llm_error']}건 (적중 실패로 셈)", "",
             "| 케이스 | 결함 파일이 로그에 | 제목 | 의심 위치 | 적중 | 근거 일치 |",
             "|---|---|---|---|---|---|"]
    for r in reports:
        if r.error:
            lines.append(f"| {r.case_id} | {_yn(r.cause_in_log)} | LLM 실패: {r.error[:60]} | | X | |")
        else:
            hit = "-" if r.location_hit is None else ("O" if r.location_hit else "X")
            lines.append(f"| {r.case_id} | {_yn(r.cause_in_log)} | {r.title} | `{r.suspected_location}` | {hit} | "
                         f"{r.evidence_grounded}/{len(r.evidence)} |")
    for r in reports:
        lines += ["", f"### {r.case_id}: {r.title or '(LLM 실패)'}", ""]
        if r.error:
            lines += [f"- LLM 실패: `{r.error}`", ""]
        else:
            lines += [f"**원인 요약 (LLM)**: {r.cause_summary}", "",
                      f"**의심 위치 (LLM)**: `{r.suspected_location}`", "",
                      "**근거 (LLM 인용)**", *[f"- `{e}`" for e in r.evidence], ""]
        lines += ["**재현 스텝 (하네스 기록)**", *[f"{i}. {x}" for i, x in enumerate(r.repro_steps, 1)],
                  "", "**실행 환경 (하네스 기록)**", *[f"- {x}" for x in r.environment]]
    lines += ["", "### 실행 정보", "",
              f"- 모드: {cfg.mode}, 모델: {name}, num_ctx {cfg.num_ctx}, temperature {cfg.temperature}, "
              f"타임아웃 {cfg.timeout_sec}초, 재시도 {cfg.retries}회, 응답 상한 {cfg.num_predict}토큰",
              f"- 응답 시간(성공 건): 평균 {s['avg_latency_sec']}초", ""]
    return "\n".join(lines)


def run(cfg: LLMConfig, dataset: Path = DATASET, progress: bool = True,
        chat: ChatFn | None = None) -> list[DefectReport]:
    from harness.run_scenarios import load_registry

    scenarios = {s["id"]: s for s in load_registry(ROOT / "scenarios" / "registry.yaml")}
    out = []
    for cid, label in sorted(load_labels(dataset).items()):
        if label["label"] != "product_defect":
            continue
        case = load_case(dataset / "cases" / cid)
        rep = generate(case, label, scenarios[label["scenario"]], cfg, chat=chat)
        if progress:
            status = f"ERROR {rep.error}" if rep.error else rep.suspected_location
            print(f"[{cid}] {status} ({rep.latency_sec}s, 시도 {rep.attempts})")
        out.append(rep)
    return out


def rescore(out: Path, dataset: Path = DATASET) -> list[Path]:
    """저장된 리포트(JSON)의 측정값만 다시 계산한다. LLM은 다시 부르지 않는다."""
    from harness.run_scenarios import load_registry

    scenarios = {s["id"]: s for s in load_registry(ROOT / "scenarios" / "registry.yaml")}
    labels = load_labels(dataset)
    done = []
    for path in sorted(out.glob("defect_reports_*.json")):
        if path.stem.endswith("_mock"):
            continue
        reports = []
        for d in json.loads(path.read_text(encoding="utf-8"))["reports"]:
            r = DefectReport(**{k: v for k, v in d.items() if k in DefectReport.__dataclass_fields__})
            case = load_case(dataset / "cases" / r.case_id)
            cf = scenarios[labels[r.case_id]["scenario"]].get("cause_files")
            if r.error is None:
                r.evidence_grounded = count_grounded(r.evidence, case)
                r.location_hit = location_hit(r.suspected_location, cf)
            r.cause_in_log = cause_in_log(case, cf)
            reports.append(r)
        cfg = LLMConfig.load(mode="ollama", model=reports[0].model)
        _write(out, path.stem, reports, cfg, echo=False)
        done.append(path)
    return done


def _write(out: Path, stem: str, reports: list[DefectReport], cfg: LLMConfig, echo: bool = True) -> None:
    s = summarize(reports)
    md = render_markdown(reports, s, cfg)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{stem}.md").write_text(md, encoding="utf-8")
    (out / f"{stem}.json").write_text(json.dumps(
        {"summary": s, "reports": [asdict(r) for r in reports]}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    if echo:
        print(md)


def main(argv: list[str] | None = None) -> int:
    from triage.evaluate import _slug

    ap = argparse.ArgumentParser(description="결함 리포트 초안 생성")
    ap.add_argument("--mode", choices=["mock", "ollama"])
    ap.add_argument("--model")
    ap.add_argument("--base-url")
    ap.add_argument("--out", default=str(ROOT / "reports"))
    ap.add_argument("--rescore", action="store_true", help="저장된 리포트의 측정값만 다시 계산 (LLM 호출 없음)")
    args = ap.parse_args(argv)
    if args.rescore:
        for p in rescore(Path(args.out)):
            print(f"다시 계산: {p.name}")
        return 0
    cfg = LLMConfig.load(mode=args.mode, model=args.model, base_url=args.base_url)
    if cfg.mode == "ollama":
        from triage.llm_classifier import check_ollama, model_capabilities

        problem = check_ollama(cfg)
        if problem:
            print(problem)
            return 1
        cfg.supports_thinking = "thinking" in model_capabilities(cfg)
    reports = run(cfg)
    stem = "defect_reports_mock" if cfg.mode == "mock" else f"defect_reports_{_slug(cfg.model)}"
    _write(Path(args.out), stem, reports, cfg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
