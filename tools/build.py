"""Generate the 2011-style site from raw/. Run after download.py and wayback.py; safe to re-run."""
import html, json, pathlib, re, shutil, sys
from datetime import datetime
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "raw"; WB = RAW / "wayback"; SITE = ROOT / "site"
from accounts import FRIENDS, GREATS, KINDS, USERS
ALL = USERS + FRIENDS + GREATS; E = html.escape
load = lambda p: json.loads(p.read_text("utf-8"))
day = lambda s: f"{int(s[8:10])} {datetime.strptime(s[5:7], '%m'):%b} {s[:4]}" if s else ""
for d in ("img", "css", "projects", "users"): (SITE / d).mkdir(exist_ok=True)
for f in (WB / "img").glob("*"): shutil.copy(f, SITE / "img")
for f in ("global.css", "languagemenu.css"): shutil.copy(WB / f, SITE / "css")
acc = {u: {k: load(RAW / "accounts" / u / f"{k}.json") if k == "profile" or k in KINDS[u] else [] for k in ("profile", "projects", "favorites", "following", "followers")} for u in ALL}
old_authors = {int(k): v for k, v in (load(WB / "authors.json") if (WB / "authors.json").exists() else {}).items()}
items = {}
for u in ALL:
    for k in ("projects", "favorites"):
        for i in acc[u][k]: items.setdefault(i["id"], {"list": i, "fav": [], "meta": None})["list"] = i
    for i in acc[u]["favorites"]: items[i["id"]]["fav"].append(u)
for pid, it in items.items():
    d = RAW / "projects" / str(pid); it["ok"] = (d / "project.bin").exists()
    if (d / "meta.json").exists(): it["meta"] = load(d / "meta.json")
    a = it["meta"]["author"] if it["meta"] else {}
    it["author"] = a.get("username") or old_authors.get(pid); it["aid"] = a.get("id")
    it["title"] = (it["meta"] or it["list"])["title"]
ICON = lambda i: f"/raw/avatars/{i}.png" if i and (RAW / f"avatars/{i}.png").exists() else "/img/blank.gif"
FLAG = '<svg viewBox="0 0 24 24" width="20" height="20"><path d="M5 2v20" stroke="#4a4a4a" stroke-width="2.4"/><path d="M6 3c5-2.500 8 2.500 14 0v10c-6 2.500-9-2.500-14 0z" fill="#12a520" stroke="#0a6b14"/></svg>'
STOP = '<svg viewBox="0 0 24 24" width="20" height="20"><path d="M8 3h8l5 5v8l-5 5H8l-5-5V8z" fill="#d42828" stroke="#8c1010"/></svg>'
FULL = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#444" stroke-width="2"><path d="M3 9V4h6M21 9V4h-6M3 15v5h6M21 15v5h-6"/></svg>'

def who(name): return f'<a href="/users/{name}.html">{E(name)}</a>' if name in ALL else E(name or "unknown")
def rich(t):
    t = E(html.unescape(t or "")).replace("\r\n", "\n").replace("\n", "<br>")
    def link(m):
        pid = int(m[2]); return f'<a href="/projects/{pid}.html">{E(items[pid]["title"])}</a>' if pid in items else m[0]
    return re.sub(r"(https?://scratch\.mit\.edu/projects/(?:[\w-]+/)?(\d+)/?)", link, t)
def page(path, title, body, extra=""):
    nav = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in [("/", "home"), *[(f"/users/{u}.html", u) for u in USERS], ("/#friends", "friends"), ("/#greats", "greats")])
    (SITE / path).write_text(f'''<!DOCTYPE html>
<html dir="ltr" lang="en"><head><meta charset="utf-8"><title>Scratch | {E(title)}</title><link rel="icon" href="data:,">
<link rel="stylesheet" href="/css/global.css"><link rel="stylesheet" href="/css/languagemenu.css"><link rel="stylesheet" href="/css/archive.css"></head><body>
<div id="container"><div id="header" class="clearme"><div id="logo"><h1><a href="/"></a></h1><h2>imagine &bull; program &bull; share</h2></div>
<ul id="nav" class="clearme">{nav}</ul><div id="userbar">Offline archive, saved {SAVED}</div></div>
{body}<div id="footer" class="clearme"><div id="ipaddress">Personal offline archive. Scratch is a project of the Lifelong Kindergarten Group at the MIT Media Lab.</div></div></div>{extra}</body></html>''', "utf-8")
SAVED = day(load(ROOT / "manifest.json")["captured"])
def thumb(pid, by=True):
    it = items[pid]; t = it["title"]; short = t if len(t) < 19 else t[:17] + "\u2026"; lost = not it["ok"]
    cm = it["old"]["comments"] if it.get("old") else []
    line = f"by {who(it['author'])}" if by else (f"Comments: {len(cm)}" if cm else "&nbsp;")
    if lost: line = '<span class="lostnote">no longer available</span>'
    return f'''<div class="mystuff_thumb{' lost' if lost else ''}"><a href="/projects/{pid}.html"><img src="/raw/projects/{pid}/thumbnail.png" title="{E(t)}" alt="{E(t)}" width="148" height="111"></a>
<h6><a href="/projects/{pid}.html">{E(short)}</a></h6><p>{line}</p></div>'''
def grid(title, ids, by): return f'<div class="mystuff_container"><div class="mystuff_header"><h3>{E(title)}</h3></div><div class="mystuff_content"><div class="mystuff_projects">{"".join(thumb(i, by) for i in ids)}</div></div></div>'

def parse_old(pid):
    """Notes, tags and comments from a pre-2013 Wayback capture of the project page."""
    fs = sorted((WB / "projects").glob(f"{pid}_*.html")) if (WB / "projects").exists() else []
    if not fs: return None
    s = fs[-1].read_bytes().decode("utf-8", "replace"); ts = fs[-1].stem.split("_")[1]
    strip = lambda x: re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br ?/?>", "\n", x)))).strip()
    cs = []
    for m in re.finditer(r'<div class="(comment|comment_\d+)" id="\d+">(.*?)<h5>(.*?)</h5>\s*<p>(.*?)</p>', s, re.S):
        n = re.search(r'href="/users/([^"]+)"', m[3]); when = re.search(r"</a>\s*(.*)", m[3], re.S)
        if n: cs.append({"reply": m[1] != "comment", "name": n[1], "when": strip(when[1]) if when else "", "text": strip(m[4])})
    tags = [html.unescape(t) for t in re.findall(r'<a href="/tags/view/[^"]*">([^<]*)</a>', s)]
    notes = re.search(r'<p id="pdesc">(.*?)</p>', s, re.S)
    return {"date": f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}", "comments": cs, "tags": list(dict.fromkeys(tags)), "notes": strip(notes[1]) if notes else ""}

for pid in items: items[pid]["old"] = parse_old(pid)
ids_by_name = {}
for u in ALL:
    ids_by_name[u] = acc[u]["profile"]["id"]
    for k in ("following", "followers"):
        for x in acc[u][k]: ids_by_name[x["username"]] = x["id"]
for it in items.values():
    if it["author"] and it["aid"]: ids_by_name[it["author"]] = it["aid"]

for pid, it in items.items():
    m = it["meta"] or {}; old = it["old"] or {"comments": [], "tags": [], "notes": "", "date": ""}; st = m.get("stats") or {}
    thumbsrc = f"/raw/projects/{pid}/thumbnail.png"
    if it["ok"]:
        play = f'''<div id="player"><div id="controls"><button id="full" title="Full screen">{FULL}</button><button id="flag" title="Green flag: start">{FLAG}</button><button id="stop" title="Stop">{STOP}</button></div>
<div id="screen"><div id="stage"></div><div id="cover" title="Click to play">{FLAG}<span id="covermsg">Loading\u2026</span></div></div></div>'''
    else: play = f'<div class="gone"><img src="{thumbsrc}" alt="">This project was unshared or deleted before it could be archived.</div>'
    shared = (m.get("history") or it["list"].get("history") or {}).get("shared") or (m.get("history") or {}).get("created")
    stats = ", ".join(f"{st[k]:,} {n}{'' if st[k] == 1 else 's'}" for k, n in (("views", "view"), ("loves", "love"), ("favorites", "favorite"), ("remixes", "remix")) if k in st).replace("remixs", "remixes")
    favs = f'<h6>Favorited by {", ".join(who(u) for u in it["fav"])}</h6>' if it["fav"] else ""
    parent = (m.get("remix") or {}).get("root"); rem = f'<h6>Based on {f"""<a href="/projects/{parent}.html">{E(items[parent]["title"])}</a>""" if parent in items else f"project {parent}"}</h6>' if parent else ""
    com = "".join(f'<div class="comment{"_1" if c["reply"] else ""}"><h5><img src="{ICON(ids_by_name.get(c["name"]))}" alt="" width="28" height="28"> {who(c["name"])} {E(c["when"])}</h5><p>{rich(c["text"])}</p></div>' for c in old["comments"])
    com = f'<p class="asof">As they appeared on {day(old["date"])}.</p>{com}' if com else "<p>No comments were saved for this project.</p>"
    notes = "<br><br>".join(rich(x) for x in (m.get("instructions"), m.get("description")) if x) or rich(old["notes"]) or "None."
    tags = f'<div class="sidecontainer taglist"><h4>Tags</h4>{"".join(f"<span>{E(t)}</span>" for t in old["tags"])}</div>' if old["tags"] else ""
    has_code = (SITE / "code" / f"{pid}.json").exists()
    code = f'''<details id="code"><summary>See inside: the project's scripts (read-only)</summary><div class="codetabs"></div><div class="codeout"></div>
<p class="asof">Also saved as plain text: <a href="/raw/code/{pid}.txt">{pid}.txt</a></p></details>''' if has_code else ""
    page(f"projects/{pid}.html", it["title"], f'''<div id="main"><div class="container"><h2 id="project_title">{E(it["title"])}</h2><div id="projectwrapper">{play}</div></div>
<div id="projectinfo"><div id="creation"><div id="whowhen"><img src="{ICON(it["aid"])}" alt="" width="28" height="28"> {who(it["author"])} shared it {day(shared)}</div></div><div id="pactivity"><h5>{stats}</h5>{favs}{rem}</div></div>
<div id="comments" class="container"><h3>Comments</h3>{com}</div></div>
<div id="sidebar"><div id="notes"><h3>Project Notes</h3><p id="pdesc">{notes}</p></div>{tags}</div>{code}''',
         f'<script src="/rebuilt.js"></script><script src="/watchers.js"></script><script src="/vendor/scaffolding-with-music.js"></script><script src="/player.js"></script><script>initPlayer({pid})</script>' + (f'<script src="/vendor/scratchblocks.min.js"></script><script src="/code.js"></script><script>initCode({pid})</script>' if has_code else "") if it["ok"] else "")

def people(title, xs): return f'<div class="sidecontainer"><h4>{title} ({len(xs)})</h4><ul class="sidelist people">' + "".join(f'<li><img src="{ICON(x["id"])}" alt="" width="28" height="28">{who(x["username"])}</li>' for x in xs) + "</ul></div>"
for u in ALL:
    a = acc[u]; p = a["profile"]; pr = p["profile"]
    bio = "".join(f"<p class='bio'>{rich(pr[k])}</p>" for k in ("bio", "status") if pr.get(k))
    page(f"users/{u}.html", f"{u}'s Stuff", f'''<div id="userside"><div id="user" class="sidecontainer highlight"><h3>{u}</h3><p><img src="{ICON(p["id"])}" height="90" width="90" alt=""></p>
<div id="user_country">{E(pr.get("country") or "")}</div><p>Joined {day(p["history"]["joined"])}</p>{bio}</div>{people("Following", a["following"]) + people("Followers", a["followers"]) if u in USERS else ""}</div>
<div id="usermain">{grid(f"{u}'s Projects", [i["id"] for i in a["projects"]], False)}{grid(f"{u}'s Favorites", [i["id"] for i in a["favorites"]], True) if u in USERS else ""}</div>''')
side = lambda us: "".join(f'<div class="sidecontainer"><h4>{who(u)}</h4><p><a href="/users/{u}.html"><img src="{ICON(acc[u]["profile"]["id"])}" width="90" height="90" alt="{u}"></a></p>{len(acc[u]["projects"])} project{"" if len(acc[u]["projects"]) == 1 else "s"}{f""", {len(acc[u]["favorites"])} favorites""" if u in USERS else ""}</div>' for u in us)
page("index.html", "Imagine, Program, Share", f'<div id="userside">{side(USERS)}<h3 id="friends">Friends</h3>{side(FRIENDS)}<h3 id="greats">Scratch Greats</h3>{side(GREATS)}</div><div id="usermain">{"".join(grid(f"{u}" + "\u2019s Projects", [i["id"] for i in acc[u]["projects"]], False) for u in USERS)}</div>')
print("pages", len(items) + len(ALL) + 1, "| playable", sum(i["ok"] for i in items.values()), "| with 2011-era page", sum(bool(i["old"]) for i in items.values()), "| comments", sum(len(i["old"]["comments"]) for i in items.values() if i["old"]))
print("unknown author", [p for p, i in items.items() if not i["author"]])
