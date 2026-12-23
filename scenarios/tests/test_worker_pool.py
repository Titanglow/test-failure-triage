from sut.worker_pool import run_checks


def test_run_32_checks_in_parallel():
    assert run_checks(32) == 32
