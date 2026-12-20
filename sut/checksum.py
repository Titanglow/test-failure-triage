"""libchecksum.so ctypes 래퍼."""
import ctypes
import os

_LIB_PATH = os.environ.get(
    "CHECKSUM_LIB",
    os.path.join(os.path.dirname(__file__), "native", "libchecksum.so"),
)
_lib = ctypes.CDLL(_LIB_PATH)
_lib.checksum.argtypes = [ctypes.c_char_p, ctypes.c_int]
_lib.checksum.restype = ctypes.c_uint


def packet_checksum(payload: bytes) -> int:
    # 버그(D2): 빈 페이로드를 "데이터 없음"으로 보고 NULL을 넘긴다.
    buf = payload if payload else None
    return _lib.checksum(buf, len(payload))
