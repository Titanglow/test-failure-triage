import os

from sut.report_writer import write_report


def test_write_5mb_report():
    # V2: 환경 (쉬움). 작은 tmpfs에서만 실패한다.
    path = write_report("report.bin", 5 * 1024 * 1024)
    assert os.path.getsize(path) == 5 * 1024 * 1024
    os.remove(path)
