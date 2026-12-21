import time

from sut.async_job import AsyncJob


def test_job_finishes_quickly():
    job = AsyncJob().start()
    time.sleep(0.15)
    assert job.done, "job not finished after fixed 0.15s sleep"
