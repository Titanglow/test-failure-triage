from sut.tags import normalize_tags


def test_normalize_tags_removes_duplicates():
    assert normalize_tags(["Linux ", "linux", "Kernel", ""]) == ["linux", "kernel"]
