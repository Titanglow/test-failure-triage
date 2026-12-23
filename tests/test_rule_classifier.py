import pytest

from triage.loader import Case
from triage.rule_classifier import RULES, classify


def _case(console="", system=""):
    return Case(case_id="X-r01", console=console, system=system, junit_present=True)


@pytest.mark.parametrize("console,system,label,rule", [
    ("socket.gaierror: [Errno -3] Temporary failure in name resolution", "", "environment", "ENV_NETWORK"),
    ("OSError: [Errno 28] No space left on device", "", "environment", "ENV_DISK"),
    ("", "[container] exit_code=137", "environment", "ENV_OOM"),
    ("Fatal Python error: Segmentation fault", "", "product_defect", "DEFECT_CRASH"),
    ("E   Failed: Timeout >15.0s", "", "environment", "ENV_TIMEOUT"),
    ("ConnectionRefusedError: [Errno 111]", "", "environment", "ENV_CONNECTION"),
    ("AssertionError: job not finished after fixed 0.15s sleep", "", "flaky", "FLAKY_TIMING"),
    ("E       assert 1500 == 2000", "", "product_defect", "DEFECT_ASSERT"),
    ("all good", "", "unknown", None),
])
def test_rules(console, system, label, rule):
    p = classify(_case(console, system))
    assert (p.label, p.rule_id) == (label, rule)


def test_first_matching_rule_wins():
    # OOM 신호와 AssertionError가 함께 있으면 위쪽 규칙(OOM)이 이긴다
    p = classify(_case("AssertionError", "[container] exit_code=137"))
    assert p.rule_id == "ENV_OOM"


def test_rule_ids_unique():
    ids = [r.rule_id for r in RULES]
    assert len(ids) == len(set(ids))
