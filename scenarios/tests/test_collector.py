from sut.collector import collect


def test_collect_two_devices():
    assert collect(["dut-a", "dut-b"]) == ["dut-a:ok", "dut-b:ok"]
