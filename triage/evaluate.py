"""분류 결과를 정답과 비교해 전체·클래스별·난이도별 정확도와 혼동행렬을 낸다.

사용 예:
  python -m triage.evaluate --classifier rule
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from triage.loader import DATASET, ROOT, load_cases, load_labels
from triage.rule_classifier import LABELS

PRED_COLUMNS = (*LABELS, "unknown")
SHORT = {"product_defect": "결함", "environment": "환경", "flaky": "플래키", "unknown": "판정 불가"}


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
        ev = (r.get("evidence") or "").replace("|", "\\|")[:60]
        lines.append(f"| {r['case_id']} | {r['difficulty']} | {SHORT[r['truth']]} | "
                     f"{SHORT.get(r['pred'], r['pred'])} {mark} | {r.get('rule_id') or ''} `{ev}` |")
    return "\n".join(lines) + "\n"


def run_rule(dataset: Path = DATASET) -> list[dict]:
    from triage.rule_classifier import classify

    labels = load_labels(dataset)
    rows = []
    for case in load_cases(dataset):
        if case.case_id not in labels:
            continue
        p = classify(case)
        rows.append({**asdict(p), "truth": labels[case.case_id]["label"], "pred": p.label,
                     "difficulty": labels[case.case_id]["difficulty"]})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--classifier", choices=["rule"], default="rule")
    ap.add_argument("--out", default=str(ROOT / "reports"))
    args = ap.parse_args(argv)

    rows = run_rule()
    s = summarize(rows)
    md = render_markdown("규칙 기반 분류기", rows, s)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{args.classifier}_results.md").write_text(md, encoding="utf-8")
    (out / f"{args.classifier}_results.json").write_text(
        json.dumps({"summary": s, "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
