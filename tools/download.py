"""Download the three Scratch accounts, their projects, favourites and follow lists.
Resumable: files already on disk are skipped. Failures are recorded in manifest.json."""
import hashlib, json, pathlib, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "raw"
from accounts import KINDS
API = "https://api.scratch.mit.edu/"
manifest = json.loads((ROOT / "manifest.json").read_text("utf-8"))["files"] if (ROOT / "manifest.json").exists() else {}

def get(url):
    err = None
    for n in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
            if e.code in (400, 403, 404): break
        except Exception as e: err = repr(e)
        time.sleep(2 * (n + 1))
    raise RuntimeError(err)

def save(url, rel, label=None):
    p = RAW / rel
    try:
        if not p.exists():
            data = get(url); p.parent.mkdir(parents=True, exist_ok=True)
            t = p.with_name(p.name + ".part"); t.write_bytes(data); t.replace(p)
        data = p.read_bytes()
        if rel.startswith("assets/") and hashlib.md5(data).hexdigest() != p.stem:
            # Scratch answers some lost assets with an empty placeholder SVG instead of an error. Keep it, but count it as missing.
            manifest[rel] = {"url": label or url, "status": "missing on Scratch's server (it returned an empty placeholder; Wayback has the same)",
                             "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            return None
        manifest[rel] = {"url": label or url, "status": "ok", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        return data
    except RuntimeError as e:
        manifest[rel] = {"url": label or url, "status": str(e)}; return None

def listing(user, kind):
    p = RAW / "accounts" / user / f"{kind}.json"
    if p.exists(): return json.loads(p.read_text("utf-8"))
    out = []
    while True:
        page = json.loads(get(f"{API}users/{user}/{kind}?limit=40&offset={len(out)}")); out += page
        if len(page) < 40: break
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(out, indent=1, ensure_ascii=False), "utf-8"); return out

def asset_names(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("md5ext", "baseLayerMD5", "md5", "penLayerMD5", "textLayerMD5") and isinstance(v, str) and "." in v: out.add(v)
            asset_names(v, out)
    elif isinstance(o, list):
        for v in o: asset_names(v, out)

projects, people = {}, {}
for u, kinds in KINDS.items():
    prof = json.loads(save(f"{API}users/{u}", f"accounts/{u}/profile.json")); people[prof["id"]] = u
    for kind in set(kinds) & {"projects", "favorites"}:
        for i in listing(u, kind): projects.setdefault(i["id"], i)
    for kind in set(kinds) & {"following", "followers"}:
        for i in listing(u, kind): people[i["id"]] = i["username"]
print("projects", len(projects), "people", len(people))
assets = set()
def one(pid):
    meta = save(f"{API}projects/{pid}", f"projects/{pid}/meta.json")
    save(f"https://cdn2.scratch.mit.edu/get_image/project/{pid}_480x360.png", f"projects/{pid}/thumbnail.png")
    if not meta: return  # files recovered from Wayback keep their manifest entry
    m = json.loads(meta); people[m["author"]["id"]] = m["author"]["username"]
    rel = f"projects/{pid}/project.bin"; url = f"https://projects.scratch.mit.edu/{pid}"
    if not (RAW / rel).exists():  # tokens expire, so always use a fresh one
        try: m = json.loads(get(f"{API}projects/{pid}"))
        except RuntimeError: pass
    data = save(f"{url}?token={m.get('project_token','')}", rel, url)
    if data and not data.startswith(b"ScratchV"): asset_names(json.loads(data), assets)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, projects)); print("project files done; assets", len(assets))
    list(ex.map(lambda a: save(f"https://assets.scratch.mit.edu/internalapi/asset/{a}/get/", f"assets/{a}"), sorted(assets)))
    list(ex.map(lambda i: save(f"https://cdn2.scratch.mit.edu/get_image/user/{i}_90x90.png", f"avatars/{i}.png"), people))
(ROOT / "manifest.json").write_text(json.dumps({"captured": time.strftime("%Y-%m-%d"), "files": manifest}, indent=1), "utf-8")
bad = {k: v["status"] for k, v in manifest.items() if v["status"] != "ok"}
print("ok", len(manifest) - len(bad), "failed", len(bad)); [print("  ", k, v) for k, v in bad.items() if "assets/" not in k]
print("missing assets", sum(k.startswith("assets/") for k in bad))
