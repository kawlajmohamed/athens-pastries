#!/usr/bin/env python3
"""
Put your photos into the Athens Pastries page, with no AI needed.

HOW TO USE
1. Put this script and athens-pastries-redesign.html in the same folder.
2. Make a folder called "photos" next to them.
3. Save each photo into "photos" using one of the names listed in SLOTS
   below, e.g. photos/menu-spanakopita.jpg  (jpg, jpeg, png or webp).
   You don't need all of them: any slot without a photo keeps its placeholder.
4. Run:   python3 add_photos.py
5. Open site/index.html in your browser (site/catering.html is the catering page).

Re-run it any time you add or swap a photo. It always starts from the
original page, so nothing gets added twice.

Optional: "pip install pillow" first and the script also shrinks your
photos so the page loads fast. Without it, photos go in at full size.
"""
import base64, io, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE_IN = HERE / "athens-pastries-redesign.html"
CATER_IN = HERE / "catering-content.html"
SITE = HERE / "site"
PAGE_OUT = SITE / "index.html"
CATER_OUT = SITE / "catering.html"
PHOTOS = HERE / "photos"
LINKS = HERE / "photo-links.txt"

# file name in /photos  ->  (placeholder text on the page, alt text for the photo, max width in px)
SLOTS = {
    "hero-loukoumades":     ("honey loukoumades",                 "Honey-soaked loukoumades", 1400),
    "hero-pies":            ("spanakopita and tiropita",          "Spanakopita and tiropita fresh from the oven", 1400),
    "hero-coffee":          ("Greek coffee and a Freddo",         "Greek coffee and a Freddo cappuccino", 1400),
    "hero-cafe":            ("the café on the Danforth",          "The Athens Pastries café on the Danforth", 1400),
    "louk-honey":           ("loukoumades with honey",            "Loukoumades with honey", 1200),
    "menu-loukoumades":     ("Loukoumades",                       "Loukoumades", 800),
    "menu-galaktoboureko":  ("Galaktoboureko",                    "Galaktoboureko", 800),
    "menu-bougatsa":        ("Bougatsa",                          "Bougatsa", 800),
    "menu-tiropita":        ("Tiropita",                          "Tiropita", 800),
    "menu-spanakopita":     ("Spanakopita",                       "Spanakopita", 800),
    "menu-kreatopita":      ("Kreatopita",                        "Kreatopita", 800),
    "menu-cheese-pocket":   ("Cheese Pocket",                     "Cheese pocket", 800),
    "menu-greek-coffee":    ("Greek Coffee",                      "Greek coffee", 800),
    "menu-freddo":          ("Freddo Cappuccino",                 "Freddo cappuccino", 800),
    "menu-frappe":          ("Frappé and lattes",                 "Frappé and lattes", 800),
    "story":                ("the family or the café counter",    "The family behind the counter at Athens Pastries", 1200),
    "catering":             ("catering trays",                    "Trays of Greek pies and pastries for catering", 1200),
}
# extra loukoumades photos used by the Cinnamon / Chocolate buttons (Just Honey is shown first)
LOUK_MAIN = "louk-honey"
TOPPINGS = {"louk-cinnamon": "cinnamon", "louk-chocolate": "chocolate"}

# section backgrounds: name -> (section the photo goes behind, writing that gets a solid card,
#                                small labels that get a solid pill, card style)
# The photo shows at full strength; only the writing sits on a card so it stays readable.
BACKGROUNDS = {
    "bg-home":        (".hero",      ".hero .hero-copy",                     ".hero .show-dots",            "light"),
    "bg-loukoumades": (".spotlight", ".spotlight .spot-grid",                "",                           "light"),
    "bg-menu":        (".menu",      ".menu .sec-head",                      "",                           "light"),
    "bg-story":       (".story",     ".story .story-grid > div:last-child",  "",                           "light"),
    "bg-reviews":     (".reviews",   ".reviews .rev-head",                   "",                           "light"),
    "bg-catering":    (".cater",     "",                                     "",                           "light"),
    "bg-locations":   (".visit",     ".visit .sec-head",                     "",                           "light"),
    "bg-connect":     (".follow",    ".follow .sec-head",                    ".follow .vid figcaption",    "light"),
    "bg-footer":      ("footer",     "footer .opa, footer .foot",            "footer .copy",               "dark"),
}
CARD = {
    "light": "background:#FFFDF8;color:#1E1A14;box-shadow:0 14px 36px -14px rgba(30,26,20,.35)",
    "dark":  "background:#0A4F49;color:#fff;box-shadow:0 14px 36px -14px rgba(0,0,0,.45)",
}

EXTS = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP")

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None


def read_links():
    """photo-links.txt lines look like:  menu-spanakopita: https://i.pinimg.com/....jpg"""
    links = {}
    if LINKS.exists():
        for line in LINKS.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            name, url = line.split(":", 1)
            name, url = name.strip(), url.strip()
            if url.startswith("http"):
                links[name] = url
    return links


LINKED = {}


def download(name, url):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (photo-builder)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        if not (data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or data[8:12] == b"WEBP" or data[:4] == b"GIF8"):
            print(f"  ! {name}: that link is a web page, not an image. Right-click the photo and choose 'Copy image address'.")
            return None
        return data
    except Exception as e:
        print(f"  ! {name}: couldn't download ({e})")
        return None


def find_photo(name):
    """A file in /photos wins; otherwise a link from photo-links.txt."""
    for ext in EXTS:
        p = PHOTOS / (name + ext)
        if p.exists():
            return p.read_bytes()
    if name in LINKED:
        return LINKED[name]
    return None


def to_data_uri(raw, max_w, quality=80):
    if Image is None:
        mime = "image/png" if raw[:4] == b"\x89PNG" else "image/webp" if raw[8:12] == b"WEBP" else "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    if not PAGE_IN.exists():
        sys.exit(f"Can't find {PAGE_IN.name}. Put it in the same folder as this script.")
    PHOTOS.mkdir(exist_ok=True)
    html = PAGE_IN.read_text(encoding="utf-8")
    # the catering page reuses the home page's header, footer and styles around its own content
    cater = None
    if CATER_IN.exists():
        cater = html
        a, b = cater.index('<main id="main">') + len('<main id="main">'), cater.index("</main>")
        cater = cater[:a] + "\n" + CATER_IN.read_text(encoding="utf-8") + "\n" + cater[b:]
        cater = re.sub(r"<title>[^<]*</title>", "<title>Catering | Athens Pastries</title>", cater, count=1)
        # links to home-page sections need the page name in front of them
        cater = re.sub(r'(<a\b[^>]*?\bhref=")#top"', r'\1index.html"', cater)
        cater = re.sub(r'(<a\b[^>]*?\bhref=")#(?!main")', r"\1index.html#", cater)
    for name, url in read_links().items():
        if name not in SLOTS and name not in TOPPINGS and name not in BACKGROUNDS:
            print(f"  ! '{name}' in photo-links.txt isn't a known photo name, skipped.")
            continue
        data = download(name, url)
        if data:
            LINKED[name] = data

    # every placeholder looks like: <div class="ph ..."><svg ...camera...></svg>[<span>]Photo: LABEL[</span>]</div>
    ph = re.compile(
        r'<div class="ph([^"]*)"( id="louk-img")?><svg aria-hidden="true"><use href="#camera"/></svg>'
        r'(?:<span>)?Photo: ([^<]+?)(?:</span>)?</div>'
    )
    by_label = {label: (slot, alt, w) for slot, (label, alt, w) in SLOTS.items()}
    used, missing = [], []

    # topping photos for the spotlight buttons
    topping_attrs = ""
    for slot, key in TOPPINGS.items():
        p = find_photo(slot)
        if p:
            topping_attrs += f' data-{key}="{to_data_uri(p, 1200)}"'
            used.append(slot)
        else:
            missing.append(slot)

    def swap(m):
        cls, louk_id, label = m.group(1), m.group(2) or "", m.group(3)
        if label not in by_label:
            return m.group(0)
        slot, alt, w = by_label[label]
        p = find_photo(slot)
        if not p:
            missing.append(slot)
            return m.group(0)
        used.append(slot)
        uri = to_data_uri(p, w)
        extra = ""
        if louk_id:
            extra = f' data-{LOUK_MAIN.split("-")[1]}="{uri}"' + topping_attrs
        lazy = "" if slot.startswith("hero-") else ' loading="lazy"'
        return f'<div class="ph has-img{cls}"{louk_id}{extra}><img src="{uri}" alt="{alt}"{lazy}></div>'

    html = ph.sub(swap, html)
    if cater:
        cater = ph.sub(swap, cater)
    if topping_attrs and LOUK_MAIN not in used:
        for slot in TOPPINGS:
            if slot in used:
                used.remove(slot)
        print(f"  ! The Cinnamon / Chocolate photos only show once there's a {LOUK_MAIN} photo too (it's the one shown first). Add one and run again.")

    css = (".ph.has-img{padding:0}.ph.has-img::after{display:none}"
           ".ph.has-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}")
    for slot, (sel, cards, pills, style) in BACKGROUNDS.items():
        raw = find_photo(slot)
        if not raw:
            continue
        used.append(slot)
        uri = to_data_uri(raw, 1800, quality=78)
        css += (f"\n{sel}{{background:url('{uri}') center/cover no-repeat}}"
                f"\n{sel}::before{{display:none}}")
        if cards:
            css += (f"\n{cards}{{{CARD[style]};border-radius:24px;padding:28px 32px}}"
                    f"\n@media (max-width:560px){{{cards}{{padding:22px 20px}}}}")
        if pills:
            css += f"\n{pills}{{{CARD[style]};width:fit-content;margin-inline:auto;padding:6px 14px;border-radius:999px}}"
    html = html.replace("</style>", css + "\n</style>", 1)

    SITE.mkdir(exist_ok=True)
    PAGE_OUT.write_text(html, encoding="utf-8")
    kb = PAGE_OUT.stat().st_size // 1024
    print(f"Added {len(set(used))} photo(s). Saved site/index.html ({kb} KB).")
    if cater:
        cater = cater.replace("</style>", css + "\n</style>", 1)
        CATER_OUT.write_text(cater, encoding="utf-8")
        print(f"Saved site/catering.html ({CATER_OUT.stat().st_size // 1024} KB).")
    if missing:
        print("Still placeholders (add these to the photos folder if you want them):")
        for s in sorted(set(missing)):
            print("  photos/" + s + ".jpg")
    if Image is None:
        print("Tip: run 'pip install pillow' so photos get shrunk and the page loads faster.")


if __name__ == "__main__":
    main()
