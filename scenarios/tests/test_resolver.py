from sut.resolver import resolve_update_server


def test_update_server_resolves():
    # V1: 환경 (쉬움). --network=none 에서만 실패한다.
    assert resolve_update_server()
