import time

from sut.async_job import AsyncJob


def test_job_finishes_quickly():
    # F1: 플래키 (쉬움). 고정 sleep으로 기다려서 처리 시간에 따라 결과가 갈린다.
    job = AsyncJob().start()
    time.sleep(0.15)
    assert job.done, "job not finished after fixed 0.15s sleep"
