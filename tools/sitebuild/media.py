"""Pictures and video clips for the pages.

Every file is looked up under assets/media/. Widths and heights are read from the
files so the page does not jump while pictures load.
"""
import hashlib
import struct
from pathlib import Path

from .entries import EntryError
from .text import esc, inline

ROOT = Path(__file__).resolve().parent.parent.parent
MEDIA = ROOT / "assets" / "media"
# Where files are looked up. An internal build adds internal/media/.
ROOTS = [MEDIA]


def _webp_size(head):
    kind = head[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(head[24:27], "little"), 1 + int.from_bytes(head[27:30], "little")
    if kind == b"VP8 ":
        w, h = struct.unpack("<HH", head[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if kind == b"VP8L":
        bits = int.from_bytes(head[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return None


def _jpeg_size(data):
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        if marker in (0xD8, 0x01, 0xFF) or 0xD0 <= marker <= 0xD7:
            i += 2 if marker != 0xFF else 1
            continue
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def size(path):
    """(width, height) of a webp, jpg or png file, or None if it cannot be read."""
    data = Path(path).read_bytes()
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return _webp_size(data[:30])
    if data[:2] == b"\xff\xd8":
        return _jpeg_size(data)
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    return None


_STAMPS = {}


def stamp(path):
    """A short fingerprint of a file's contents, added to its address as ?v=... so that a browser
    fetches the new file whenever a picture or clip is replaced, instead of showing its saved copy."""
    path = Path(path)
    if path not in _STAMPS:
        _STAMPS[path] = hashlib.sha1(path.read_bytes()).hexdigest()[:8]
    return "?v=" + _STAMPS[path]


def find(rel):
    path = next((root / rel for root in ROOTS if (root / rel).is_file()), MEDIA / rel)
    if not path.is_file():
        raise EntryError("The file assets/media/%s does not exist. Check the spelling, or add it with "
                         "tools/prepare_media.py." % rel)
    return path


def _dims(path):
    wh = size(path)
    return ' width="%d" height="%d"' % wh if wh else ""


def picture(rel, alt, prefix, sizes="(min-width: 48rem) 50vw, 100vw", lazy=True, cls=""):
    path = find(rel)
    base = "%sassets/media/%s" % (prefix, rel)
    src = base + stamp(path)
    srcset = ""
    small = path.with_name(path.stem + "-800" + path.suffix)
    wh = size(path)
    if small.is_file() and wh:
        srcset = ' srcset="%s 800w, %s %dw" sizes="%s"' % (
            base.replace(path.name, small.name) + stamp(small), src, wh[0], esc(sizes))
    return '<img src="%s"%s%s alt="%s"%s%s decoding="async">' % (
        esc(src), srcset, _dims(path), esc(alt), ' loading="lazy"' if lazy else "",
        ' class="%s"' % cls if cls else "")


def video(rel, label, prefix, attrs='controls preload="none"', loop=True):
    path = find(rel)
    poster = path.with_suffix(".jpg")
    if not poster.is_file():
        raise EntryError("The video assets/media/%s needs a still picture next to it called %s. "
                         "tools/prepare_media.py makes both." % (rel, poster.name))
    src = "%sassets/media/%s" % (prefix, rel)
    return ('<video %s muted%s playsinline poster="%s"%s aria-label="%s">'
            '<source src="%s" type="video/mp4"></video>') % (
        attrs, " loop" if loop else "", esc(src[:-4] + ".jpg" + stamp(poster)), _dims(poster), esc(label),
        esc(src + stamp(path)))


def is_video(rel):
    return rel.lower().endswith(".mp4")


def gallery(items, prefix):
    """items: list of (file, description, caption). One item makes a single figure."""
    figures = []
    sizes = "(min-width: 60rem) 24rem, (min-width: 36rem) 50vw, 100vw"
    for rel, alt, caption in items:
        if is_video(rel):
            media = video(rel, alt, prefix)
        else:
            media = '<a class="zoom" href="%sassets/media/%s">%s</a>' % (
                prefix, esc(rel), picture(rel, alt, prefix, sizes))
        cap = "<figcaption>%s</figcaption>" % inline(caption) if caption else ""
        figures.append("<figure>%s%s</figure>" % (media, cap))
    cls = "gallery" if len(figures) > 1 else "gallery gallery-single"
    return '<div class="%s">%s</div>' % (cls, "".join(figures))
