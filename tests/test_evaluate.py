from triage.evaluate import accuracy, confusion, render_markdown, summarize


def test_confusion_and_accuracy():
    pairs = [("product_defect", "product_defect"), ("product_defect", "environment"),
             ("flaky", "unknown"), ("environment", "environment")]
    m = confusion(pairs)
    assert m["product_defect"] == {"product_defect": 1, "environment": 1, "flaky": 0, "unknown": 0,
                                  "llm_error": 0}
    assert m["flaky"]["unknown"] == 1
    assert accuracy(pairs) == (2, 4)


def test_summarize_per_class_and_difficulty():
    rows = [
        {"case_id": "A", "truth": "flaky", "pred": "flaky", "difficulty": "easy"},
        {"case_id": "B", "truth": "flaky", "pred": "product_defect", "difficulty": "ambiguous"},
        {"case_id": "C", "truth": "environment", "pred": "environment", "difficulty": "ambiguous"},
    ]
    s = summarize(rows)
    assert s["overall"] == (2, 3)
    assert s["per_class"]["flaky"] == (1, 2)
    assert s["per_class"]["product_defect"] == (0, 0)
    assert s["per_difficulty"] == {"easy": (1, 1), "ambiguous": (1, 2)}
    assert "| 플래키 | 0 | 0 | 1 | 0 |" not in render_markdown("t", rows, s)  # 행: 정답
    assert "| 플래키 | 1 | 0 | 1 | 0 |" in render_markdown("t", rows, s)


def test_committed_rule_results_are_reproducible():
    """README의 규칙 기반 수치(reports/rule_results.json)가 지금 코드와 데이터셋으로 다시 나오는지."""
    import json

    from triage.evaluate import run_rule
    from triage.loader import ROOT

    saved = json.loads((ROOT / "reports" / "rule_results.json").read_text(encoding="utf-8"))
    rows = run_rule()
    assert [r["pred"] for r in rows] == [r["pred"] for r in saved["rows"]]
    assert json.loads(json.dumps(summarize(rows))) == saved["summary"]
