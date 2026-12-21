from sut.parser import parse_ranges


def test_parse_ranges_inclusive():
    assert parse_ranges("1-5,8") == [1, 2, 3, 4, 5, 8]
