#!/usr/bin/env python3
"""Rebuild the Gallery (art/index.html) from the images in art/images/.

Naming:   2026-10-07-morning-light.jpg  ->  "Morning light", Oct 7, 2026
          The date prefix is optional; it's shown under the title.
Order:    newest upload first. art/uploaded.txt remembers the order pieces were
          added (oldest at the top); `make` appends new ones itself. Move a line
          there to change where a piece sits.
Groups:   art/groups.txt gathers pieces under a heading with a short introduction.
Caption:  an optional text file with the same name, e.g.
          2026-10-07-morning-light.txt. Blank lines start a new paragraph;
          [links](https://...) work.
Phone photos: a .heic file is converted to a .jpg of the same name
          (2000px on the long side, GPS location removed). The .heic itself
          is kept out of git, so only the .jpg is published.

Fills the list between <!-- gallery:start --> / <!-- gallery:end --> in
art/index.html. Needs nothing beyond Python on a Mac (it uses the built-in
`sips` for .heic); uses Pillow and pillow-heif instead if they are installed.
"""
import html
import re
import shutil
import struct
import subprocess
import sys
from datetime import datetime
from pathlib import Path

START, END = "<!-- gallery:start -->", "<!-- gallery:end -->"
IMAGES = Path("art/images")
PAGE = Path("art/index.html")
UPLOADED = Path("art/uploaded.txt")
GROUPS = Path("art/groups.txt")
WEB_TYPES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif"}
BIG_FILE = 1_500_000  # bytes; warn above this


from media import convert_phone_photo, PHONE_TYPES  # shared with build_projects.py


# --- Reading image sizes -------------------------------------------------------

def size_with_pillow(path):
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        with Image.open(path) as im:
            w, h = im.size
            orientation = im.getexif().get(0x0112, 1)
            return (h, w) if orientation in (5, 6, 7, 8) else (w, h)
    except Exception:
        return None


def size_plain(path):
    """Width and height for PNG, GIF and JPEG without any libraries."""
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", head[6:10])
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            while True:
                byte = f.read(1)
                while byte and byte != b"\xff":
                    byte = f.read(1)
                while byte == b"\xff":
                    byte = f.read(1)
                if not byte:
                    return None
                marker = byte[0]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    continue
                length = struct.unpack(">H", f.read(2))[0]
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">xHH", f.read(5))
                    return w, h
                f.seek(length - 2, 1)
    return None


# --- Building the page ---------------------------------------------------------

def nice_title(slug):
    words = re.sub(r"[-_]+", " ", slug).strip()
    return words[:1].upper() + words[1:] if words else ""


def with_links(text):
    """Escape a caption, keeping [text](url) links."""
    out, last = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
        out.append(html.escape(text[last:m.start()]))
        out.append(f'<a href="{html.escape(m.group(2), quote=True)}">{html.escape(m.group(1))}</a>')
        last = m.end()
    out.append(html.escape(text[last:]))
    return "".join(out)


def caption_html(path):
    return paragraphs(path.read_text(encoding="utf-8")) if path.exists() else ""


def paragraphs(text):
    text = text.strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return "".join(f"<p>{with_links(' '.join(p.split()))}</p>" for p in paras)


def read_groups():
    """[{title, layout, intro, names}] from art/groups.txt."""
    groups = []
    if not GROUPS.exists():
        return groups
    for line in GROUPS.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            groups.append({"title": line[3:].strip(), "layout": "single", "intro": "", "names": []})
        elif not groups:
            continue
        elif line.startswith("- "):
            groups[-1]["names"].append(line[2:].strip())
        elif line.startswith("layout:"):
            groups[-1]["layout"] = line.split(":", 1)[1].strip()
        else:
            groups[-1]["intro"] += line + "\n"
    return groups


if IMAGES.exists():
    for path in sorted(IMAGES.iterdir()):
        if path.suffix.lower() in PHONE_TYPES:
            convert_phone_photo(path)

plates = []
for path in sorted(IMAGES.glob("*")) if IMAGES.exists() else []:
    ext = path.suffix.lower()
    if ext in (".tif", ".tiff"):
        print(f"skipping {path.name}: browsers can't show {ext}; export it as .jpg", file=sys.stderr)
        continue
    if ext not in WEB_TYPES:
        continue
    if path.stat().st_size > BIG_FILE:
        mb = path.stat().st_size / 1e6
        print(f"note: {path.name} is {mb:.1f} MB; about 2000px wide is plenty for the web", file=sys.stderr)

    m = re.match(r"(\d{4}-\d{2}-\d{2})[-_ ]*(.*)", path.stem)
    date = None
    slug = path.stem
    if m:
        try:
            date = datetime.strptime(m.group(1), "%Y-%m-%d")
            slug = m.group(2)
        except ValueError:
            pass
    title = nice_title(slug)
    dims = size_with_pillow(path) or (size_plain(path) if ext in (".jpg", ".jpeg", ".png", ".gif") else None)
    plates.append((date, path, title, dims, caption_html(path.with_suffix(".txt"))))

# Newest upload first. art/uploaded.txt keeps the order pieces arrived in (oldest at
# the top), so it survives copying or re-cloning the site; new pieces are added to it.
def arrived(path):
    """When this piece was added: the file's creation time (its .heic original's, if any)."""
    times = []
    for f in [path] + [path.with_suffix(s) for s in (".heic", ".HEIC", ".heif", ".HEIF")]:
        if f.exists():
            st = f.stat()
            times.append(getattr(st, "st_birthtime", st.st_mtime))
    return min(times)


listed = [l.strip() for l in UPLOADED.read_text(encoding="utf-8").splitlines()] if UPLOADED.exists() else []
listed = [l for l in listed if l and not l.startswith("#")]
names = {p[1].name for p in plates}
new = sorted((p[1] for p in plates if p[1].name not in listed), key=arrived)
if new:
    listed += [p.name for p in new]
    UPLOADED.write_text("# Gallery pieces in the order they were added, oldest first.\n"
                        "# The Gallery shows them newest first. `make` adds new pieces here;\n"
                        "# move a line to change where a piece sits.\n" + "\n".join(listed) + "\n",
                        encoding="utf-8")
rank = {name: i for i, name in enumerate(listed)}
ordered = sorted(plates, key=lambda p: rank.get(p[1].name, len(rank)), reverse=True)

def figure(plate):
    date, path, title, dims, caption = plate
    src = "/" + path.as_posix()
    size = f' width="{dims[0]}" height="{dims[1]}"' if dims else ""
    ratio = f' style="--ratio: {dims[0] / dims[1]:.3f}"' if dims else ""
    alt = html.escape(title or "Untitled", quote=True)
    meta = []
    if title:
        meta.append(f'<span class="plate-title">{html.escape(title)}</span>')
    if date:
        meta.append(f'<time datetime="{date:%Y-%m-%d}">{date:%b} {date.day}, {date.year}</time>')
    head = f'<div class="plate-head">{"".join(meta)}</div>' if meta else ""
    figcaption = f"\n            <figcaption>{head}{caption}</figcaption>" if (head or caption) else ""
    return (f'          <figure class="plate" id="{html.escape(path.stem, quote=True)}"{ratio}>\n'
            f'            <a href="{src}"><img src="{src}" alt="{alt}"{size} loading="lazy" decoding="async"></a>'
            f"{figcaption}\n"
            f"          </figure>")


def in_pairs(pieces):
    rows = []
    for i in range(0, len(pieces), 2):
        row = pieces[i:i + 2]
        total = sum(p[3][0] / p[3][1] if p[3] else 1 for p in row)
        rows.append(f'          <div class="pair" style="--total: {total:.3f}">\n'
                    + "\n".join(figure(p) for p in row) + "\n          </div>")
    return rows


# Pieces go under their group in art/groups.txt; "*" takes all the others, newest
# first. Without a "*" group, the others come first, above the headings.
groups = read_groups()
by_name = {p[1].name: p for p in plates}
listed_names = {n for g in groups for n in g["names"]}
others = [p for p in ordered if p[1].name not in listed_names]

blocks, links = [], []
if "*" not in listed_names:
    blocks += [figure(p) for p in others]
for g in groups:
    pieces = []
    for name in g["names"]:
        if name == "*":
            pieces += others
        elif name in by_name:
            pieces.append(by_name[name])
        else:
            print(f"note: art/groups.txt lists {name}, which isn't in {IMAGES}/", file=sys.stderr)
    if not pieces:
        continue
    gid = re.sub(r"[^a-z0-9]+", "-", g["title"].lower()).strip("-")
    name = html.escape(g["title"])
    links.append(f'<a href="#{gid}">{name}</a>')
    rows = in_pairs(pieces) if g["layout"] == "pairs" else [figure(p) for p in pieces]
    blocks.append(
        f'          <section class="gallery-group {html.escape(g["layout"], quote=True)}" id="{gid}">\n'
        f"          <h2>{name}</h2>{paragraphs(g['intro'])}\n"
        f'          <div class="group-pieces">\n'
        f'          <div class="group-label" aria-hidden="true"><span>{name}</span></div>\n'
        + "\n".join(rows) + "\n          </div>\n          </section>")
if len(links) > 1:
    blocks.insert(0, '          <nav class="gallery-nav" aria-label="Gallery sections">' + "".join(links) + "</nav>")

body = "\n".join(blocks) if blocks else '          <p class="empty">Nothing here yet.</p>'

page = PAGE.read_text(encoding="utf-8")
if START not in page or END not in page:
    sys.exit(f"{PAGE} is missing the {START} / {END} markers")
before, rest = page.split(START, 1)
_, after = rest.split(END, 1)
PAGE.write_text(f"{before}{START}\n{body}\n          {END}{after}", encoding="utf-8")
print(f"{PAGE}: {len(plates)} images")
