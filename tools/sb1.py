"""Minimal reader for the Scratch 1.x .sb object format, used to recover on-screen variable/list watchers."""
import struct
class R:
    def __init__(s, n): s.n = n
class Obj:
    def __init__(s, c, f): s.c = c; s.f = f
class Store:
    def __init__(s, b):
        assert b[:10] == b"ObjS\x01Stch\x01"; s.b = b; s.p = 14; s.o = [s.rec() for _ in range(struct.unpack(">I", b[10:14])[0])]
    def take(s, n): s.p += n; return s.b[s.p - n:s.p]
    def u32(s): return struct.unpack(">I", s.take(4))[0]
    def field(s):
        c = s.take(1)[0]
        if c == 99: return R(int.from_bytes(s.take(3), "big"))
        return s.val(c)
    def val(s, c):
        if c in (1, 2, 3): return {1: None, 2: True, 3: False}[c]
        if c == 4: return struct.unpack(">i", s.take(4))[0]
        if c == 5: return struct.unpack(">h", s.take(2))[0]
        if c in (6, 7): n = int.from_bytes(s.take(2), "big"); v = int.from_bytes(s.take(n), "little"); return v if c == 6 else -v
        if c == 8: return struct.unpack(">d", s.take(8))[0]
        if c in (9, 10): return s.take(s.u32()).decode("mac_roman")
        if c == 11: return s.take(s.u32())
        if c == 12: return s.take(s.u32() * 2)
        if c == 13: return s.take(s.u32() * 4)
        if c == 14: return s.take(s.u32()).decode("utf-8", "replace")
        if c in (20, 21, 22, 23): return [s.field() for _ in range(s.u32())]
        if c in (24, 25): return Obj(c, [(s.field(), s.field()) for _ in range(s.u32())])
        if c == 30: return s.u32()
        if c == 31: return s.take(5)
        if c in (32, 33, 34, 35): return Obj(c, [s.field() for _ in range({32: 2, 33: 4, 34: 5, 35: 6}[c])])
        if c >= 100: s.take(1); return Obj(c, [s.field() for _ in range(s.take(1)[0])])
        raise ValueError(f"class {c} at {s.p}")
    def rec(s): return s.val(s.take(1)[0])
    def get(s, v):
        while isinstance(v, R): v = s.o[v.n - 1]
        return v
def contents(data):
    assert data[:8] == b"ScratchV"; n = struct.unpack(">I", data[10:14])[0]; p = 14 + n
    return Store(data[p if data[p:p + 4] == b"ObjS" else p + 4:])
