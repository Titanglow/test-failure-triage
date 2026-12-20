"""업데이트 서버 주소 확인."""
import os
import socket

UPDATE_HOST = os.environ.get("UPDATE_HOST", "pypi.org")


def resolve_update_server(host: str = UPDATE_HOST, port: int = 443) -> list[str]:
    infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    return sorted({info[4][0] for info in infos})
