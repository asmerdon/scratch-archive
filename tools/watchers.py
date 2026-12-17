"""Extract on-screen counters and lists from Scratch 1 projects into site/watchers.js (the engine's .sb importer drops them)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import sb1
BUILTIN = {"timer": "sensing_timer"}
ROOT = pathlib.Path(__file__).resolve().parent.parent; out = {}; total = 0
for p in sorted((ROOT / "raw/projects").glob("*/project.bin")):
    b = p.read_bytes()
    if not b.startswith(b"ScratchV"): continue
    s = sb1.contents(b); g = s.get; stage = g(s.o[0]); ws = out[p.parent.name] = []
    owner = lambda o: None if g(o) is stage or not isinstance(g(o), sb1.Obj) else g(g(o).f[6])
    for x in map(g, g(stage.f[2])):
        if not isinstance(x, sb1.Obj) or x.c not in (155, 175): continue
        l, t, r, btm = map(g, g(x.f[0]).f)
        if x.c == 175: ws.append({"list": True, "name": g(x.f[8]), "target": owner(x.f[10]), "x": l, "y": t, "w": r - l, "h": btm - t})
        else:
            w = next(q for q in map(g, x.f) if isinstance(q, sb1.Obj) and q.c == 106)
            sel = g(w.f[11]); mode = "large" if g(x.f[22]) else "default"
            if sel != "getVar:":  # built-in readouts; the only one these projects use is the timer
                assert sel in BUILTIN, f"{p.parent.name}: unsupported watcher {sel}"
                ws.append({"builtin": BUILTIN[sel], "x": l, "y": t, "mode": mode}); continue
            mode = "large" if g(x.f[22]) else "slider" if g(x.f[16]) is not None else "default"
            ws.append({"name": g(w.f[13]), "target": owner(w.f[10]), "x": l, "y": t, "mode": mode, "min": g(x.f[20]), "max": g(x.f[21])})
    total += len(ws)
(ROOT / "site/watchers.js").write_text("window.WATCHERS=" + json.dumps(out, ensure_ascii=False) + ";", "utf-8"); print("watchers", total, "in", sum(bool(v) for v in out.values()), "projects")
