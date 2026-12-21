from sut.checksum import packet_checksum


def test_checksum_empty_payload():
    assert packet_checksum(b"") == 0
