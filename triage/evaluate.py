"""분류 결과를 정답과 비교해 전체·클래스별·난이도별 정확도와 혼동행렬을 낸다.

사용 예:
  python -m triage.evaluate --classifier rule
  python -m triage.evaluate --classifier llm --mode ollama --model qwen2.5:7b
  python -m triage.evaluate --classifier llm --mode mock      # GPU 없이 파이프라인 확인
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from triage.loader import DATASET, ROOT, load_cases, load_labels
from triage.rule_classifier import LABELS

PRED_COLUMNS = (*LABELS, "unknown", "llm_error")
SHORT = {"product_defect": "결함", "environment": "환경", "flaky": "플래키", "unknown": "판정 불가",
         "llm_error": "LLM 실패"}


def confusion(pairs: list[tuple[str, str]]) -> dict[str, dict[str, int]]:
    """{정답: {예측: 개수}}"""
    m = {t: {p: 0 for p in PRED_COLUMNS} for t in LABELS}
    for truth, pred in pairs:
        m[truth][pred if pred in PRED_COLUMNS else "unknown"] += 1
    return m


def accuracy(pairs: list[tuple[str, str]]) -> tuple[int, int]:
    return sum(t == p for t, p in pairs), len(pairs)


def summarize(rows: list[dict]) -> dict:
    pairs = [(r["truth"], r["pred"]) for r in rows]
    out = {"overall": accuracy(pairs), "per_class": {}, "per_difficulty": {},
           "confusion": confusion(pairs)}
    for label in LABELS:
        out["per_class"][label] = accuracy([p for p in pairs if p[0] == label])
    for diff in ("easy", "ambiguous"):
        out["per_difficulty"][diff] = accuracy(
            [(r["truth"], r["pred"]) for r in rows if r["difficulty"] == diff])
    return out


def _pct(c: int, n: int) -> str:
    return f"{c}/{n} ({c / n:.0%})" if n else "-"


def render_markdown(name: str, rows: list[dict], s: dict) -> str:
    lines = [f"## {name}", "",
             f"- 전체 정확도: {_pct(*s['overall'])}",
             "- 클래스별: " + ", ".join(f"{SHORT[k]} {_pct(*v)}" for k, v in s["per_class"].items()),
             f"- 난이도별: 쉬움 {_pct(*s['per_difficulty']['easy'])}, "
             f"애매함 {_pct(*s['per_difficulty']['ambiguous'])}", "",
             "### 혼동행렬 (행: 정답, 열: 예측)", "",
             "| 정답 \\ 예측 | " + " | ".join(SHORT[p] for p in PRED_COLUMNS) + " |",
             "|---|" + "---|" * len(PRED_COLUMNS)]
    for t in LABELS:
        lines.append(f"| {SHORT[t]} | " + " | ".join(str(s["confusion"][t][p]) for p in PRED_COLUMNS) + " |")
    lines += ["", "### 케이스별", "", "| 케이스 | 난이도 | 정답 | 예측 | 근거 |", "|---|---|---|---|---|"]
    for r in rows:
        mark = "O" if r["truth"] == r["pred"] else "X"
        ev = r.get("evidence") or ""
        if isinstance(ev, list):
            ev = " / ".join(ev)
        ev = ev.replace("|", "\\|").replace("`", "'").replace("\n", " ")[:80]
        head = r.get("rule_id") or r.get("error") or ""
        lines.append(f"| {r['case_id']} | {r['difficulty']} | {SHORT[r['truth']]} | "
                     f"{SHORT.get(r['pred'], r['pred'])} {mark} | {head} `{ev}` |")
    return "\n".join(lines) + "\n"


def _facts(labels: dict, case_id: str, level: int, retries: dict) -> dict:
    from triage.context import facts

    return facts(retries.get(labels[case_id]["scenario"]), level) if level else {}


def run_rule(dataset: Path = DATASET, level: int = 0) -> list[dict]:
    from triage.context import load_retries
    from triage.rule_classifier import classify, classify_with_context

    labels = load_labels(dataset)
    retries = load_retries(dataset) if level else {}
    rows = []
    for case in load_cases(dataset):
        if case.case_id not in labels:
            continue
        f = _facts(labels, case.case_id, level, retries)
        p = classify_with_context(case, f) if level else classify(case)
        rows.append({**asdict(p), "truth": labels[case.case_id]["label"], "pred": p.label,
                     "difficulty": labels[case.case_id]["difficulty"], **({"context": f} if level else {})})
    return rows


def run_llm(cfg, dataset: Path = DATASET, progress: bool = True, level: int = 0) -> list[dict]:
    from triage.context import load_retries, render
    from triage.llm_classifier import classify

    labels = load_labels(dataset)
    retries = load_retries(dataset) if level else {}
    rows = []
    for case in load_cases(dataset):
        if case.case_id not in labels:
            continue
        f = _facts(labels, case.case_id, level, retries)
        p = classify(case, cfg, context=render(f) if level else None)
        if progress:
            note = f" ERROR {p.error}" if p.error else ""
            print(f"[{case.case_id}] {p.label} ({p.latency_sec}s, 시도 {p.attempts}){note}", flush=True)
        rows.append({**asdict(p), "truth": labels[case.case_id]["label"], "pred": p.label,
                     "difficulty": labels[case.case_id]["difficulty"], **({"context": f} if level else {})})
    return rows


CONTEXT_NAMES = {1: "+ 같은 조건 재실행 1회", 2: "+ 같은 조건 재실행 1회 + 제한 푼 환경 1회"}


def llm_notes(rows: list[dict], cfg) -> str:
    errors = sum(r["pred"] == "llm_error" for r in rows)
    truncated = sorted({t["source"] for r in rows for t in r["truncation"] if t["truncated"]})
    warns = [f"{r['case_id']}: {w}" for r in rows for w in r["warnings"]]
    tokens = [r["prompt_tokens"] for r in rows if r.get("prompt_tokens")]
    lat = [r["latency_sec"] for r in rows if r["pred"] != "llm_error"]
    lines = ["", "### 실행 정보", "",
             f"- 모드: {cfg.mode}, 모델: {cfg.model if cfg.mode != 'mock' else 'mock'}, "
             f"num_ctx {cfg.num_ctx}, temperature {cfg.temperature}, "
             f"타임아웃 {cfg.timeout_sec}초, 재시도 {cfg.retries}회, 응답 상한 {cfg.num_predict}토큰, "
             f"출력 형식: JSON 스키마(라벨 3종 enum)"
             + (f", 생각 모델(think={cfg.think})" if cfg.supports_thinking else ""),
             f"- LLM 실패(llm_error): {errors}건 (오답으로 셈, 다른 값으로 채우지 않음)",
             f"- 로그 자르기: head_tail, console {cfg.console_max_chars}자 / system {cfg.system_max_chars}자 한도. "
             + (f"잘린 소스: {', '.join(truncated)}" if truncated else "잘린 케이스 없음")]
    if tokens:
        lines.append(f"- 프롬프트 토큰: 최소 {min(tokens)}, 최대 {max(tokens)}")
    if lat:
        lines.append(f"- 응답 시간(성공 건): 평균 {sum(lat) / len(lat):.1f}초, 최대 {max(lat):.1f}초")
    if warns:
        lines += ["- 경고:"] + [f"  - {w}" for w in warns]
    if cfg.mode == "mock":
        lines.append("- **Mock 결과는 파이프라인 확인용이며 LLM 정확도가 아닙니다.**")
    return "\n".join(lines) + "\n"


def _slug(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "-" for c in name)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--classifier", choices=["rule", "llm"], default="rule")
    ap.add_argument("--mode", choices=["mock", "ollama"], help="llm: settings.yaml의 mode 덮어씀")
    ap.add_argument("--model", help="llm: settings.yaml의 model 덮어씀")
    ap.add_argument("--base-url", help="llm: Ollama 주소")
    ap.add_argument("--out", default=str(ROOT / "reports"))
    ap.add_argument("--context", type=int, choices=[0, 1, 2], default=0,
                    help="추가 정보: 0=로그만, 1=+같은 조건 재실행, 2=+제한 푼 환경 (dataset/retries.jsonl 필요)")
    args = ap.parse_args(argv)
    level = args.context
    if level:
        from triage.context import load_retries
        if not load_retries():
            print("dataset/retries.jsonl 이 없습니다. 먼저 python -m harness.record_retries 를 실행하세요.")
            return 1
    suffix = f"_ctx{level}" if level else ""
    tail = f" [{CONTEXT_NAMES[level]}]" if level else ""

    if args.classifier == "rule":
        rows = run_rule(level=level)
        name, stem, extra = "규칙 기반 분류기" + tail, "rule_results" + suffix, ""
    else:
        from triage.llm_classifier import LLMConfig

        cfg = LLMConfig.load(mode=args.mode, model=args.model, base_url=args.base_url)
        if cfg.mode == "ollama":
            from triage.llm_classifier import check_ollama

            problem = check_ollama(cfg)
            if problem:
                print(problem)
                return 1
            from triage.llm_classifier import model_capabilities

            cfg.supports_thinking = "thinking" in model_capabilities(cfg)
        rows = run_llm(cfg, level=level)
        if cfg.mode == "mock":
            name, stem = "LLM 분류기 (Mock, 정확도 아님)" + tail, "llm_mock_results" + suffix
        else:
            name, stem = f"LLM 분류기 ({cfg.model})" + tail, f"llm_{_slug(cfg.model)}_results" + suffix
        extra = llm_notes(rows, cfg)

    s = summarize(rows)
    md = render_markdown(name, rows, s) + extra
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{stem}.md").write_text(md, encoding="utf-8")
    (out / f"{stem}.json").write_text(
        json.dumps({"summary": s, "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
