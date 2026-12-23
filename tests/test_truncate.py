import pytest

from triage.truncate import head_tail


def test_short_text_untouched():
    out, t = head_tail("abc", 10, "console.log")
    assert out == "abc" and not t.truncated and t.strategy == "none"


def test_head_tail_keeps_both_ends_and_records():
    text = "HEAD" + "x" * 5000 + "TAIL"
    out, t = head_tail(text, 1000, "console.log")
    assert out.startswith("HEAD") and out.endswith("TAIL")
    assert "생략" in out and len(out) <= 1000
    assert t.truncated and t.strategy == "head_tail" and t.original_chars == len(text)


def test_invalid_limit():
    with pytest.raises(ValueError):
        head_tail("abc", 0, "x")
