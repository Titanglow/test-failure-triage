from sut.digest import digest_blocks


def test_digest_all_blocks():
    assert digest_blocks() != 0
