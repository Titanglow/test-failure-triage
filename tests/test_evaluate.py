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
