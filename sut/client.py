"""상태 조회 클라이언트."""
import logging
import socket

log = logging.getLogger("sut.client")

SERVICE_HOST = "127.0.0.1"
SERVICE_PORT = 8081


def fetch_status(host: str = SERVICE_HOST, port: int = SERVICE_PORT, timeout: float = 2.0) -> str:
    log.info("connecting to status service %s:%d", host, port)
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(b"STATUS\n")
        return s.recv(64).decode().strip()
