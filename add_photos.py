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
5. Open athens-pastries-with-photos.html in your browser.

Re-run it any time you add or swap a photo. It always starts from the
original page, so nothing gets added twice.

Optional: "pip install pillow" first and the script also shrinks your
photos so the page loads fast. Without it, photos go in at full size.
"""
import base64, io, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE_IN = HERE / "athens-pastries-redesign.html"
PAGE_OUT = HERE / "athens-pastries-with-photos.html"
PHOTOS = HERE / "photos"

# file name in /photos  ->  (placeholder text on the page, alt text for the photo, max width in px)
SLOTS = {
    "hero-loukoumades":     ("honey loukoumades",                 "Honey-soaked loukoumades", 1400),
    "hero-pies":            ("spanakopita and tiropita",          "Spanakopita and tiropita fresh from the oven", 1400),
    "hero-coffee":          ("Greek coffee and a Freddo",         "Greek coffee and a Freddo cappuccino", 1400),
    "hero-cafe":            ("the café on the Danforth",          "The Athens Pastries café on the Danforth", 1400),
    "louk-cinnamon":        ("loukoumades with cinnamon",         "Loukoumades with honey and cinnamon", 1200),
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
}
# extra loukoumades photos used by the Chocolate / Just Honey buttons
TOPPINGS = {"louk-chocolate": "chocolate", "louk-honey": "honey"}

EXTS = (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG", ".WEBP")

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None


def find_photo(name):
    for ext in EXTS:
        p = PHOTOS / (name + ext)
        if p.exists():
            return p
    return None


def to_data_uri(path, max_w):
    raw = path.read_bytes()
    if Image is None:
        mime = {"png": "image/png", "webp": "image/webp"}.get(path.suffix.lower().lstrip("."), "image/jpeg")
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    if not PAGE_IN.exists():
        sys.exit(f"Can't find {PAGE_IN.name}. Put it in the same folder as this script.")
    PHOTOS.mkdir(exist_ok=True)
    html = PAGE_IN.read_text(encoding="utf-8")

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
            extra = f' data-cinnamon="{uri}"' + topping_attrs
        lazy = "" if slot.startswith("hero-") else ' loading="lazy"'
        return f'<div class="ph has-img{cls}"{louk_id}{extra}><img src="{uri}" alt="{alt}"{lazy}></div>'

    html = ph.sub(swap, html)

    css = (".ph.has-img{padding:0}.ph.has-img::after{display:none}"
           ".ph.has-img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}")
    html = html.replace("</style>", css + "\n</style>", 1)

    PAGE_OUT.write_text(html, encoding="utf-8")
    kb = PAGE_OUT.stat().st_size // 1024
    print(f"Added {len(used)} photo(s). Saved {PAGE_OUT.name} ({kb} KB).")
    if missing:
        print("Still placeholders (add these to the photos folder if you want them):")
        for s in sorted(set(missing)):
            print("  photos/" + s + ".jpg")
    if Image is None:
        print("Tip: run 'pip install pillow' so photos get shrunk and the page loads faster.")


if __name__ == "__main__":
    main()
