"""분류 → (결함이면) 리포트 초안 흐름을 LangGraph로 묶는다 (2단계).

    load ─▶ classify ─┬─ product_defect ─▶ report ─▶ END
                      └─ 그 외 ───────────────────▶ END

- 분류기는 rule 또는 llm. 리포트는 LLM(Ollama/Mock)이 쓴다.
- 분류가 llm_error면 리포트로 넘어가지 않는다. 실패를 결함으로 바꾸지 않는다.
- 데이터셋 케이스면 하네스 기록으로 재현 스텝을 붙이고, 기록이 없는 로그면 재현 스텝을 비워 둔다.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from triage import rule_classifier
from triage.llm_classifier import LLMConfig
from triage.loader import DATASET, ROOT, load_case, load_labels


class State(TypedDict, total=False):
    case_dir: str
    classifier: str            # rule | llm
    case: Any
    label_record: dict | None
    scenario: dict | None
    prediction: dict
    report: dict | None


def build_graph(cfg: LLMConfig, chat=None, report_chat=None):
    from harness.run_scenarios import load_registry

    scenarios = {s["id"]: s for s in load_registry(ROOT / "scenarios" / "registry.yaml")}

    def load(state: State) -> State:
        case_dir = Path(state["case_dir"])
        case = load_case(case_dir)
        labels = load_labels(case_dir.parent.parent) if (case_dir.parent.parent / "labels.jsonl").exists() else {}
        rec = labels.get(case.case_id)
        return {"case": case, "label_record": rec,
                "scenario": scenarios.get(rec["scenario"]) if rec else None}

    def classify(state: State) -> State:
        case = state["case"]
        if state.get("classifier", "rule") == "rule":
            p = rule_classifier.classify(case)
            pred = {"label": p.label, "reason": p.rule_id or "", "evidence": [p.evidence] if p.evidence else []}
        else:
            from triage import llm_classifier
            p = llm_classifier.classify(case, cfg, chat=chat)
            pred = {"label": p.label, "reason": p.reason, "evidence": p.evidence, "error": p.error}
        return {"prediction": pred}

    def report(state: State) -> State:
        from triage.report import generate
        rep = generate(state["case"], state.get("label_record"), state.get("scenario"), cfg, chat=report_chat)
        return {"report": asdict(rep)}

    def route(state: State) -> str:
        return "report" if state["prediction"]["label"] == "product_defect" else END

    g = StateGraph(State)
    g.add_node("load", load)
    g.add_node("classify", classify)
    g.add_node("report", report)
    g.set_entry_point("load")
    g.add_edge("load", "classify")
    g.add_conditional_edges("classify", route, {"report": "report", END: END})
    g.add_edge("report", END)
    return g.compile()


def run_case(graph, case_dir: Path, classifier: str) -> dict:
    out = graph.invoke({"case_dir": str(case_dir), "classifier": classifier})
    return {"case_id": out["case"].case_id, "prediction": out["prediction"],
            "truth": (out.get("label_record") or {}).get("label"), "report": out.get("report")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="분류 → 결함 리포트 초안 (LangGraph)")
    ap.add_argument("--classifier", choices=["rule", "llm"], default="rule")
    ap.add_argument("--mode", choices=["mock", "ollama"])
    ap.add_argument("--model")
    ap.add_argument("--base-url")
    ap.add_argument("--case", help="케이스 폴더 하나 (기본: 데이터셋 전체)")
    args = ap.parse_args(argv)
    cfg = LLMConfig.load(mode=args.mode, model=args.model, base_url=args.base_url)
    if cfg.mode == "ollama":
        from triage.llm_classifier import check_ollama, model_capabilities
        problem = check_ollama(cfg)
        if problem:
            print(problem)
            return 1
        cfg.supports_thinking = "thinking" in model_capabilities(cfg)
    graph = build_graph(cfg)
    dirs = [Path(args.case)] if args.case else sorted(p for p in (DATASET / "cases").iterdir() if p.is_dir())
    for d in dirs:
        r = run_case(graph, d, args.classifier)
        line = f"[{r['case_id']}] 예측 {r['prediction']['label']} (정답 {r['truth']})"
        if r["report"]:
            rep = r["report"]
            line += f"\n    리포트: {rep['error'] or rep['title']}"
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
