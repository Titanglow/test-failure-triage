from sut.cache import LRUCache, bulk_load


def test_bulk_load_respects_capacity():
    cache = LRUCache(capacity=1000)
    bulk_load(cache, count=20000, value_size=64 * 1024)
    assert len(cache) <= 1000
