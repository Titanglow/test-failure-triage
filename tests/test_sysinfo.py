from harness.sysinfo import collect


def test_collect_has_core_sections(tmp_path):
    text = collect([str(tmp_path)])
    for tag in ("[cgroup] version=", "[ulimit] stack:", f"[disk] {tmp_path}:", "[net] interfaces="):
        assert tag in text
