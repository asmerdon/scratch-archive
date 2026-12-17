"""Save 2011-era Wayback copies: site graphics, profile pages and project pages (comments, notes, authors). Resumable."""
import json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "raw"; W = RAW / "wayback"
def get(u):
    for n in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=90) as r:
                time.sleep(1.2); return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
        except Exception: pass
        time.sleep(8 * (n + 1))
    print("  gave up", u); return False
def cdx(q, extra=""):
    b = get("https://web.archive.org/cdx/search/cdx?url=" + urllib.parse.quote(q) + "&fl=timestamp,original,mimetype,length&filter=statuscode:200" + extra)
    return None if b is False else [l.split(" ") for l in (b or b"").decode().splitlines()]
def snap(ts, url, rel):
    p = W / rel
    if p.exists(): return p.read_bytes()
    b = get(f"https://web.archive.org/web/{ts}id_/{url}")
    if b: p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    return b
def recover(pid, ts, o):
    """Keep every archived file; a real .sb becomes the playable project file."""
    name = o.rsplit("/", 1)[1].split("?")[0]; b = snap(ts, o, f"files/{ts}_{name}")
    if b and b.startswith(b"ScratchV"):
        out = RAW / "projects" / str(pid) / "project.bin"
        if not out.exists(): out.parent.mkdir(exist_ok=True); out.write_bytes(b); print("  RECOVERED", pid, len(b), "bytes from", ts)
from accounts import KINDS
# site graphics named by the stylesheet and pages
css = (W / "global.css").read_text("utf-8", "replace")
imgs = set(re.findall(r"\.\./(img/[\w.\-]+)", css)) | {"img/drop-down.gif", "img/feed-icon.gif"}
for i in sorted(imgs):
    if not snap("20110306", "http://scratch.mit.edu/" + i, i): print("no", i)
# every 2011-2013 profile capture
authors = {int(k): v for k, v in json.loads((W / "authors.json").read_text("utf-8")).items()} if (W / "authors.json").exists() else {}
def scan(b):
    for a, i in re.findall(r'/projects/([^/"]+)/(\d+)', b.decode("utf-8", "replace")): authors[int(i)] = urllib.parse.unquote(a)
for u in KINDS:
    for ts, o, *_ in cdx(f"scratch.mit.edu/users/{u}", "&to=2013") or []:
        b = snap(ts, o, f"profiles/{u}_{ts}.html"); b and scan(b)
(W / "authors.json").write_text(json.dumps(authors, indent=1), "utf-8")
items = {}
for u, kinds in KINDS.items():
    for k in set(kinds) & {"projects", "favorites"}:
        for i in json.loads((RAW / "accounts" / u / f"{k}.json").read_text("utf-8")): items[i["id"]] = i
found = {}
for pid, i in items.items():
    if (RAW / "projects" / str(pid) / "project.bin").exists() and list((W / "projects").glob(f"{pid}_*")): found[pid] = 1; continue
    m = RAW / "projects" / str(pid) / "meta.json"
    a = json.loads(m.read_text("utf-8"))["author"]["username"] if m.exists() else authors.get(pid)
    if not a:  # later captures used author-less URLs but still name the author
        for ts, o, *_ in (cdx(f"scratch.mit.edu/projects/{pid}/", "&to=2016") or [])[:3]:
            b = snap(ts, o, f"later/{pid}_{ts}.html"); mm = b and re.search(r'/users/([\w-]+)/?"', b.decode("utf-8", "replace"))
            if mm: a = authors[pid] = mm[1]; print("author of", pid, "is", a); break
        (W / "authors.json").write_text(json.dumps(authors, indent=1), "utf-8")
    if not a: print("author unknown", pid, i["title"]); continue
    caps = cdx(f"scratch.mit.edu/projects/{a}/{pid}", "&to=2013") or []
    if caps:
        caps.sort(key=lambda c: int(c[3])); ts, o, *_ = caps[-1]  # largest capture holds most comments
        snap(ts, o, f"projects/{pid}_{ts}.html"); found[pid] = ts
    if not m.exists():
        files = cdx(f"scratch.mit.edu/static/projects/{a}/{pid}*") ; print("missing", pid, i["title"], "by", a, "page", found.get(pid), "files", files)
        for ts, o, *_ in files or []: recover(pid, ts, o)
print("old project pages", len(found), "of", len(items)); (W / "authors.json").write_text(json.dumps(authors, indent=1), "utf-8")
