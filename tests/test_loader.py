from triage.loader import load_case, load_labels, parse_junit

JUNIT = """<?xml version="1.0"?>
<testsuites><testsuite name="pytest">
  <testcase classname="t.test_a" name="test_ok"/>
  <testcase classname="t.test_a" name="test_bad"><failure message="assert 1 == 2" type="AssertionError">x</failure></testcase>
  <testcase classname="t.test_a" name="test_err"><error message="boom" type="RuntimeError">y</error></testcase>
  <testcase classname="t.test_a" name="test_skip"><skipped message="s"/></testcase>
</testsuite></testsuites>"""


def test_parse_junit(tmp_path):
    p = tmp_path / "junit.xml"
    p.write_text(JUNIT, encoding="utf-8")
    failures, passed = parse_junit(p)
    assert [(f.kind, f.type, f.message) for f in failures] == [
        ("failure", "AssertionError", "assert 1 == 2"), ("error", "RuntimeError", "boom")]
    assert passed == ["t.test_a::test_ok"]


def test_load_case_without_junit(tmp_path):
    d = tmp_path / "X1-r01"
    d.mkdir()
    (d / "console.log").write_text("Fatal Python error: Segmentation fault", encoding="utf-8")
    case = load_case(d)
    assert case.case_id == "X1-r01"
    assert not case.junit_present and case.failures == []
    assert "Segmentation" in case.console and case.system == ""


def test_load_labels_skips_failed_label_check(tmp_path):
    (tmp_path / "labels.jsonl").write_text(
        '{"case_id": "A-r01", "label": "flaky", "label_check": {"ok": true}}\n'
        '{"case_id": "B-r01", "label": "flaky", "label_check": {"ok": false}}\n', encoding="utf-8")
    assert list(load_labels(tmp_path)) == ["A-r01"]
    assert len(load_labels(tmp_path, valid_only=False)) == 2
