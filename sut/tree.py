"""libtree.so ctypes 래퍼."""
import ctypes
import os

_LIB_PATH = os.environ.get(
    "TREE_LIB", os.path.join(os.path.dirname(__file__), "native", "libtree.so"))
_lib = ctypes.CDLL(_LIB_PATH)
_lib.tree_depth.argtypes = [ctypes.c_int]
_lib.tree_depth.restype = ctypes.c_int


def config_tree_depth(levels: int) -> int:
    return _lib.tree_depth(levels)
