import os

from sut.report_writer import write_report


def test_write_5mb_report():
    path = write_report("report.bin", 5 * 1024 * 1024)
    assert os.path.getsize(path) == 5 * 1024 * 1024
    os.remove(path)
