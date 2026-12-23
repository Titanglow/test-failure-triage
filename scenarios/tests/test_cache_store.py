import os

from sut.cache_store import save_cache


def test_save_cache_entry():
    path = save_cache("build-42", b"\x00" * 1024)
    assert os.path.getsize(path) == 1024
