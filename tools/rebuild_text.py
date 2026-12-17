"""Redraw text layers whose images Scratch lost, from the wording/font/colour stored in the project.
Output goes to site/rebuilt/ so the originals in raw/ stay untouched."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "raw"; OUT = ROOT / "site/rebuilt"; OUT.mkdir(exist_ok=True)
SCALE = 1.0
F = pathlib.Path("C:/Windows/Fonts"); done = []
def font(name, size):
    # Helvetica Bold -> Arial Bold; Andalus -> Times; anything else -> Arial Bold. SCALE was matched by eye to the original thumbnail of 1851826.
    for f in ({"Andalus": ["andlso.ttf", "times.ttf"]}.get(name, ["arialbd.ttf"])):
        if (F / f).exists(): return ImageFont.truetype(str(F / f), round(size * SCALE))
def walk(o):
    if isinstance(o, dict):
        n = o.get("textLayerMD5")
        if n and o.get("text") and not (RAW / "assets" / n).exists() and n not in done:
            base = Image.open(RAW / "assets" / o["baseLayerMD5"]); im = Image.new("RGBA", base.size, (0, 0, 0, 0))
            c = o["textColor"] & 0xFFFFFFFF; x0, y0, x1, y1 = o["textRect"]; size = o["fontSize"]; d = ImageDraw.Draw(im)
            text = o["text"].replace("\r", "\n").rstrip()
            while size > 5 and d.multiline_textbbox((0, 0), text, font=font(o["fontName"], size), spacing=1)[2] > x1 - x0 + 2: size -= .5
            if o["fontName"] == "Andalus": size *= .88; x0 += 4; y0 += size * .33  # Andalus sits lower and smaller than Times
            d.multiline_text((x0, y0), text, font=font(o["fontName"], size), fill=((c >> 16) & 255, (c >> 8) & 255, c & 255, 255), spacing=1)
            im.save(OUT / n); done.append(n)
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for p in RAW.glob("projects/*/project.bin"):
    b = p.read_bytes()
    if not b.startswith(b"ScratchV"): walk(json.loads(b))
(ROOT / "site/rebuilt.js").write_text("window.REBUILT=" + json.dumps(done) + ";", "utf-8"); print("rebuilt", len(done))
