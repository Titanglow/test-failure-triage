from sut.frame import compose_frame


def test_compose_full_frame():
    assert compose_frame() == 4096 * 4096 * 10
