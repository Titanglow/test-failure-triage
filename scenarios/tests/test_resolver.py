from sut.resolver import resolve_update_server


def test_update_server_resolves():
    assert resolve_update_server()
