import sys

import pytest

# sysinfo는 컨테이너(Linux) 안에서만 돈다. resource 모듈이 Windows에는 없다.
pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="컨테이너(Linux) 전용 모듈")


def test_collect_has_core_sections(tmp_path):
    from harness.sysinfo import collect

    text = collect([str(tmp_path)])
    for tag in ("[cgroup] version=", "[ulimit] stack:", f"[disk] {tmp_path}:", "[net] interfaces="):
        assert tag in text
