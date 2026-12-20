from sut.checksum import packet_checksum


def test_checksum_empty_payload():
    # D2: 결함 (쉬움). 빈 페이로드는 0을 돌려줘야 한다.
    assert packet_checksum(b"") == 0
