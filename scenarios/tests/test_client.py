import logging
import socket
import threading

import pytest

from sut.client import fetch_status

log = logging.getLogger("status_service")


@pytest.fixture
def status_service():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 8080))
    srv.listen()
    log.info("status service listening on 127.0.0.1:8080")

    def serve():
        try:
            conn, _ = srv.accept()
            with conn:
                conn.recv(64)
                conn.sendall(b"OK\n")
        except OSError:
            pass

    t = threading.Thread(target=serve, daemon=True)
    t.start()
    yield
    srv.close()


def test_fetch_status(status_service):
    assert fetch_status() == "OK"
